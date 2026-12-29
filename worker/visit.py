"""One job: Svaram comes to one person's private room, stays while she is there, and goes; or it is led to a discussion. Runs in
its own process."""

import asyncio
import json
import logging
import os
import time
from dataclasses import asdict

import aiohttp
from livekit.agents import AutoSubscribe
from livekit.agents.voice.agent_session import RecordingOptions
from sarvamai import AsyncSarvamAI

from book.ledger import LEDGER
from book.reading import Night
from book.sarvam import KEY_NAME
from server.db import open_db
from server.limits import Limits
from server.settings import own_room
from worker.asking import Purse
from worker.desk import Desk
from worker.discussion.visit import visit as join_discussion
from worker.ear import Ear, Listening
from worker.judge import Judge
from worker.notebook import Notebook
from worker.quiet_log import keep_words_out
from worker.room import Loudspeaker, PrivateRoom, SoundFromBefore, live_sound
from worker.spending import Spending
from worker.talk import Talk
from worker.talk_in_writing import TalkInWriting
from worker.voice import SarvamVoice, Voice

log = logging.getLogger(__name__)

LIMIT, LIMITS, DB_FILE = "WORKER_LIMIT", "WORKER_LIMITS", "WORKER_DB"  # how the worker hands these to a job


def hand_on(limit, limits, db_file):
    """For every job: the rupees of the whole ledger, the numbers of `server/limits.py`, and the store's file."""
    os.environ[LIMIT], os.environ[LIMITS], os.environ[DB_FILE] = str(limit), json.dumps(asdict(limits)), db_file


def limits():
    return Limits(**json.loads(os.environ[LIMITS]))


def _spending():
    return Spending(Purse(LEDGER, limit=float(os.environ[LIMIT])), limits(), time.time)


def prepare(process):
    """Runs once in each job's process, before anything is heard."""
    logging.getLogger("worker").setLevel(logging.INFO)
    keep_words_out()


def person_of(metadata):
    """The person a dispatch names, or None."""
    return _number_in(metadata, "person")


def discussion_of(metadata):
    """The number of the discussion a dispatch names, or None."""
    return _number_in(metadata, "discussion")


def _number_in(metadata, name):
    try:
        told = json.loads(metadata)
    except ValueError:
        return None
    number = told.get(name) if isinstance(told, dict) else None
    return number if type(number) is int else None


def no_recording(context):
    """LiveKit's kit sends a job's log to its cloud when the project has recording on. Here nothing is sent."""
    context.init_recording(RecordingOptions(audio=False, traces=False, logs=False, transcript=False))


async def visit(context):
    no_recording(context)
    discussion = discussion_of(context.job.metadata)
    if discussion is not None:
        await join_discussion(context, discussion, os.environ[DB_FILE], _spending(), limits().only_when_asked(), limits().directions(), limits().offered())
        return
    person = person_of(context.job.metadata)
    if person is None:
        log.warning("job %s names nobody and no discussion", context.job.id)
        context.shutdown("no person")
        return
    db = open_db(os.environ[DB_FILE])
    notebook = Notebook(db, person)
    link = notebook.link()
    if link is None or context.job.room.name != own_room(link, person):
        log.warning("job %s: the room is not the one of person %s", context.job.id, person)
        db.close()
        context.shutdown("not their room")
        return
    await _Visit(context, person, notebook, db).begin()


class _Visit:
    """What one job holds open, and how it is let go."""

    def __init__(self, context, person, notebook, db):
        self._context, self._person, self._notebook, self._db = context, person, notebook, db
        self._night = Night(offered=limits().offered())
        self._purse = _spending().purse(notebook.whose, typed=False, alone=notebook.reads_alone())
        self._http = aiohttp.ClientSession()
        self._synthesis = SarvamVoice(self._http)
        self._loudspeaker = Loudspeaker(context.room)
        self._voice = Voice(self._purse, self._synthesis, self._loudspeaker)
        client = AsyncSarvamAI(api_subscription_key=os.environ[KEY_NAME])
        self._judge = Judge(client, self._purse, self._night, notebook, limits().only_the_book())
        self._before = SoundFromBefore(context.room)
        self._desk = Desk(person, notebook, self._open_talk, lambda: context.shutdown("nobody is here"))
        self._room = PrivateRoom(context.room, self._desk, person, live_sound, self._before)

    async def begin(self):
        self._context.add_shutdown_callback(self._end)
        await self._context.connect(auto_subscribe=AutoSubscribe.SUBSCRIBE_NONE)
        if self._room.has_another_worker():
            log.info("person %s: another worker is there already", self._person)
            self._context.shutdown("another worker is there")
            return
        self._room.look_around()
        log.info("person %s: in the room", self._person)

    def _open_talk(self, ask):
        terms = self._night.key_terms(ask.language, ask.line)

        def open_ear(hearer):
            return Ear(lambda: Listening(ask.language, terms), self._purse, hearer, terms)

        if ask.in_writing:
            return TalkInWriting(ask, open_ear, self._judge, self._night, self._notebook, self._room.tell)
        self._loudspeaker.publish()
        return Talk(ask, open_ear, self._judge, self._voice, self._notebook, self._room.tell)

    async def _end(self):
        parts = (self._desk, self._room, self._judge, self._voice, self._synthesis, self._before, self._loudspeaker)
        for part in (*parts, self._http):
            try:
                await asyncio.wait_for(part.close(), 2)
            except Exception as problem:  # the others must be let go all the same
                log.warning("%s did not close: %s", type(part).__name__, type(problem).__name__)
        self._db.close()
        log.info("person %s: gone", self._person)
