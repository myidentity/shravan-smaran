"""What a person asked, as cards of their own. It runs in the server's process, as `worker/written.py` does, and reads the table `questions` through
a `Notebook`, which takes one person. The server hands the words on to that person's one page and keeps none.

An answer in writing was proved before it was shown. One that was given aloud was not: such a question is asked once more, through the
very function that answers a typed one, and its card shows the answer that comes then.

Where an answer in writing is only the book's own line (`Limits.only_the_book`), so is every card, also of an answer that was written before that was set.
"""

import asyncio
import logging
import secrets
import unicodedata
from collections import deque
from dataclasses import dataclass, replace

from book.about import about_at
from book.books import number_at
from book.cards import SIDES
from server.limits import holds_for
from server.smaran.days import today as day_of
from worker.asking import OutOfMoney
from worker.judge import ANSWER, LINE
from worker.notebook import Notebook, card_at

log = logging.getLogger(__name__)

NONE = "none"  # nothing came that may stand on a card
WORD_BYTES = 32  # of chance in the word of a card's sound, as in that of an answer


@dataclass(frozen=True)
class OwnCard:
    """`numbers`: of every question of theirs with these words. The rest is of the newest of them that was asked before today."""

    numbers: tuple
    first: str  # the day on which it was asked for the first time
    asked: str  # and on which this one was
    language: str
    question: str
    answer: str  # empty: the book's sentence is the whole answer
    quote: str | None
    word: str | None  # of its sound
    book: str  # the `id` of the book of which they asked


class Own:
    """The cards that can be made of the questions in `db`. `only_the_book`: as `Limits.only_the_book` gives it."""

    def __init__(self, db, night, only_the_book=()):
        self._db, self._night, self._only_the_book = db, night, only_the_book

    def cards(self, person, today):
        """Those of one person, in the order in which they were first asked. The same words twice are one card."""
        alike = {}
        for one in self._asked(person):
            if self._on_card(one):
                alike.setdefault(_words(one), []).append(one)
        return [self._card(ones, today) for ones in alike.values()]

    def name(self, person):
        """Give each a word at which it can be read aloud."""
        notebook = Notebook(self._db, person)
        for one in self._asked(person):
            if self._on_card(one) and one.card_word is None:
                notebook.name_card(one.number, secrets.token_urlsafe(WORD_BYTES))

    def aloud(self, person):
        """({the number of each question that was answered aloud: the day it was asked}, the numbers of those that are still to be asked again, the
        oldest first). Not one whose words were asked anew since: the newer answer is the card's."""
        waiting, newer, everything = [], set(), self._asked(person)
        for one in reversed(everything):
            waits = one.aloud and one.again is None
            if waits and _words(one) not in newer:
                waiting.insert(0, one.number)
            if waits or self._on_card(one):
                newer.add(_words(one))
        return {one.number: day_of(one.pressed_at) for one in everything if one.aloud}, waiting

    def _asked(self, person):
        """What they asked, but for the shelf of books: which of them is here is another thing tomorrow, and nothing to remember a story by."""
        return [one for one in Notebook(self._db, person).for_cards() if not about_at(self._night, one.asked_at).is_of_the_shelf(one.question)]

    def _on_card(self, one):
        return _on_card(one, self._night, self._only_the_book)

    def _card(self, ones, today):
        shown = next((one for one in reversed(ones) if day_of(one.pressed_at) < today), ones[-1])
        answer, line = self._on_card(shown)
        return OwnCard(
            numbers=tuple(one.number for one in ones),
            first=day_of(ones[0].pressed_at),
            asked=day_of(shown.pressed_at),
            language=shown.language,
            question=shown.question,
            answer=answer,
            quote=self._night.line(shown.language, line),
            word=shown.card_word,
            book=self._night.book_at(shown.asked_at).book.key,
        )


class Again:
    """The questions that are asked once more: one after the other, and none begins while a question in writing is under way. So whoever types never
    stands in line behind one, and finds places at Sarvam beside the one that has begun.

    `judged(notebook)` is a context that gives a `worker.judge.Judge` whose turn has come; `nobody_types` an event that is set while that is so."""

    def __init__(self, db, judged, nobody_types):
        self._db, self._judged, self._nobody_types = db, judged, nobody_types
        self._line, self._task = deque(), None

    def ask(self, person, questions, told):
        """`told()` is called when one of them has been asked, whatever came of it."""
        self._line.extend((person, question, told) for question in questions)
        if self._task is None or self._task.done():
            self._task = asyncio.get_running_loop().create_task(self._work())

    async def _work(self):
        while self._line:
            await self._nobody_types.wait()
            person, question, told = self._line.popleft()
            try:
                if await self._one(person, question):
                    told()
            except Exception as problem:  # its text may hold their words, so only its kind is logged
                log.warning("question %s could not be asked again: %s", question, type(problem).__name__)

    async def _one(self, person, question):
        """Says whether it was asked. What goes wrong after the beginning is no card for good: nothing is paid twice."""
        notebook = _AsItStoodThen(self._db, person, question)
        found = notebook.asked_aloud(question)
        if found is None:
            return False
        ask, words = found
        async with self._judged(notebook) as judge:
            if not notebook.begin_again(question):
                return False
            kind, text, line = await _answered(judge, replace(ask, way="eye"), words)
            notebook.end_again(question, kind, text, line)
            log.info("question %s was asked again: %s", question, kind)
            return True

    async def close(self):
        """What waits is asked when they come the next time; the one that has begun never."""
        self._line.clear()
        if self._task:
            self._task.cancel()
            await asyncio.gather(self._task, return_exceptions=True)


class _AsItStoodThen(Notebook):
    """For one question that is asked again. The models are given what stood before it in its pause as far as that was proved: not its old answer, which
    was not, and nothing that came after it."""

    def __init__(self, db, person, question):
        super().__init__(db, person)
        self._question = question

    def exchanges(self, ask):
        return self.proved_before(ask, self._question)


async def _answered(judge, ask, words):
    """What came: (the kind, the answer, the number of the book's line)."""
    try:
        answer = await judge.answer(ask, words)
    except OutOfMoney:
        return NONE, None, None
    if answer.kind not in (ANSWER, LINE):
        return NONE, None, None
    needs_a_line = answer.kind == ANSWER and not answer.by_the_sheet
    line = await judge.line_under(ask, words, answer.proved) if needs_a_line else answer.rests_on
    return answer.kind, answer.text, line and line.line


def _on_card(one, night, only_the_book):
    """(the answer, the number of the book's line) that its card shows, or None if it has none: what was said aloud is never shown. A line before the part
    is not shown either, for nobody has read it in the app; where it was the whole answer, there is no card. Nor is there one without a line in a book and a language in which no word of a model is shown."""
    if one.aloud and one.again not in (ANSWER, LINE):
        return None
    answer, line = (one.again_text, one.again_line) if one.aloud else (one.answer, one.line)
    line = line if line is None or line >= night.book_at(line).first else None
    if holds_for(only_the_book, one.language, night.book_at(one.asked_at).book.key):
        answer = ""
    return (answer, line) if answer or line is not None else None


def _words(one):
    """By which two questions are the same: the book, the language, and the words without spaces, marks and capitals."""
    plain = unicodedata.normalize("NFKC", one.question).casefold()
    return number_at(one.asked_at), one.language, "".join(letter for letter in plain if unicodedata.category(letter)[0] in "LMN") or plain


def read_aloud(db, night, word, side, only_the_book=()):
    """(whose it is, the words, their language) of one side of the card at `/said/<word>/<side>`, or None."""
    found = card_at(db, word) if side in SIDES else None
    if found is None:
        return None
    person, number = found
    one = next(one for one in Notebook(db, person).for_cards() if one.number == number)
    if side == "front":
        return person, one.question, one.language
    if (shown := _on_card(one, night, only_the_book)) is None:
        return None
    answer, line = shown
    return person, " ".join(text for text in (answer, night.line(one.language, line)) if text), one.language
