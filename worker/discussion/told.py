"""What a model is given in ONE discussion. `told_here` takes a discussion and builds all of it; nothing here takes a person or
knows of a private question. The names of the people stand in it only as those who said something.
"""

from dataclasses import dataclass

from book.languages import LANGUAGES
from worker.checks import MOST_CHOICES, yes_or_no
from worker.discussion import texts
from worker.discussion.names import story_names
from worker.discussion.rows import without_opening
from worker.handover import FACT
from worker.told import (
    ABOUT, KINDS, LATER, LATER_NO, LATER_YES, ONCE_MORE, PROOF, STATE, TO_BE_TOLD, TOLD, TOLD_NO, TOLD_YES, sentences,
)  # fmt: skip

SVARAM, NO_NAME = "Svaram", "A guest"
NOTHING_YET = "Nothing has been said yet."
BEFORE, LINE = "before", "line"  # how the questions of these are called: before_0, before_1, ...
NO_LINE = "none"
YES_OR_NO, CHOICE = "yes or no", "choice"  # two ways to ask whether a remark tells a fact of the story
CLAIM, KIND, A_FACT = "claim", "kind", "fact"  # the question of each way, and the kind that goes on
NO_LINE_SETTLES = "no line settles it"
MOST_LETTERS = 200  # of a line, where one is chosen out of many


@dataclass(frozen=True)
class Here:
    """Everything that the models may be given in this discussion."""

    night: object
    who: str
    line: int  # how far this discussion goes
    read: str  # the lines up to the discussion's, in English, with their numbers
    whole: str  # the whole night's: only for the checks of a remark, never for a model that writes
    talk: str
    put_right: tuple  # ((what was said, the first sentence it was put right with), ...)

    # A remark.

    def into_english(self, heard, language):
        return _ask(texts.INTO_ENGLISH.format(language=LANGUAGES[language].name, who=self.who, names=_names(), heard=heard))

    def claim(self, remark, way):
        """Whether it tells a fact of the story: asked with yes or no, or as what kind of remark it is."""
        questions = {CLAIM: yes_or_no(texts.CLAIM.format(remark=remark), texts.CLAIM_YES, texts.CLAIM_NO)}
        if way == CHOICE:
            questions = {KIND: {"type": "choice", "instructions": texts.KIND.format(remark=remark), "criteria": texts.KINDS}}
        return f"Who is who: {self.who}\nNames in the story: {_names()}\n", questions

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

    # The fact put right.

    def fact(self, remark, line, languages):
        openings = {code: sentences(self.night, code).get("opening") for code in languages}
        return _ask(
            texts.PUT_RIGHT.format(
                who=self.who,
                remark=remark,
                settling_line=self.read.splitlines()[line - 1],
                languages=_named(languages),
                openings=", ".join(f'in {LANGUAGES[code].name} with "{words}"' for code, words in openings.items() if words),
                lines=self.read,
            )
        )

    def proof_of_fact(self, remark, said):
        """`said`: its English sentences by their numbers. No line tells that "the book has it": the first is proved without that."""
        told = said | {1: without_opening(said[1], sentences(self.night, "en")["opening"])}
        questions = {f"so_{n}": yes_or_no(texts.SO.format(remark=remark, sentence=sentence)) for n, sentence in told.items()}
        others = {n: sentence for n, sentence in said.items() if n != 1}
        same = {f"same_{n}": yes_or_no(texts.SAME.format(sentence=sentence, first=said[1])) for n, sentence in others.items()}
        return self._state(self.read), questions | same

    # The answer.

    def answer(self, question, languages):
        instruction = texts.ANSWER.format(languages=_named(languages), who=self.who, lines=self.read, talk=self.talk)
        return [{"role": "system", "content": instruction}, {"role": "user", "content": question}]

    def question(self, question):
        kinds = {kind: what for kind, what in KINDS.items() if kind != "friends"} | texts.KINDS_HERE
        return self._state(self.read), {
            "later": yes_or_no(LATER.format(question=question), LATER_YES, LATER_NO),
            "told": yes_or_no(TOLD.format(question=question), TOLD_YES, TOLD_NO),
            "about": {"type": "choice", "instructions": ABOUT.format(question=question), "criteria": kinds},
        }

    def proof_of_answer(self, question, answer):
        asked = TO_BE_TOLD.format(question=question, answer=answer)
        return self._state(self.read), {name: yes_or_no(asked + one) for name, one in PROOF.items()}

    @staticmethod
    def once_more(asked, written, said):
        """The messages that ask for a text again. `said`: the words in it that make somebody's mother ours."""
        return _again(asked, written, ONCE_MORE.format(said=said, language="the same languages and the same rows"))

    @staticmethod
    def fact_once_more(asked, written, said):
        """The same for a fact. `said`: those words, or the "I" or "our" in which Svaram spoke of itself."""
        return _again(asked, written, texts.PUT_RIGHT_ONCE_MORE.format(said=said))

    def _state(self, lines):
        return STATE.format(who=self.who, lines=lines)


def told_here(talk, names, night):
    """The one function that takes a discussion: `talk` is what `handover.read_talk` gives, `names` {person: their name}."""
    return Here(
        night=night,
        who=night.who,
        line=talk.line,
        read=_lines(night, talk.line),
        whole=_lines(night, night.last),
        talk="\n".join(_row(one, names) for one in talk.said) or NOTHING_YET,
        put_right=_put_right(talk),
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


def _names():
    return ", ".join(story_names())


def _named(languages):
    return ", ".join(f"{code} ({LANGUAGES[code].name})" for code in languages)


def _again(asked, written, fault):
    return [*asked, {"role": "assistant", "content": written}, {"role": "user", "content": fault}]


def _ask(text):
    return [{"role": "user", "content": text}]
