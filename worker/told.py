"""What a model is given for ONE person. No function here, and none anywhere else, takes a person and a discussion, or
two persons: whatever a model is told about somebody's question is built by `told_to` and by nothing else.
"""

import json
import re
from dataclasses import dataclass

from book.about import about_at
from book.books import FIRST
from worker.checks import yes_or_no
from worker.of_a_book import as_told, of

INSTRUCTION = """\
You are Svaram, a warm and plain voice that reads a book aloud to one listener. The listener has stopped the book
to ask you something. What you write is spoken aloud, so write only the words to be said: no list, no heading, no
brackets. Answer in {language}, every word in its own script, whatever language the question is in. Three short
sentences at most, forty words in all. Do not praise the question and do not ask one back.

Who is who: {who}
{people}

What happens in the story, and what anybody in it does, says, wants or feels, you know only from the lines below.
First find the line that tells what is asked, and see who speaks in it and to whom. Answer from that line, in simple
words of your own. You may remember this book from elsewhere: do not use that.
If no line below tells it, your whole answer is this sentence, word for word: {not_told}
Never guess, not even what is likely. Never tell something else in its place. Never add that sentence to an answer.

What a word means, a custom, a place or an old legend needs no line. Tell it from general
knowledge, only what you are sure of, and never as a way to tell what comes later in this book.
Say what it is, in one plain sentence; never say that the book does not explain it, and never send anybody elsewhere for it.

Of the book itself, of its writer{others}, of this app and of who you are you know what stands here, and nothing else:
{about}
Answer a question about these from this alone, and add nothing that you remember. If it does not stand here, your whole answer
is this sentence, word for word: {not_known}

You hear only this one listener. If you are asked what the others in the club say, ask or do, your whole answer is
this sentence, word for word: {not_heard}

The lines the listener has heard, the last one being where the book stopped:
{lines}
"""

# In writing: for whoever reads the text herself, and for every typed question. Three places are other ones than above.

IN_WRITING = """\
You are Svaram, a warm and plain voice that knows this book. One reader is reading it and has stopped to ask you
something. Your answer stands on a screen and may also be read aloud, so write plain sentences only: no list, no
heading, no brackets, no number of a line. Speak of "the book", never of "the lines" or "the text".
Answer in {language}, every word in its own script, whatever language or letters the question is in. Three short
sentences at most, forty words in all. Do not praise the question and do not ask one back.
"""
WITH_ONE_READER = "You talk with this one reader only. If you are asked what other readers say, ask or do,"
LINES_READ = "The lines the reader has read, the last one being as far as the reader has come:"

STATE = """\
Who is who: {who}

The lines:
{lines}
"""

LATER = (
    'A listener has heard this story only as far as these lines and asks: "{question}" Does the question ask about '
    "something that happens in the story after the last of these lines?"
)
LATER_YES = (
    "how something turns out, what somebody will do or say, whether something changes: one would have to hear on."
)
LATER_NO = (
    "it asks about what these lines already tell, or about a word, a custom, a place, the writer, or somebody's view."
)
TOLD = '"{question}" Does one of these lines tell the answer, so that a finger could be put on it?'
TOLD_YES = "a line says it, perhaps in other words, of the same person."
TOLD_NO = "no line says it; one could only guess."
ABOUT = 'What does "{question}" ask for?'
KINDS = {
    "story": "what happened in the story, or what somebody in it was, had, did, said, wanted or felt.",
    "world": "what a word, a custom, a thing or a place is, an old legend, the writer and his time.",
    "view": "what the listener or Svaram thinks of it, or to hear something again.",
    "friends": (
        "what other members of the listener's own book club, nobody of the story, say, ask or do, or where they are."
    ),
}

# Asked beside the three others, and not as one more of the kinds: with it among them two questions about the story were held that had been answered.
ITSELF = (
    'Does "{question}" ask about the book as a book, about its writer, about this app or about the one who answers here, and not about '
    "what happens in the story?"
)
ITSELF_YES = (
    "what the book is called and what its name means, who wrote it, when, where and in which language, how many nights it has, a film or a "
    "translation of it; who answers here, what this app is, what one can do here, whether another night can be heard here."
)
ITSELF_NO = "what happens in the story, now or later; somebody in it; a word, a custom or a place; what somebody thinks of the story."

TO_BE_TOLD = 'A listener asks: "{question}" and is to be told: "{answer}" '
PROOF = {
    "tells": "Do the lines tell everything this answer says, of the same person?",
    "adds": (
        "Does the answer add a wish, a fear, a reason, a deed or words that no line tells, "
        "or give one person's to another?"
    ),
    "gives": "Does the answer give the very thing that was asked for?",
}


# The same of an answer about the book itself, with the sheet about the book (`book/about.py`) as the state.
SHEET = "What is known of the book itself, of its writer{others} and of this app:\n{about}\n"
PROOF_BY_THE_SHEET = {
    "tells": "Does the text above tell everything this answer says?",
    "adds": "Does the answer say anything about the book, its writer, another book, a film, Svaram or this app that the text above does not tell?",
    "gives": "Is the answer a reply to what was asked, be it a yes or a no?",
}


# Which line of the book stands under an answer in writing. For sarvam-prism, one request for each 250 lines, one after the
# other. One such request, as it is sent for the lines 1 to 250 (`state`, then `questions`):
#
#   Who is who: "I" in the lines is Shyam, ...
#
#   The lines:
#   001<tab>Savitri-vow
#   ...
#   250<tab>Hundreds of such feelings enter women's lives through this banyan worship, whether they know it or not.
#
#   {"line": {"type": "choice", "instructions": 'A reader asked: "What is his mother ill with?" and is told: "She has malaria." Which
#    one line tells this most plainly?', "criteria": {"001": "Savitri-vow", ..., "none": "no single line tells it, or ..."}}}

RESTS_ON = 'A reader asked: "{question}" and is told: "{answer}" Which one line tells this most plainly?'
NO_LINE, NO_LINE_TELLS = "none", "no single line tells it, or it needs none: what a word means, a custom, a place."
ANSWERED_BY = 'A reader asked: "{question}" Which one line answers this most plainly?'  # without an answer: before a reader is told that the book has not told it yet
NO_LINE_ANSWERS = "no line answers it: the lines tell only something near it, or nothing of it."
LINES_AT_ONCE = 250  # a choice holds 255 at most


# How two people are related is asked in Kannada with a word that says "what must she become to them?", and was answered so: "She becomes the mother of Koti and Chennaya". Only where it ends the
# question: "ಏನಾಗಬೇಕು ಅಂತ ಆಸೆ?" does ask what somebody wants to become.
# Hindi asks it with "लगना", which is "to seem" as well: "उनकी क्या लगती है?" asks who she is to them, "उसे क्या लगता है?" what he thinks.
ASKS_HOW_RELATED = re.compile(r"ಏನಾಗಬೇಕು[\s?.!]*$|(?:का|की|के)\s+(?:क्या|कौन)\s+लगत(?:ा|ी|े)(?:\s+(?:है|हैं|थी|थीं|था|थे))?[\s?.!।]*$")
HOW_RELATED = (
    '\n\nIn this question "ಏನಾಗಬೇಕು" asks how the one is related to the other: "What is she to them?" Say what somebody is to the other, as in "She is their mother.", and not what anybody becomes or '
    "has to become."
)
HOW_RELATED_IN_HINDI = (
    '\n\nIn this question "लगना" asks how the one is related to the other: "What is she to them?" Say what somebody is to the other, as in "She is their mother.", and not how anybody seems or looks.'
)

WITHOUT_IT = (
    'You wrote "{said}". The book has not come to that name yet. Write the same answer once more, in {language}, without it and '
    "without anything that you know of it. Write only the answer."
)
IN_GENERAL = (
    "The reader asks what this is in general. Write it once more in {language}, in one or two plain sentences, from general knowledge alone, with nothing of the book, of its story or of anybody in it. "
    "Write only the answer."
)


@dataclass(frozen=True)
class Told:
    """Everything the models are given for one question of one person."""

    question: str
    to_write: list  # the messages for the model that writes the answer
    state: str  # for the model that checks, before an answer: who is who, and the same lines in English
    questions: dict  # what the checking model is asked before anything may be said
    language: str  # the name of the answer's language, for the model
    code: str  # and its code
    who: str
    lines: dict  # {number: line in English}: one of these stands under an answer
    about: str = ""  # what is known of the book itself, for the model that checks
    book: object = FIRST  # the one they are asked of (`book/books.py`)
    proves: str = ""  # as `state`, for the proof of a finished answer: in writing only the lines that somebody at her place can have heard here

    def once_more(self, answer, said):
        """The messages that ask for the answer again. `said`: the words in it that make somebody of the book ours."""
        return self._again(answer, of(self.book).once_more.format(said=said, language=self.language))

    def without(self, answer, name):
        """The same where a name stands in it that the book has not come to."""
        return self._again(answer, WITHOUT_IT.format(said=name, language=self.language))

    def in_general(self, answer):
        """The same where a word or a custom was asked for, and what came leans on the book with something that nothing proves."""
        return self._again(answer, IN_GENERAL.format(language=self.language))

    def _again(self, answer, fault):
        return [*self.to_write, {"role": "assistant", "content": answer}, {"role": "user", "content": fault}]

    @property
    def said_before(self):
        """What they have said in this pause and were told, with the question itself."""
        return "\n".join(message["content"] for message in self.to_write if message["role"] != "system")

    def proof_of(self, answer):
        """What the checking model is asked about a finished answer, with `proves`."""
        asked = TO_BE_TOLD.format(question=self.question, answer=answer)
        return {name: yes_or_no(asked + question) for name, question in (PROOF | {"adds": f"Does the answer {of(self.book).adds}?"}).items()}

    def proof_by_the_sheet(self, answer):
        """(state, questions) for an answer about the book itself: what the sheet tells, and not the lines."""
        return self.about, proof_by_the_sheet(self.question, answer)

    def rests_on(self, answer):
        """[(state, questions)]: which line of the book stands under this answer, one request for each stretch of the lines that may be
        told. There is no other line in them, so none that comes later can be chosen."""
        return self._which_line(RESTS_ON.format(question=self.question, answer=answer), NO_LINE_TELLS)

    def answered_by(self):
        """The same of the question alone: which line answers it."""
        return self._which_line(ANSWERED_BY.format(question=self.question), NO_LINE_ANSWERS)

    def _which_line(self, asked, none):
        numbers = list(self.lines)
        for start in range(0, len(numbers), LINES_AT_ONCE):
            stretch = {f"{number:03}": self.lines[number] for number in numbers[start : start + LINES_AT_ONCE]}
            state = STATE.format(who=self.who, lines=as_told(self.book, dict(zip(numbers[start:], stretch.values())), lambda number, words: f"{number:03}\t{words}"))
            choice = {"type": "choice", "instructions": asked, "criteria": stretch | {NO_LINE: none}}
            yield state, {"line": choice}


def proof_by_the_sheet(question, answer):
    asked = TO_BE_TOLD.format(question=question, answer=answer)
    return {name: yes_or_no(asked + one) for name, one in PROOF_BY_THE_SHEET.items()}


def told_to(ask, question, night, notebook):
    """The one function that takes a person: `ask` is their press, `notebook` holds what is theirs and nothing else. Everything goes by the press's line, which says its book."""
    book, words, who, exchanges = night.book_at(ask.line).book, sentences(night, ask.language, notebook.reads_alone()), night.who_up_to(ask.line), notebook.exchanges(ask)
    about = about_at(night, ask.line).for_questions(question, *(earlier for earlier, _, _ in exchanges))
    instruction = (_in_writing() if ask.in_writing else INSTRUCTION).format(
        language=words["language"],
        who=who,
        people=of(book).people,
        not_told=words["not_told"],
        not_heard=words["not_heard"],
        not_known=words["not_known"],
        others=about.others,
        about=about.text((ask.language,)),
        lines=_lines(night, ask.line, ask.language),
    ) + about.beside(question, words["language"]) + _how_related(question)
    messages = [{"role": "system", "content": instruction}]
    for earlier, answer, line in exchanges:
        answer = answer or night.up_to(line, ask.language)[line]
        messages += [{"role": "user", "content": earlier}, {"role": "assistant", "content": answer}]
    messages.append({"role": "user", "content": question})
    everything, heard = night.up_to(ask.line, "en"), night.heard_up_to(ask.line, "en")
    state = STATE.format(who=who, lines=as_told(book, everything, language="en"))
    proves = STATE.format(who=who, lines=as_told(book, heard, language="en")) if ask.in_writing else state  # aloud it stays as it was measured
    return Told(
        question, messages, state, _questions(question), words["language"], ask.language, who, heard if ask.in_writing else everything,
        SHEET.format(others=about.others, about=about.text()), book, proves,
    )  # fmt: skip


def _how_related(question):
    if not ASKS_HOW_RELATED.search(question):
        return ""
    return HOW_RELATED if "ಏನಾಗಬೇಕು" in question else HOW_RELATED_IN_HINDI


def _in_writing():
    """The instruction for an answer that is read: the measured one, but for its first paragraph and two sentences."""
    _, _, rest = INSTRUCTION.partition("\n\n")
    rest = _instead(rest, "You hear only this one listener. If you are asked what the others in the club say, ask or do,", WITH_ONE_READER)
    rest = _instead(rest, "The lines the listener has heard, the last one being where the book stopped:", LINES_READ)
    return f"{IN_WRITING}\n{rest}"


def _instead(text, old, new):
    if text.count(old) != 1:
        raise LookupError("the instruction does not hold the sentence that is another one in writing")
    return text.replace(old, new)


def sentences(night, language, alone=False):
    """Svaram's fixed sentences in this language. `alone`: for somebody who reads alone, and never hears of a club."""
    words = json.loads((night.words / f"{language}.json").read_text(encoding="utf-8"))["svaram"]
    return words | {"not_heard": words["only_you"]} if alone else words


def milestone(night, language, number):
    """What the app calls the night of this number in this language."""
    return json.loads((night.words / f"{language}.json").read_text(encoding="utf-8"))["alone"]["nights"][number - 1]


def _lines(night, line, language):
    return as_told(night.book_at(line).book, night.up_to(line, language), language=language)


def _questions(question):
    return {
        "later": yes_or_no(LATER.format(question=question), LATER_YES, LATER_NO),
        "told": yes_or_no(TOLD.format(question=question), TOLD_YES, TOLD_NO),
        "about": {"type": "choice", "instructions": ABOUT.format(question=question), "criteria": KINDS},
        "itself": yes_or_no(ITSELF.format(question=question), ITSELF_YES, ITSELF_NO),
    }
