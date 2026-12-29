"""One job: Svaram comes to the club's room for one discussion, and goes when it has ended in the store. Runs in its own process."""

import asyncio
import logging
import os
import sqlite3

import aiohttp
from livekit.agents import AutoSubscribe
from sarvamai import AsyncSarvamAI

from book.languages import EVERYWHERE
from book.reading import Night
from book.sarvam import KEY_NAME
from server.db import open_db
from server.settings import club_room
from worker.discussion.answers import Answers
from worker.discussion.facts import Facts
from worker.discussion.lead import Lead
from worker.discussion.played import Played
from worker.discussion.record import Record
from worker.discussion.requests import Requests
from worker.discussion.room import ClubRoom
from worker.ear import Ear, Listening
from worker.room import Loudspeaker, SoundFromBefore, live_sound
from worker.spending import of_a_talk
from worker.voice import SarvamVoice, Voice

log = logging.getLogger(__name__)

LOOK_EVERY = 0.5  # seconds between two looks at the store: it goes within a second of the end


async def visit(context, number, db_file, spending, silent_in=(), across=(), offered=EVERYWHERE):
    """`number` is the discussion that the dispatch names. `spending`: a `worker.spending.Spending`; a discussion is paid from what
    everybody has together. `silent_in`: the languages of `Limits.only_when_asked()`; `across`: `Limits.directions()`; `offered`: `Limits.offered()`."""
    db = open_db(db_file)
    record = Record(db, number)
    if record.number is None or context.job.room.name != club_room(record.link()) or not record.is_open():
        log.warning("job %s: no open discussion %s in this room", context.job.id, number)
        db.close()
        context.shutdown("no such discussion")
        return
    await _Visit(context, record, db, spending, silent_in, across, offered).begin()


class _Visit:
    """What one job holds open, and how it is let go."""

    def __init__(self, context, record, db, spending, silent_in, across, offered):
        self._context, self._record, self._db = context, record, db
        self._night = Night(offered=offered)
        room = club_room(record.link())
        theirs = of_a_talk(room, record.is_evening())
        self._purse = spending.purse(lambda: theirs, typed=False, alone=False)
        self._http = aiohttp.ClientSession()
        self._synthesis = SarvamVoice(self._http)
        self._loudspeaker = Loudspeaker(context.room)
        self._voice = Voice(self._purse, self._synthesis, self._loudspeaker)
        self._requests = Requests(AsyncSarvamAI(api_subscription_key=os.environ[KEY_NAME]), self._purse)
        facts, answers = Facts(self._requests, self._night), Answers(self._requests, self._night)
        self._before = SoundFromBefore(context.room)
        self._played = Played(record, self._night.evening(), self._tell) if record.is_evening() else None
        was_played = {"was_played": self._played.was_saying} if self._played else {}
        self._lead = Lead(record, facts, answers, self._voice, self._open_ear, self._tell, silent_in, across=across, **was_played)
        self._room = ClubRoom(context.room, self._played or self._lead, record.number, live_sound, self._before)
        self._watching = None

    async def begin(self):
        self._context.add_shutdown_callback(self._end)
        await self._context.connect(auto_subscribe=AutoSubscribe.SUBSCRIBE_NONE)
        if self._room.has_another_worker():
            log.info("discussion %s: another worker is there already", self._record.number)
            self._context.shutdown("another worker is there")
            return
        if self._played:
            self._played.begin(self._lead)
        self._room.look_around()
        self._watching = asyncio.create_task(self._watch())
        log.info("discussion %s: in the room", self._record.number)

    def _open_ear(self, language, hearer):
        self._loudspeaker.publish()
        terms = self._night.key_terms(language, self._record.line())
        return Ear(lambda: Listening(language, terms), self._purse, hearer, terms)

    def _tell(self, message, people=None):
        self._room.tell(message, people)

    async def _watch(self):
        while self._is_open():
            await asyncio.sleep(LOOK_EVERY)
        self._context.shutdown("the discussion has ended")

    def _is_open(self):
        try:
            return self._record.is_open()
        except sqlite3.OperationalError:  # somebody else was writing for long: look again
            return True

    async def _end(self):
        if self._watching:
            self._watching.cancel()
        parts = (self._lead, self._room, self._requests, self._voice, self._synthesis, self._before, self._loudspeaker)
        for part in filter(None, (self._played, *parts, self._http)):
            try:
                await asyncio.wait_for(part.close(), 2)
            except Exception as problem:  # the others must be let go all the same
                log.warning("%s did not close: %s", type(part).__name__, type(problem).__name__)
        self._db.close()
        log.info("discussion %s: gone", self._record.number)
