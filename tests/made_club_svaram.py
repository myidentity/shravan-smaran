"""The real Svaram of a talk, on the made-up LiveKit (`made_call.py`) and the made-up Sarvam (`worker_discussion_sarvam.py`): what a walk with two
real pages needs."""

import asyncio

from server.db import open_db
from tests.worker_stand_ins import Loudspeaker, Synthesis, purse_in
from worker.discussion.answers import Answers
from worker.discussion.facts import Facts
from worker.discussion.lead import Lead
from worker.discussion.played import Played
from worker.discussion.record import Record
from worker.discussion.requests import Requests
from worker.voice import Voice

LOOK_EVERY = 0.2


class EarOf:
    """The made-up ear: words come to it as text."""

    def __init__(self, hearer):
        self.hearer = hearer
        asyncio.get_running_loop().call_soon(hearer.ear_open)

    def push(self, frame):
        pass

    def flush(self):
        pass

    async def close(self):
        pass


class ClubSvaram:
    """`across`: from which language into which what is said aloud is put onto the others' pages; into none unless a walk says so."""

    def __init__(self, room, sarvam, silent_in=(), across=()):
        self.room, self.microphones = room, {}
        self.db = open_db(room.folder / "club.db")
        self.record, purse = Record(self.db, room.number), purse_in(room.folder)
        self.requests = Requests(sarvam, purse)
        self.voice = Voice(purse, Synthesis(), Loudspeaker())
        facts, answers = Facts(self.requests, room.night), Answers(self.requests, room.night)
        self.played = Played(self.record, room.night.evening(), self._tell) if self.record.is_evening() else None
        was_played = {"was_played": self.played.was_saying} if self.played else {}
        self.lead = Lead(self.record, facts, answers, self.voice, lambda language, hearer: EarOf(hearer), self._tell, silent_in, across=across, **was_played)
        if self.played:
            self.played.begin(self.lead)
        self.front = self.played or self.lead  # what the room tells
        self.watching = asyncio.get_running_loop().create_task(self._watch())

    def _tell(self, message, people=None):
        for person in [None] if people is None else people:
            self.room.tell(message, person)

    async def _watch(self):
        """As the worker does: when the talk has ended in the store, it goes."""
        while self.record.is_open():
            await asyncio.sleep(LOOK_EVERY)
        self.watching = None
        await self.room.leave()

    def came(self, person):
        self.front.came(person)

    def went(self, person):
        self.front.went(person)

    def track_came(self, key, person, name):
        if name == f"talk-{self.room.number}":
            self.microphones[key] = self.front.microphone_came(person)

    def track_went(self, key):
        if member := self.microphones.pop(key, None):
            self.front.microphone_went(member)

    def page_says(self, person, data):
        self.front.page_says(person, data)

    async def hears(self, key, text):
        if member := self.microphones.get(key):
            member.speech_began()
            await asyncio.sleep(0.3)
            member.words(text)
            member.speech_ended()

    async def close(self):
        if self.watching:
            self.watching.cancel()
        if self.played:
            await self.played.close()
        await self.lead.close()
        await self.requests.close()
        await self.voice.close()
        self.db.close()
