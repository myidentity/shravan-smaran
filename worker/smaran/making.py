"""The cards of a night's part, from its lines to the ones that stand. It is given the night, and nobody: they are the same for everybody."""

from dataclasses import replace
from functools import partial

from book.cards import GIVEN, LONGEST, Card
from worker.smaran.at_once import at_once
from worker.smaran.given import ENGLISH, for_the_part
from worker.smaran.languages import in_every_language
from worker.smaran.proved import ENOUGH, proved, still_answers, that_can_be_read
from worker.smaran.read_back import read_back
from worker.smaran.written import cards_for, unless_silent

ASKED_AT_MOST = 2  # times, for six cards each: once more where fewer stand than are given


class Making:
    """`record` is a `Record`: it is told what became of each card."""

    def __init__(self, night, client, purse, record):
        self._night, self._given = night, for_the_part(night)
        self._client, self._purse, self._record = client, purse, record

    async def cards(self):
        """Every card that stands, in the book's order with its number, no two on one line of the book. Raises Plain where Sarvam refuses or the
        money ends."""
        stand = {}  # {line of the book: (the card, what is kept of it)}
        for _ in range(ASKED_AT_MOST):
            await self._six_more(stand)
            if len(stand) >= GIVEN:
                break
        made = []
        for number, line in enumerate(sorted(stand), 1):
            card, kept = stand[line]
            kept["number"] = number
            made.append(Card(number, line, card.question, card.title, list(card.points)))
        return made

    async def read_back(self, cards):
        """{number: what came back of its other languages}, see `read_back.py`."""
        rows = await at_once([partial(read_back, card, self._given, self._client, self._purse) for card in cards])
        came = {card.number: each for card, each in zip(cards, rows)}
        for kept in self._record.cards:
            kept["read_back"] = came.get(kept["number"], [])
        return came

    async def _six_more(self, stand):
        cards = await cards_for(self._given, self._client, self._purse, self._left_out)
        kept = [self._record.card(card) for card in cards]
        wholes = await at_once([partial(self._whole, card, set(stand), one["notes"].append) for card, one in zip(cards, kept)])
        for card, one in zip(wholes, kept):
            if card and card.line in stand:
                one["notes"].append(_another(card))
            elif card:
                stand[card.line] = card, one

    def _left_out(self, card, why):
        self._record.card(card)["notes"].append(why)

    async def _whole(self, card, taken, note):
        """The card, proved, in every language, and with room for all of it; or None."""
        if card.line in taken:
            note(_another(card))
            return None
        return await unless_silent(self._through(card, note), note)

    async def _through(self, card, note):
        """Looked at for its length twice: what is too long in English is not put into another language."""
        card = await proved(card, self._given, self._client, self._purse, note)
        card = card and await self._with_room(card, note)
        card = card and await in_every_language(card, self._given, self._night, self._client, self._purse, note)
        return card and await self._with_room(card, note)

    async def _with_room(self, card, note):
        """The card without the points that are too long in some language, if what is left answers its question; or None. A question, a title or a
        sentence of the book that is too long takes the card along."""
        lines = {language: self._night.lines(language)[card.line] for language in self._night.ready()}
        for part, text in (("question", card.question), ("title", card.title), ("line", lines)):
            if long := _too_long(part, text):
                note(f"too long for its place: {part} in {long}")
                return None
        long = [_too_long("point", point) for point in card.points]
        if not any(long):
            return card
        for point, why in zip(card.points, long):
            if why:
                note(f"left out, too long for its place in {why}: {point[ENGLISH]}")
        stay = that_can_be_read(card, [n for n, why in enumerate(long) if not why], note)
        if len(stay) < ENOUGH:
            note("no point is left")
            return None
        card = replace(card, points=tuple(card.points[n] for n in stay))
        return card if await still_answers(card, self._given, self._client, self._purse, note) else None


def _too_long(part, text):
    """In which language, and with how many letters; or None."""
    return next((f"{language}, {len(words)} letters" for language, words in text.items() if len(words) > LONGEST[part]), None)


def _another(card):
    return f"another card stands on line {card.line}"
