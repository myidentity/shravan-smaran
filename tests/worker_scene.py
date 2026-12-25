"""One person with an open microphone, for the worker's tests: everything but LiveKit and Sarvam is the real thing."""

import asyncio
from types import SimpleNamespace

import pytest

from tests.worker_stand_ins import ANNA, Loudspeaker, Sarvam, Synthesis, club_in, notebook_of, now, play, press, purse_in
from worker.judge import Judge
from worker.talk import Talk
from worker.talk_in_writing import TalkInWriting
from worker.voice import Voice


class EarStandIn:
    def __init__(self):
        self.open, self.flushed_at = True, []
        self.when_flushed = lambda: None

    def flush(self):
        self.flushed_at.append(now())
        self.when_flushed()

    async def close(self):
        self.open = False


class Scene:
    """One person with an open microphone. `her` and the page do things; `told` is all the page was told, with times."""

    def __init__(self, folder, night, sarvam=None, person=ANNA, purse=None, synthesis=None, line=7, db=None, way="ear"):
        self.db, self.sarvam, self.synthesis = db or club_in(folder), sarvam or Sarvam(), synthesis or Synthesis()
        self.notebook, self.loudspeaker, self.ear = notebook_of(self.db, person), Loudspeaker(), EarStandIn()
        purse = purse or purse_in(folder)
        self.voice = Voice(purse, self.synthesis, self.loudspeaker)
        self.judge = Judge(self.sarvam, purse, night, self.notebook)
        self.person, self.line, self.way, self.night, self.told, self.began = person, line, way, night, [], None

    def start(self):
        self.began = now()
        self.number = press(self.db, self.person, line=self.line, way=self.way)
        ask = self.notebook.ask(self.number)
        if ask.in_writing:
            self.talk = TalkInWriting(ask, lambda hearer: self.ear, self.judge, self.night, self.notebook, self._tell)
        else:
            self.talk = Talk(ask, lambda hearer: self.ear, self.judge, self.voice, self.notebook, self._tell)
        self.talk.ear_open()

    def _tell(self, message):
        stored = [dict(row) for row in self.db.execute("SELECT * FROM questions ORDER BY id")]
        self.told.append(SimpleNamespace(at=now() - self.began, stored=stored, **message))

    async def says(self, text, seconds=1.0):
        """She speaks for so long; the ear writes it down a little later."""
        self.talk.speech_began()
        await asyncio.sleep(seconds)
        if text:
            self.talk.words(text)
        self.talk.speech_ended()

    def of(self, kind):
        return [message for message in self.told if message.t == kind]

    @property
    def kinds(self):
        return [message.t for message in self.told]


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
