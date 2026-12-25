"""The made-up call of the walks: a Svaram that a test gives comes into the club's room for a discussion, hears each
microphone there by its name, and talks with the pages by messages; no page can speak in Svaram's name."""

import asyncio
import json

import pytest
from aiohttp import ClientSession

from server.live import Times
from tests.made_call import SVARAM, running
from tests.server_web import Browser

QUICK = Times(count=0.05, leaves_room=60, left_out=60)
PATIENCE = 3


class Listens:
    """A Svaram that writes down everything, and answers "ask"."""

    def __init__(self, room):
        self.room, self.noted, self.closed = room, [], False

    def came(self, person):
        self.noted.append(("came", person))

    def went(self, person):
        self.noted.append(("went", person))

    def track_came(self, key, person, name):
        self.noted.append(("track", person, name))

    def track_went(self, key):
        self.noted.append(("no track",))

    async def hears(self, key, text):
        self.noted.append(("hears", text))

    def page_says(self, person, data):
        self.noted.append(("says", person, json.loads(data)))
        self.room.tell({"t": "asked", "person": person})
        self.room.tell({"t": "nothing"}, to=person)

    async def close(self):
        self.closed = True


class InTheCall:
    """What the page's library does in a call."""

    def __init__(self, socket):
        self.socket, self.got = socket, []

    async def until(self, right):
        async with asyncio.timeout(PATIENCE):
            while not (self.got and right(self.got[-1])):
                self.got.append(json.loads(await self.socket.receive_str()))
        return self.got[-1]

    async def send(self, **message):
        await self.socket.send_str(json.dumps(message))


async def until(right):
    async with asyncio.timeout(PATIENCE):
        while not right():
            await asyncio.sleep(0.01)


@pytest.fixture
async def club(tmp_path, made_night):
    """Two who read, in a club whose discussions have the Svaram above; `club.svarams`: those who came."""
    from server.store import Store

    svarams = []

    def club_svaram(room):
        svarams.append(Listens(room))
        return svarams[-1]

    store = Store(tmp_path / "club.db")
    link, _ = store.make_club("A", "B", None, made_night.first, 0.0)
    store.close()
    with running(tmp_path, made_night, lambda person: None, times=QUICK, club_svaram=club_svaram) as app:
        async with ClientSession() as http:

            async def enters(browser):
                token = (await browser.press("pass", room="club"))["token"]
                call = InTheCall(await http.ws_connect(f"{app.address}/made-call"))
                await call.send(**{"in": token})
                await call.until(lambda message: "welcome" in message)
                return call

            pages = [await Browser(await http.ws_connect(f"{app.address}/ws"), link, f"page-{k}").come() for k in range(2)]
            await pages[0].press("start")
            for page in pages:
                await page.until_place("reading")
            app.enters, app.svarams, app.pages = enters, svarams, pages
            yield app


async def talking(club):
    one, two = club.pages
    assert (await one.press("discuss"))["t"] == "ok"
    assert (await two.press("join"))["t"] == "ok"
    await until(lambda: club.svarams)
    return await club.enters(one), await club.enters(two), club.svarams[0]


async def test_svaram_comes_for_the_discussion_and_hears_each_microphone_by_its_name(club):
    one, two = club.pages
    a, b, svaram = await talking(club)
    assert svaram.room.number == one.state["discussion"]["number"] and svaram.room.people() == [one.id, two.id]
    name = f"talk-{svaram.room.number}"
    await a.send(publish=name, sid="s1")
    await a.send(said="She knew it.", sid="s1")
    await b.until(lambda message: message.get("heard") == "She knew it.")
    await until(lambda: ("hears", "She knew it.") in svaram.noted)
    assert svaram.noted == [("came", one.id), ("came", two.id), ("track", one.id, name), ("hears", "She knew it.")]
    await a.send(unpublish=True, sid="s1")
    await until(lambda: svaram.noted[-1] == ("no track",))
    people = (await b.until(lambda message: "people" in message))["people"]
    assert {one["identity"]: one["agent"] for one in people} == {SVARAM: True, f"p-{one.id}": False}


async def test_messages_go_both_ways_and_say_whose_they_are(club):
    one, two = club.pages
    a, b, svaram = await talking(club)
    await a.send(data=json.dumps({"t": "ask"}))
    forged = await b.until(lambda message: "data" in message)
    assert forged["from"] == f"p-{one.id}", "at LiveKit a page's data reaches the other pages too"
    said = await b.until(lambda message: message.get("from") == SVARAM)
    assert json.loads(said["data"]) == {"t": "asked", "person": one.id}
    assert json.loads((await a.until(lambda message: "nothing" in message.get("data", "")))["data"]) == {"t": "nothing"}
    assert svaram.noted[-1] == ("says", one.id, {"t": "ask"})
    assert "nothing" not in str(b.got)


async def test_svaram_goes_with_the_room_or_by_itself_and_the_next_discussion_has_its_own(club):
    one, two = club.pages
    a, b, svaram = await talking(club)
    await two.press("leave")
    await until(lambda: ("went", two.id) in svaram.noted)
    await one.until(lambda state: state["over"] == "one_left")
    club.loop.call_soon_threadsafe(lambda: asyncio.ensure_future(svaram.room.leave()))
    await until(lambda: svaram.closed)
    await a.until(lambda message: "people" in message and message["people"] == [])
    await two.press("come_in")
    await two.press("discuss")
    await until(lambda: len(club.svarams) == 2)
    assert club.svarams[1].room.number == two.state["discussion"]["number"]
