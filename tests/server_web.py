"""The whole server on a free port, with stand-ins for LiveKit, for the answers in writing and for the browser."""

import asyncio
import json
import sqlite3
from contextlib import asynccontextmanager

from aiohttp import ClientSession, web

from server.app import create_app
from server.limits import Limits
from server.live import Times
from server.store import Store
from tests.made_written import MadeWritten
from tests.server_club import CLUB, INVITER

QUICK = Times(count=0.15, leaves_room=0.15, left_out=0.3)
CALM = Times(count=0.15, leaves_room=60, left_out=60)
PATIENCE = 3.0  # seconds before a test gives up; nothing should come near it
INDEX = "<!doctype html><title>a page</title>"  # of a club
ALONE = "<!doctype html><title>the page for one</title>"
NO_CLUB_YET = "<!doctype html><title>the page of the open evening</title>"


class StandInCalls:
    """Writes down what it is asked for. No LiveKit."""

    url = "wss://calls.test"

    def __init__(self):
        self.done = []

    def make_pass(self, link, person, own):
        room = "own" if own else "club"
        return f"room-{room}", f"pass-{person}-{room}"

    async def send_worker(self, link, person):
        self.done.append(("send", person))

    async def send_to_discussion(self, link, number):
        self.done.append(("send to", number))

    async def close_own_room(self, link, person):
        self.done.append(("close", person))

    async def close_club_room(self, link):
        self.done.append(("close club",))

    async def crowd(self, rooms):
        return {}

    async def put_out(self, link, person):
        self.done.append(("put out", person))

    async def is_used(self, link, person):
        return False

    async def close(self):
        self.done.append(("closed",))


class Browser:
    """One page: it keeps its secret, counts its presses, and remembers everything it was told."""

    def __init__(self, socket, link, word):
        self.socket, self.link, self.word = socket, link, word
        self.secret, self.state, self.n, self.told = None, None, 0, []
        self.made = None  # the word of the page's files, which every line is told first

    async def next(self):
        message = json.loads(await asyncio.wait_for(self.socket.receive_str(), PATIENCE))
        if message["t"] == "made":  # of the line itself: it is no answer and nothing that a screen shows
            self.made = message["word"]
            return await self.next()
        self.told.append(message)
        if message["t"] == "state":
            self.state = message
        if message["t"] == "who":
            self.secret = message["secret"]
        return message

    async def send(self, **message):
        await self.socket.send_str(json.dumps(message))

    async def press(self, t, **what):
        """Sends it and reads on until its answer. Gives the answer. A press on a card says on which day it was shown, as the page does."""
        self.n += 1
        if t in ("remembered", "forgot", "not_today"):
            what = {"day": self.day_of_the_cards} | what
        await self.send(t=t, n=self.n, **what)
        while (message := await self.next()).get("n") != self.n:
            pass
        return message

    @property
    def day_of_the_cards(self):
        """The day that the last cards named which this page was told."""
        return next((message["day"] for message in reversed(self.told) if message["t"] == "cards"), None)

    async def hello(self, fresh=True, **what):
        if self.secret:
            what.setdefault("secret", self.secret)
        return await self.press("hello", link=self.link, page=self.word, fresh=fresh, **what)

    async def come(self, language="en", **what):
        """The whole way in, from the first message to the room."""
        await self.hello()
        await self.press("language", code=language)
        assert (await self.press("come_in", **what))["t"] == "ok"
        return self

    async def until(self, right):
        while self.state is None or not right(self.state):
            await self.next()
        return self.state

    async def until_place(self, place):
        return await self.until(lambda state: state["you"]["place"] == place)

    async def told_until(self, t):
        """Reads on until this has been told, if it was not before."""
        while t not in [message["t"] for message in self.told]:
            await self.next()

    async def heard_since(self, count):
        """Everything told after the first `count` messages, up to the answer of a press that changes nothing."""
        await self.press("pass", room="nowhere")
        return self.told[count:-1]

    @property
    def id(self):
        return self.state["you"]["id"]


class Alone(Browser):
    """One page of somebody who reads alone. `state` is the `reader` it was told last."""

    async def next(self):
        message = await super().next()
        if message["t"] == "reader":
            self.state = message
        return message

    async def hello(self, fresh=True, **what):
        if self.secret:
            what.setdefault("secret", self.secret)
        return await self.press("hello", alone=True, page=self.word, fresh=fresh, **what)

    async def view(self, first, last):
        await self.send(t="view", first=first, last=last)

    async def ask_in_writing(self, q, text="Who hid it?"):
        """Its `written`."""
        assert (await self.press("typed", q=q, text=text))["t"] == "ok"
        return await self.told_of("written")

    async def told_of(self, t):
        while (message := await self.next())["t"] != t:
            pass
        return message

    async def heard_since(self, count):
        """Everything told after the first `count` messages, up to the answer of a press that changes nothing."""
        await self.press("here")
        return self.told[count:-1]

    @property
    def you(self):
        return self.state["you"]

    @property
    def numbers(self):
        return self.you["line"], self.you["furthest"]


class Running:
    """A server that runs, and the browsers that a test opens on it."""

    def __init__(self, address, link, key, calls, db_path, written=None):
        self.address, self.link, self.key, self.calls, self.db_path = address, link, key, calls, db_path
        self.written = written
        self.http = ClientSession()
        self.app = None
        self.pages = 0

    async def browser(self, like=None, word=None):
        """A new page; `like` another one: the same browser, with its secret."""
        self.pages += 1
        socket = await self.http.ws_connect(f"{self.address}/ws")
        browser = Browser(socket, self.link, word or f"page-{self.pages}")
        browser.secret = like.secret if like else None
        return browser

    async def alone(self, like=None, word=None, headers=None):
        """A new page at `/`."""
        self.pages += 1
        socket = await self.http.ws_connect(f"{self.address}/ws", headers=headers)
        page = Alone(socket, None, word or f"page-{self.pages}")
        page.secret = like.secret if like else None
        return page

    async def reader(self, way="ear", language="en", **where):
        """Somebody who has begun to read alone."""
        page = await self.alone(**where)
        await page.hello()
        assert (await page.press("begin", code=language, way=way))["t"] == "ok"
        page.number = self.stored("SELECT max(id) FROM people")[0][0]
        return page

    async def guest(self, language="en", **what):
        return await (await self.browser()).come(language, **what)

    async def inviter(self, language="en"):
        browser = await self.browser()
        await browser.hello(inviter=self.key)
        await browser.press("language", code=language)
        await browser.press("come_in")
        return browser

    def stored(self, sql, *values):
        """What stands in the file, read by somebody else than the server."""
        with sqlite3.connect(self.db_path) as db:
            return db.execute(sql, values).fetchall()

    async def called(self, *what):
        """Waits until LiveKit was asked for this."""
        async with asyncio.timeout(PATIENCE):
            while what not in self.calls.done:
                await asyncio.sleep(0.005)


@asynccontextmanager
async def running(tmp_path, night, times=CALM, calls=None, club=None, hour=None, written=None, **limits):
    """A server on `tmp_path`'s file. `club`: (link, key) of a club that is there already. `limits`: see `Limits`; and what else
    `create_app` takes."""
    path = tmp_path / "club.db"
    if club is None:
        store = Store(path)
        club = store.make_club(INVITER, CLUB, hour, night.first, 0.0)
        store.close()
    page = tmp_path / "page"
    page.mkdir(exist_ok=True)
    (page / "together.html").write_text(INDEX, encoding="utf-8")
    (page / "alone.html").write_text(ALONE, encoding="utf-8")
    (page / "club.html").write_text(NO_CLUB_YET, encoding="utf-8")
    (page / "app.js").write_text("let a", encoding="utf-8")
    calls, written = calls or StandInCalls(), written or MadeWritten()
    about = {name: limits.pop(name) for name in ("clock", "behind_a_proxy", "keeper", "help_site") if name in limits}
    limits = Limits(**limits)
    app = create_app(night=night, db_path=path, calls=calls, written=written, times=times, page=page, limits=limits, **about)
    runner = web.AppRunner(app, access_log=None, shutdown_timeout=0.2)
    await runner.setup()
    site = web.TCPSite(runner, "127.0.0.1", 0)
    await site.start()
    port = site._server.sockets[0].getsockname()[1]
    server = Running(f"http://127.0.0.1:{port}", *club, calls, path, written)
    server.app = app
    try:
        yield server
    finally:
        await server.http.close()
        await runner.cleanup()
