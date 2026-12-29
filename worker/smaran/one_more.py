"""Cards that stand, put into one language more, by the road that every other language of a card has gone (`languages.py`). Only what is lacking in that language is asked for, and only of cards that are
given: no text of another language, no number, no order and no card that was dropped changes. What does not come right, or has no room, is left out and told; such a card is not given in that language
until somebody has put it right by hand.
"""

from dataclasses import replace
from functools import partial
from types import SimpleNamespace

from book.cards import GIVEN, LONGEST, TOGETHER
from book.languages import LANGUAGES
from book.sarvam import Plain
from worker.checks import check
from worker.into_language import PUT_INTO, SAYS_THE_SAME, put_into
from worker.smaran.at_once import at_once
from worker.smaran.given import ENGLISH, for_the_part
from worker.smaran.languages import ASKS_THE_SAME, QUESTION_INTO, TITLE_INTO, words_for
from worker.smaran.proved import SILENT
from worker.smaran.read_back import read_back, texts_of
from worker.smaran.written import twice, unless_silent
from worker.writer import write

ROOM = "It has at most {most} letters, with the spaces.\n"  # said of each text here, for no other language has made room for it by leaving a point out
TASKS = {"question": (QUESTION_INTO, ASKS_THE_SAME), "title": (TITLE_INTO, SAYS_THE_SAME), "point": (PUT_INTO, SAYS_THE_SAME)}
TOO_LONG = SimpleNamespace(noul=0.0)  # as if the model that checks had said no: then it is asked for once more, and nothing is paid for a look at it


def lacking(cards, language):
    """Of a file's cards those that are given and do not stand in this language yet."""
    given = [card for card in cards if not card.dropped][:GIVEN]
    return [card for card in given if not card.stands_in(language)]


def must_have_its_lines(night, language, cards):
    """Raises Plain where a card cannot be put into this language at all: no words of the page's, no text of the part, or a sentence of the book under it that has no room."""
    name, lines = LANGUAGES[language].name, night.lines(language)
    if not (night.words / f"{language}.json").exists():
        raise Plain(f"The page has no words in {name} yet.")
    if gone := [card.line for card in cards if card.line not in lines]:
        raise Plain(f"The book has no line {gone[0]} in {name} yet.")
    if long := [f"line {card.line}, under card {card.number}, has {len(lines[card.line])} letters" for card in cards if len(lines[card.line]) > LONGEST["line"]]:
        raise Plain(f"In {name} {'; '.join(long)}: there is room for {LONGEST['line']}.")


class OneMore:
    """`record` is a `Record`: of each card it keeps what came, what did not and why, and how it came back in English."""

    def __init__(self, night, language, client, purse, record):
        self._night, self._language, self._given = night, language, for_the_part(night)
        self._client, self._purse, self._record, self._words = client, purse, record, words_for(night, language)

    async def added(self, cards, todo):
        """(all these cards in their order, those of `todo` with every text that came right in this language; {number: what is told of it})."""
        came = {card.number: one for card, one in zip(todo, await at_once([partial(self._with_it, card) for card in todo]))}
        return [came[card.number][0] if card.number in came else card for card in cards], {number: notes for number, (_, notes) in came.items()}

    async def read_back(self, cards):
        """{number: what came back of this language alone}, see `read_back.py`."""
        rows = await at_once([partial(read_back, seen(card, self._language), self._given, self._night, self._client, self._purse) for card in cards])
        came = {card.number: each for card, each in zip(cards, rows)}
        for kept in self._record.cards:
            kept["read_back"] = came.get(kept["number"], [])
        return came

    async def _with_it(self, card):
        notes, parts = [], []
        for part, text in texts_of(card):
            parts.append(text if self._language in text else await self._put(part, text, notes))
        question, title, *points = parts
        letters = sum(len(point.get(self._language, "")) for point in points)
        if letters > TOGETHER:
            notes.append(f"its points have {letters} letters together, and there is room for {TOGETHER}: {points[-1].pop(self._language)}")
        whole = replace(card, question=question, title=title, points=points)
        self._record.cards.append({"number": card.number, "line": card.line, "language": self._language, **{f"{part}_{n}": text for n, (part, text) in enumerate(texts_of(whole))}, "notes": notes, "read_back": []})
        return whole, notes

    async def _put(self, part, text, notes):
        """The text with this language beside the others, or as it was."""
        task, same = TASKS[part]
        one = _OneText(self._client, self._purse, LONGEST[part])
        put = put_into(text[ENGLISH], self._language, self._words, self._given.state, one.write, one.check, task + ROOM.format(most=LONGEST[part]), same, self._night.book)
        came = await unless_silent(put, notes.append)
        if came is None:
            notes.append(f"its {part} did not come right: “{text[ENGLISH]}”; last there was “{one.text}”")
            return dict(text)
        return {**text, self._language: came.rstrip(".।") if part == "title" else came}


class _OneText:
    """What `put_into` asks through, for one text: it remembers what was written last, and asks nobody about one that has no room."""

    def __init__(self, client, purse, most):
        self._client, self._purse, self._most, self.text = client, purse, most, ""

    async def write(self, messages):
        self.text = await twice(lambda: write(self._client, self._purse, messages), SILENT)
        return self.text

    async def check(self, state, questions):
        if len(self.text) > self._most:
            return {name: TOO_LONG for name in questions}
        return await twice(lambda: check(self._client, self._purse, state, questions), SILENT)


def seen(card, language):
    """The card in English and in this language, and in no other."""
    question, title, *points = ({code: text[code] for code in (ENGLISH, language)} for _, text in texts_of(card))
    return replace(card, question=question, title=title, points=points)
