"""The whole app on this machine for a walk with real browsers: the real server, the real page and the real Svaram, with
a made-up LiveKit between them and a made-up Sarvam behind Svaram. Nothing is paid, nothing leaves the machine.
"""

import asyncio
import json
import threading
import time
from contextlib import contextmanager
from pathlib import Path

from aiohttp import web

from server.app import create_app
from server.db import open_db
from server.limits import Limits
from server.live import Times
from server.settings import club_room, identity, own_room
from tests.made_written import MadeWritten
from tests.worker_stand_ins import Loudspeaker, Synthesis, purse_in
from worker.desk import Desk
from worker.judge import Judge
from worker.notebook import Notebook
from worker.talk import Talk
from worker.talk_in_writing import TalkInWriting
from worker.voice import Voice

LIBRARY = Path(__file__).with_name("made_call.js")
SVARAM = "agent-svaram"


class MadeCall:
    """Rooms with people in them. It also stands in for `server.calls.Calls`."""

    url = "ws://made-up"

    def __init__(self, folder, night, sarvam_for):
        self.folder, self.night, self.sarvam_for = folder, night, sarvam_for
        self.rooms = {}  # name: {identity: its socket, or None for Svaram}
        self.tracks = {}  # (room, sid): (identity, name)
        self.svarams = {}  # room: Svaram in it
        self.sent = []  # (room, identity, text) of everything that was handed to a page
        self.put_out_of_the_call = []
        self.worker_is_away = False

    # What the server asks for

    def make_pass(self, link, person, own):
        room = own_room(link, person) if own else club_room(link)
        return room, json.dumps({"room": room, "identity": identity(person)})

    async def send_worker(self, link, person):
        room = own_room(link, person)
        if not self.worker_is_away and room not in self.svarams:
            self.svarams[room] = Svaram(self, room, person)
            self.rooms.setdefault(room, {})[SVARAM] = None
            await self._tell_who_is_there(room)

    async def is_used(self, link, person=None):
        room = own_room(link, person) if person else club_room(link)
        speak = [who for (at, _), (who, _) in self.tracks.items() if at == room]
        return len(self.rooms.get(room, {})) > 1 and bool(speak)

    async def crowd(self, rooms):
        return {room: list(self.rooms[room]) for room in rooms if self.rooms.get(room)}

    async def put_out(self, link, person):
        self.put_out_of_the_call.append(person)
        socket = self.rooms.get(club_room(link), {}).get(identity(person))
        if socket is not None:
            await socket.close()

    async def close_club_room(self, link):
        await self._close_room(club_room(link))

    async def close_own_room(self, link, person):
        await self._close_room(own_room(link, person))

    async def _close_room(self, room):
        if room in self.svarams:
            await self.svarams.pop(room).close()
        for socket in list(self.rooms.pop(room, {}).values()):
            if socket is not None:
                await socket.close()

    async def close(self):
        for svaram in self.svarams.values():
            await svaram.close()

    def people_in(self, room):
        return sorted(self.rooms.get(room, {}))

    # What a page does

    async def socket(self, request):
        socket = web.WebSocketResponse()
        await socket.prepare(request)
        room = who = None
        async for message in socket:
            message = json.loads(message.data)
            if "in" in message:
                room, who = (json.loads(message["in"])[key] for key in ("room", "identity"))
                self.rooms.setdefault(room, {})[who] = socket
                await self._tell_who_is_there(room)
                await socket.send_json({"welcome": True})
            else:
                await self._take(room, who, message)
        for key in [key for key, (owner, _) in self.tracks.items() if key[0] == room and owner == who]:
            self._track_went(key)
        if self.rooms.get(room, {}).get(who) is socket:
            del self.rooms[room][who]
            await self._tell_who_is_there(room)
        return socket

    async def _take(self, room, who, message):
        svaram, key = self.svarams.get(room), (room, message.get("sid"))
        if "publish" in message:
            self.tracks[key] = who, message["publish"]
            if svaram:
                svaram.track_came(key, message["publish"])
            await self._tell_who_is_there(room)
        elif "unpublish" in message:
            self._track_went(key)
            await self._tell_who_is_there(room)
        elif "said" in message and svaram:
            asyncio.create_task(svaram.hears(key, message["said"]))
        elif "said" in message:
            await self._hand_out(room, {"heard": message["said"], "from": who}, but=who)
        elif "data" in message and svaram:
            svaram.desk.page_says(message["data"].encode())

    def _track_went(self, key):
        if self.tracks.pop(key, None) and key[0] in self.svarams:
            self.svarams[key[0]].track_went(key)

    async def _tell_who_is_there(self, room):
        there = list(self.rooms.get(room, {}))
        for who in there:
            people = [
                {"identity": other, "tracks": [sid for (at, sid), (owner, _) in self.tracks.items() if at == room and owner == other]}
                for other in there
                if other != who
            ]
            await self._send(room, who, {"people": people})

    async def _hand_out(self, room, message, but=None):
        for who in list(self.rooms.get(room, {})):
            if who != but:
                await self._send(room, who, message)

    async def _send(self, room, who, message):
        socket = self.rooms.get(room, {}).get(who)
        if socket is not None and not socket.closed:
            text = json.dumps(message, ensure_ascii=False)
            self.sent.append((room, who, text))
            await socket.send_str(text)


class EarOf:
    """The made-up ear: words come to it as text (`Svaram.hears`)."""

    def push(self, frame):
        pass

    def flush(self):
        pass

    async def close(self):
        pass


class Svaram:
    """The worker's own parts for one person's room."""

    def __init__(self, call, room, person):
        self.call, self.room, self.person, self.talks = call, room, person, {}
        self.db = open_db(call.folder / "club.db")
        self.notebook, purse = Notebook(self.db, person), purse_in(call.folder)
        self.voice = Voice(purse, Synthesis(), Loudspeaker())
        self.judge = Judge(call.sarvam_for(person), purse, call.night, self.notebook)
        self.desk = Desk(person, self.notebook, self._open_talk, lambda: None)
        self.desk.she_came()

    def _open_talk(self, ask):
        if ask.in_writing:
            talk = TalkInWriting(ask, lambda hearer: EarOf(), self.judge, self.call.night, self.notebook, self._tell)
        else:
            talk = Talk(ask, lambda hearer: EarOf(), self.judge, self.voice, self.notebook, self._tell)
        asyncio.get_running_loop().call_soon(talk.ear_open)
        return talk

    def _tell(self, message):
        data = {"data": json.dumps(message, ensure_ascii=False)}
        asyncio.create_task(self.call._send(self.room, identity(self.person), data))

    def track_came(self, key, name):
        self.talks[key] = self.desk.microphone_came(name)

    def track_went(self, key):
        self.desk.microphone_went(self.talks.pop(key, None))

    async def hears(self, key, text):
        talk = self.talks.get(key)
        if talk:
            talk.speech_began()
            await asyncio.sleep(0.3)
            talk.words(text)
            talk.speech_ended()

    async def close(self):
        await self.desk.close()
        await self.judge.close()
        await self.voice.close()
        self.db.close()


class Running:
    """The app in a thread of its own; `stop` and `start` are a server that is stopped and started again. `make_written(app)` gives
    what answers in writing; it is called inside the app's loop, at each start."""

    def __init__(
        self, folder, night, sarvam_for, times=Times(count=2.0), limits=Limits(), make_written=lambda app: MadeWritten(), clock=time.time
    ):
        self.folder, self.night, self.sarvam_for, self.times, self.clock = folder, night, sarvam_for, times, clock
        self.limits, self.make_written = limits, make_written
        self.port = 0
        self.start()

    @property
    def address(self):
        return f"http://127.0.0.1:{self.port}"

    def start(self):
        up = threading.Event()
        self.thread = threading.Thread(target=lambda: asyncio.run(self._run(up)), daemon=True)
        self.thread.start()
        assert up.wait(10), "the app did not start"

    async def _run(self, up):
        self.loop, self.over = asyncio.get_running_loop(), asyncio.Event()
        self.call = MadeCall(self.folder, self.night, self.sarvam_for)
        self.written = self.make_written(self)
        app = create_app(
            night=self.night, db_path=self.folder / "club.db", calls=self.call, written=self.written, times=self.times, limits=self.limits,
            clock=self.clock,
        )  # fmt: skip
        app.router.add_get("/made-call", self.call.socket)
        runner = web.AppRunner(app, access_log=None, shutdown_timeout=0.2)
        await runner.setup()
        site = web.TCPSite(runner, "127.0.0.1", self.port)
        await site.start()
        self.port = site._server.sockets[0].getsockname()[1]
        up.set()
        await self.over.wait()
        await runner.cleanup()

    def stop(self):
        self.loop.call_soon_threadsafe(self.over.set)
        self.thread.join(10)


@contextmanager
def running(folder, night, sarvam_for, **more):
    app = Running(folder, night, sarvam_for, **more)
    try:
        yield app
    finally:
        app.stop()
