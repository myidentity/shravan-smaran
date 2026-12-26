"""The cards of a night's part, from its lines to the ones that stand. It is given the night, and nobody: they are the same for everybody."""

from dataclasses import replace
from functools import partial

from book.cards import GIVEN, LONGEST, TOGETHER, Card
from worker.smaran.at_once import at_once
from worker.smaran.given import ENGLISH, for_the_part
from worker.smaran.languages import in_every_language
from worker.smaran.proved import ENOUGH, proved, still_answers, that_can_be_read
from worker.smaran.read_back import read_back
from worker.smaran.sentence import its_sentence
from worker.smaran.titles import with_other_titles
from worker.smaran.written import cards_for, unless_silent

ASKED_AT_MOST = 4  # times, for six cards each: again only while fewer stand than are given


class Making:
    """`record` is a `Record`: it is told what became of each card. `kept`: the cards that are there already, those that were dropped too. `after`: the highest
    number of a card of the night before."""

    def __init__(self, night, client, purse, record, kept=(), after=0):
        self._night, self._given = night, for_the_part(night)
        self._client, self._purse, self._record = client, purse, record
        self._taken = {card.line for card in kept if not card.dropped}
        self._known = {card.question[ENGLISH] for card in kept}
        self._first = max((card.number for card in kept), default=after) + 1

    async def cards(self):
        """Every new card that stands, in the book's order with its number, no two on one line of the book. Raises Plain where Sarvam refuses or
        the money ends."""
        stand = {}  # {line of the book: (the card, what is kept of it)}
        for _ in range(ASKED_AT_MOST):
            await self._that_stand(await cards_for(self._given, self._client, self._purse, self._left_out), stand)
            if len(self._taken) + len(stand) >= GIVEN:
                break
        return self._numbered(stand)

    async def with_new_titles(self, rows):
        """The same of cards that fell by their title alone (`titles.py`)."""
        stand = {}
        for row in rows:
            for card in await with_other_titles(row, self._client, self._purse):
                before = len(stand)
                await self._that_stand([card], stand)
                if len(stand) > before:
                    break
        return self._numbered(stand)

    def _numbered(self, stand):
        made = []
        for number, line in enumerate(sorted(stand), self._first):
            card, kept = stand[line]
            kept["number"] = number
            made.append(Card(number, line, card.question, card.title, list(card.points)))
        return made

    async def read_back(self, cards):
        """{number: what came back of its other languages}, see `read_back.py`."""
        rows = await at_once([partial(read_back, card, self._given, self._night, self._client, self._purse) for card in cards])
        came = {card.number: each for card, each in zip(cards, rows)}
        for kept in self._record.cards:
            kept["read_back"] = came.get(kept["number"], [])
        return came

    async def _that_stand(self, cards, stand):
        kept = [self._record.card(card) for card in cards]
        wholes = await at_once([partial(self._whole, card, one["notes"].append) for card, one in zip(cards, kept)])
        for card, one in zip(wholes, kept):
            if card and card.line in self._taken | stand.keys():
                one["notes"].append(f"another card stands on line {card.line}")
            elif card:
                stand[card.line] = card, one

    def _left_out(self, card, why):
        self._record.card(card)["notes"].append(why)

    async def _whole(self, card, note):
        """The card, proved, in every language, with room for all of it, and with the book's sentence that it rests on; or None."""
        return await unless_silent(self._through(card, note), note)

    async def _through(self, card, note):
        """Looked at for its length twice: what is too long in English is not put into another language."""
        if card.question[ENGLISH] in self._known:
            note("it is there already, or was dropped")
            return None
        card = await proved(card, self._given, self._client, self._purse, note)
        card = card and await self._with_room(card, note)
        card = card and await in_every_language(card, self._given, self._night, self._client, self._purse, note)
        card = card and await self._with_room(card, note)
        line = card and await its_sentence(card, self._given, self._night, self._client, self._purse, note)
        return replace(card, line=line) if line else None

    async def _with_room(self, card, note):
        """The card without the points for which there is no room in some language, if what is left answers its question; or None. A question or a
        title that is too long takes the card along."""
        for part, text in (("question", card.question), ("title", card.title)):
            if long := _too_long(part, text):
                note(f"too long for its place: {part} in {long}")
                return None
        stay = _with_room_together(card, note)
        if len(stay) == len(card.points):
            return card
        stay = that_can_be_read(card, stay, note)
        if len(stay) < ENOUGH:
            note("no point is left")
            return None
        card = replace(card, points=tuple(card.points[n] for n in stay))
        return card if await still_answers(card, self._given, self._client, self._purse, note) else None


def _with_room_together(card, note):
    """The places of the points that have room: each by itself, and all of them together. The last goes first."""
    stay = []
    for n, point in enumerate(card.points):
        if long := _too_long("point", point):
            note(f"left out, too long for its place in {long}: {point[ENGLISH]}")
        else:
            stay.append(n)
    while any(sum(len(card.points[n][language]) for n in stay) > TOGETHER for language in card.title):
        note(f"left out, there is no room for it beside the others: {card.points[stay.pop()][ENGLISH]}")
    return stay


def _too_long(part, text):
    """In which language, and with how many letters; or None."""
    return next((f"{language}, {len(words)} letters" for language, words in text.items() if len(words) > LONGEST[part]), None)


def _another(card):
    return f"another card stands on line {card.line}"
