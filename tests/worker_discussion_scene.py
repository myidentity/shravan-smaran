"""A discussion for the worker's tests: people with microphones, and Svaram among them. Everything but LiveKit and Sarvam is the
real thing; the clock is made up."""

import asyncio
import json
from types import SimpleNamespace

import pytest

from tests.worker_discussion_kit import discussion_in, rows_of
from tests.worker_discussion_sarvam import Sarvam
from tests.worker_stand_ins import ANNA, BINA, Loudspeaker, Synthesis, club_in, now, play, purse_in
from worker.discussion.answers import Answers
from worker.discussion.facts import Facts
from worker.discussion.lead import Lead
from worker.discussion.record import Record
from worker.discussion.requests import Requests
from worker.voice import Voice


class EarStandIn:
    def __init__(self, language, hearer):
        self.language, self.hearer, self.open, self.flushed, self.heard = language, hearer, True, 0, []
        self.when_flushed = lambda: None

    def push(self, frame):
        self.heard.append(frame)

    def flush(self):
        self.flushed += 1
        self.when_flushed()

    async def close(self):
        self.open = False


class Scene:
    """`told`: all that was told, each with its time, to whom (None: everybody) and what stood in the store by then. `across`: from which language into which what is said aloud is
    put onto the others' pages; into none unless a test says so."""

    def __init__(self, folder, night, sarvam=None, synthesis=None, purse=None, people=(ANNA, BINA), db=None, silent_in=(), across=()):
        self.db, self.night, self.sarvam = db or club_in(folder), night, sarvam or Sarvam()
        self.synthesis, self.loudspeaker, self.people = synthesis or Synthesis(), Loudspeaker(), people
        self.purse, self.silent_in, self.across = purse or purse_in(folder), silent_in, across
        self.discussion, self.number = self._discussion()
        self.told, self.ears, self.microphones = [], {}, {}

    def _discussion(self):
        return discussion_in(self.db, people=self.people)

    def start(self):
        self.began = now()
        requests = Requests(self.sarvam, self.purse)
        self.voice = Voice(self.purse, self.synthesis, self.loudspeaker)
        self.lead = Lead(
            Record(self.db, self.number), Facts(requests, self.night), Answers(requests, self.night), self.voice, self._open_ear, self._tell,
            self.silent_in, across=self.across,
        )
        for person in self.people:
            self.lead.came(person)
        self.told.clear()  # that nobody is heard and nobody asks

    def _open_ear(self, language, hearer):
        ear = EarStandIn(language, hearer)
        self.ears.setdefault(hearer.person, []).append(ear)
        return ear

    def _tell(self, message, people=None):
        self.told.append(SimpleNamespace(at=now() - self.began, to=people, stored=rows_of(self.db, self.discussion), **message))

    # What people do.

    def opens(self, person):
        """Their microphone opens, and the ear stands at once."""
        self.microphones[person] = self.lead.microphone_came(person)
        if self.microphones[person]:
            self.ears[person][-1].hearer.ear_open()

    def closes(self, person):
        self.lead.microphone_went(self.microphones.pop(person))

    def presses(self, person, button):
        self.lead.page_says(person, json.dumps({"t": button}).encode())

    def types(self, person, text, q=71, **more):
        """They send a whole question in letters."""
        self.lead.page_says(person, json.dumps({"t": "ask", "q": q, "text": text, **more}).encode())

    async def says(self, person, text, seconds=1.0):
        """They speak for so long; the ear writes it down as they fall quiet."""
        hearer = self.ears[person][-1].hearer
        hearer.speech_began()
        await asyncio.sleep(seconds)
        if text:
            hearer.words(text)
        hearer.speech_ended()

    # What came of it.

    def of(self, kind):
        return [message for message in self.told if message.t == kind]

    @property
    def kinds(self):
        return [message.t for message in self.told]

    @property
    def said(self):
        return [(one.person, one.kind, one.english) for one in rows_of(self.db, self.discussion)]


@pytest.fixture
def run(tmp_path, made_night):
    def run(walk, **with_it):
        scene = Scene(tmp_path, made_night, **with_it)

        async def whole():
            scene.start()
            await walk(scene)
            await asyncio.sleep(0.5)

        play(whole())
        return scene

    return run
