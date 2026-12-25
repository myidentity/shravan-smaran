"""The making of cards, in the worker's program: no job of LiveKit's, for those end with their room."""

import asyncio
import logging
import os
import time

from sarvamai import AsyncSarvamAI

from book.ledger import LEDGER
from book.reading import Night
from book.sarvam import KEY_NAME
from server.db import open_db
from worker.asking import Purse
from worker.handover import read_talk
from worker.notebook import Notebook
from worker.smaran.given import for_a_discussion, for_a_night
from worker.smaran.proved import proved
from worker.smaran.shelf import Shelf
from worker.smaran.voices import Voices
from worker.smaran.written import cards_for
from worker.spending import Spending, Whose

log = logging.getLogger(__name__)  # numbers and kinds, never a word of a card or of a person

LOOKS_EVERY = 1.0  # seconds
CARDS = Whose("cards", None)  # for whom they are paid, in the ledger: a card of a discussion belongs to several


async def make_cards(db_path, limit, limits):
    """Looks every second for what is wanted (`card_sets`, `card_sounds`) and makes it, until it is cancelled. `limit`: the rupees
    that the ledger may reach. `limits`: a `server.limits.Limits`; the cards are paid from what everybody has together in a day. Nothing that goes wrong here may end the worker."""
    try:
        client = AsyncSarvamAI(api_subscription_key=os.environ[KEY_NAME])
        db = open_db(db_path)
    except Exception as problem:
        log.error("the making of cards could not begin: %s", type(problem).__name__)
        return
    try:
        spending = Spending(Purse(LEDGER, limit=limit), limits, time.time)
        await keep_making(db, Night(), client, spending.purse(lambda: CARDS, typed=False, alone=False))
    finally:
        db.close()


async def keep_making(db, night, client, purse):
    """Cards and voices, side by side: somebody who has pressed "Read it to me" does not wait for the cards of another."""
    sets, voices = Sets(db, night, client, purse), Voices(db, client, purse)
    await asyncio.gather(_every_second(sets.next), _every_second(voices.next))


async def _every_second(make_next):
    while True:
        try:
            while await make_next():
                pass
        except Exception as problem:
            log.warning("could not look for what is wanted: %s", type(problem).__name__)
        await asyncio.sleep(LOOKS_EVERY)


class Sets:
    """Makes one set of cards after another."""

    def __init__(self, db, night, client, purse):
        self._db, self._night, self._client, self._purse = db, night, client, purse
        self._shelf, self._begun = Shelf(db), False

    async def next(self):
        """Makes the set that has waited longest; False if none is wanted."""
        if not self._begun:
            self._shelf.begin()
            self._begun = True
        wanted = self._shelf.next_set()
        if wanted is None:
            return False
        try:
            given, holders = self._given(wanted)
            cards = await self._cards(given) if given.author else []
            there = self._shelf.put(wanted, cards, holders)
            log.info("cards %s: %s", wanted.number, len(cards) if there else "another program was quicker")
        except Exception as problem:  # whatever went wrong: no card is there, and the set is tried again or has failed
            log.warning("cards %s, try %s: %s", wanted.number, wanted.tries, type(problem).__name__)
            self._shelf.not_made(wanted)
        return True

    def _given(self, wanted):
        """What the models are given, from the one context or from the other, and who gets the cards."""
        if wanted.discussion is None:
            holders = self._shelf.languages([wanted.person])
            notebook = Notebook(self._db, wanted.person)
            return for_a_night(notebook, self._languages(holders), wanted.line, self._night), holders
        talk = read_talk(self._db, wanted.discussion)
        holders = self._shelf.languages(talk.people)
        return for_a_discussion(talk, self._languages(holders), self._night), holders

    def _languages(self, holders):
        """Those of the holders, and every other that somebody can choose: whoever changes theirs later finds the cards in it."""
        return {*holders.values(), *self._night.ready()}

    async def _cards(self, given):
        written = await cards_for(given, self._client, self._purse)
        return [good for card in written if (good := await proved(card, given, self._client, self._purse))]
