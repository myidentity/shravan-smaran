"""The cards of a night's part, from its lines to the ones that stand. It is given the night, and nobody: they are the same for everybody."""

from functools import partial

from book.cards import GIVEN, LONGEST, Card, is_short
from worker.smaran.at_once import at_once
from worker.smaran.given import for_the_part
from worker.smaran.languages import in_every_language
from worker.smaran.proved import proved
from worker.smaran.read_back import read_back, texts_of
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
        card = await proved(card, self._given, self._client, self._purse, note)
        if card is None or not self._has_room(card, note):
            return None
        card = await in_every_language(card, self._given, self._night, self._client, self._purse, note)
        return card if card and self._has_room(card, note) else None

    def _has_room(self, card, note):
        lines = {language: self._night.lines(language)[card.line] for language in self._night.ready()}
        if is_short(card, lines):
            return True
        for part, text in (*texts_of(card), ("line", lines)):
            for language, words in text.items():
                if len(words) > LONGEST[part]:
                    note(f"too long for its place: {part} in {language}, {len(words)} letters")
        return False


def _another(card):
    return f"another card stands on line {card.line}"
