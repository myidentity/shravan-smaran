"""What a model is given in ONE discussion. `told_here` takes a discussion and builds all of it; nothing here takes a person or
knows of a private question. The names of the people stand in it only as those who said something.
"""

from dataclasses import dataclass

from book.about import about_at
from book.languages import LANGUAGES
from worker.checks import MOST_CHOICES, yes_or_no
from worker.discussion import texts
from worker.discussion.names import story_names
from worker.handover import FACT
from worker.not_met import not_met
from worker.of_a_book import ONCE_MORE
from worker.told import (
    ABOUT, ITSELF, ITSELF_NO, ITSELF_YES, KINDS, LATER, LATER_NO, LATER_YES, PROOF, SHEET, STATE, TO_BE_TOLD, TOLD, TOLD_NO, TOLD_YES, WITHOUT_IT, proof_by_the_sheet, sentences,
)  # fmt: skip

SVARAM, NO_NAME = "Svaram", "A guest"
ASKS, ASKS_WITHOUT_A_NAME = "{name}, who asks you now", "The one who asks you now"
NOTHING_YET = "Nothing has been said yet."
BEFORE, LINE = "before", "line"  # how the questions of these are called: before_0, before_1, ...
NO_LINE = "none"
YES_OR_NO, CHOICE = "yes or no", "choice"  # two ways to ask whether a remark tells a fact of the story
CLAIM, KIND, A_FACT = "claim", "kind", "fact"  # the question of each way, and the kind that goes on
BEHIND, AN_OPINION = "behind", "opinion"  # one more question, and the kind of which it is asked
NO_LINE_SETTLES = "no line settles it"
MOST_LETTERS = 200  # of a line, where one is chosen out of many
THE_SAME_ROWS = "the same languages and the same rows"


@dataclass(frozen=True)
class Here:
    """Everything that the models may be given in this discussion."""

    night: object
    who: str
    line: int  # how far this discussion goes
    read: str  # the lines up to the discussion's, in English, with their numbers
    whole: str  # up to the end of the night in which it stands, and never into the next: only for the checks of a remark, never for a model that writes
    talk: str
    put_right: tuple  # ((what was said, the first sentence it was put right with), ...)
    asker: str = ASKS_WITHOUT_A_NAME  # how whoever asks is called in the talk

    # A remark.

    def into_english(self, heard, language):
        return _ask(texts.INTO_ENGLISH.format(language=LANGUAGES[language].name, who=self.who, names=self._names(), heard=heard))

    def claim(self, remark, way):
        """Whether it tells a fact of the story: asked with yes or no, or as what kind of remark it is."""
        questions = {CLAIM: yes_or_no(texts.CLAIM.format(remark=remark), texts.CLAIM_YES, texts.CLAIM_NO)}
        if way == CHOICE:
            questions = {KIND: {"type": "choice", "instructions": texts.KIND.format(remark=remark), "criteria": texts.KINDS}}
        return self._beside_the_names(), questions

    def behind(self, remark):
        """Whether an opinion tells something of the story that was so or was not ("I think ... because the leg was broken")."""
        return self._beside_the_names(), {BEHIND: yes_or_no(texts.BEHIND.format(remark=remark), texts.BEHIND_YES, texts.BEHIND_NO)}

    def lines_read(self, remark):
        questions = {"wrong": yes_or_no(texts.WRONG.format(remark=remark))}
        for place, (earlier, told) in enumerate(self.put_right):
            asked = texts.BEFORE.format(earlier=earlier, told=told, remark=remark)
            questions[f"{BEFORE}_{place}"] = yes_or_no(asked) | {"criteria": {"false": texts.BEFORE_NO}}
        return self._state(self.read), questions

    def whole_night(self, remark):
        """Wrong, right, and which line settles it: the last once for each stretch of the night, for a choice holds only so many."""
        state, questions = self.as_it_was_said(remark)
        lines = [row.split("\t", 1) for row in self.whole.splitlines()]
        stretches = -(-len(lines) // (MOST_CHOICES - 1))
        length = -(-len(lines) // stretches)
        for start in range(0, len(lines), length):
            choices = {number: text[:MOST_LETTERS] for number, text in lines[start : start + length]}
            criteria = choices | {NO_LINE: NO_LINE_SETTLES}
            questions[f"{LINE}_{start}"] = {"type": "choice", "instructions": texts.LINE.format(remark=remark), "criteria": criteria}
        return state, questions

    def as_it_was_said(self, remark):
        """Wrong and right by the whole night. What was not said in English is asked about once more, as it was heard: in the English of
        a model a right remark may have become a wrong one."""
        wrong, right = texts.WRONG.format(remark=remark), texts.RIGHT.format(remark=remark)
        return self._state(self.whole), {"wrong": yes_or_no(wrong), "right": yes_or_no(right)}

    # The answer.

    def answer(self, question, languages):
        about = self.about.for_questions(question)
        instruction = texts.ANSWER.format(
            languages=_named(languages), who=self.who, others=about.others, about=about.text(languages), lines=self.read, talk=self.talk, asker=self.asker
        ) + about.beside(question)
        return [{"role": "system", "content": instruction}, {"role": "user", "content": question}]

    def question(self, question):
        kinds = {kind: what for kind, what in KINDS.items() if kind != "friends"} | texts.KINDS_HERE
        return self._state(self.read), {
            "later": yes_or_no(LATER.format(question=question), LATER_YES, LATER_NO),
            "told": yes_or_no(TOLD.format(question=question), TOLD_YES, TOLD_NO),
            "about": {"type": "choice", "instructions": ABOUT.format(question=question), "criteria": kinds},
            "itself": yes_or_no(ITSELF.format(question=question), ITSELF_YES, ITSELF_NO),
        }

    def proof_of_answer(self, question, answer):
        asked = TO_BE_TOLD.format(question=question, answer=answer)
        return self._state(self.read), {name: yes_or_no(asked + one) for name, one in PROOF.items()}

    def proof_by_the_sheet(self, question, answer):
        """The same for an answer about the book itself: by the sheet, and not by the lines."""
        about = self.about.for_questions(question)
        return SHEET.format(others=about.others, about=about.text()), proof_by_the_sheet(question, answer)

    @staticmethod
    def once_more(asked, written, said):
        """The messages that ask for a text again. `said`: the words in it that make somebody's mother ours."""
        return _again(asked, written, ONCE_MORE.format(said=said, language=THE_SAME_ROWS))

    @staticmethod
    def without(asked, written, name):
        """The same where a name stands in it that this talk has not come to."""
        return _again(asked, written, WITHOUT_IT.format(said=name, language=THE_SAME_ROWS))

    @property
    def about(self):
        """The sheet about the book itself, and which questions and answers must keep to it."""
        return about_at(self.night, self.line)

    def _beside_the_names(self):
        return f"Who is who: {self.who}\nNames in the story: {self._names()}\n"

    def _names(self):
        return ", ".join(story_names(not_met(self.night, self.line)))

    def _state(self, lines):
        return STATE.format(who=self.who, lines=lines)


def told_here(talk, names, night, asks=None):
    """The one function that takes a discussion: `talk` is what `handover.read_talk` gives, `names` {person: their name}. `asks`: who asks now. What
    they have said in the talk is marked as theirs, or it would be told to them as somebody else's."""
    asker = ASKS.format(name=names[asks]) if names.get(asks) else ASKS_WITHOUT_A_NAME
    return Here(
        night=night,
        who=night.who_up_to(talk.line),
        line=talk.line,
        read=_lines(night, talk.line),
        whole=_lines(night, night.of(talk.line).last),
        talk="\n".join(_row(one, names | {asks: asker} if asks else names) for one in talk.said) or NOTHING_YET,
        put_right=_put_right(talk),
        asker=asker,
    )


def _lines(night, line):
    """Always three digits: "28" would take votes from "289"."""
    return "\n".join(f"{number:03d}\t{text}" for number, text in night.up_to(line, "en").items())


def _row(one, names):
    name = SVARAM if one.person is None else names.get(one.person) or NO_NAME
    return f"{name}: {' '.join(one.english.split())}"


def _put_right(talk):
    remarks = {one.number: one.english for one in talk.said}
    facts = [one for one in talk.said if one.kind == FACT and one.about in remarks]
    return tuple((remarks[fact.about], fact.english.splitlines()[0]) for fact in facts)


def _named(languages):
    return ", ".join(f"{code} ({LANGUAGES[code].name})" for code in languages)


def _again(asked, written, fault):
    return [*asked, {"role": "assistant", "content": written}, {"role": "user", "content": fault}]


def _ask(text):
    return [{"role": "user", "content": text}]
