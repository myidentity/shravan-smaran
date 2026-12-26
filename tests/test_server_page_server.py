"""The stand-in for the server answers the presses of a discussion as the real one does, for the tests of the page alone."""

import asyncio
import json

import pytest
from aiohttp import ClientSession

from tests.page_server import FIRST, StandInServer, somebody
from tests.server_web import running


@pytest.fixture
async def page(tmp_path):
    server = StandInServer(tmp_path)
    async with ClientSession() as http, http.ws_connect(f"{server.address}/ws") as socket:
        yield Page(server, socket)
    await asyncio.to_thread(server.stop)


class Page:
    def __init__(self, server, socket):
        self.server, self.socket, self.n, self.state = server, socket, 0, None

    async def press(self, t, **what):
        self.n += 1
        await self.socket.send_str(json.dumps({"t": t, "n": self.n, **what}))
        async with asyncio.timeout(3):
            while (message := json.loads(await self.socket.receive_str())).get("n") != self.n:
                self.state = message if message["t"] == "state" else self.state
        return message["t"]


async def test_a_reader_opens_one_and_goes_back_to_the_book(page):
    page.server.be("en", "reading", line=FIRST + 5)
    assert await page.press("discuss") == "sorry"
    page.server.may_discuss = True
    assert await page.press("discuss", line=FIRST + 6) == "ok"
    assert page.state["you"]["place"] == "room" and page.state["may_discuss"] is True
    told = page.state["discussion"]
    assert (told["line"], told["by"], told["invited_ms"]) == (FIRST + 6, 2, 0) and told["number"]
    assert await page.press("start") == "sorry"
    assert await page.press("call_svaram") == "ok"
    assert await page.press("go_on") == "ok" and page.state["you"]["place"] == "reading"


async def test_an_invitation_is_put_away_or_followed(page):
    page.server.be("en", "reading")
    assert await page.press("call_svaram") == "sorry"
    page.server.discussion = {"number": 77, "line": FIRST + 3, "by": 1, "open_ms": 0, "invited_ms": 30000}
    assert await page.press("not_now") == "ok"
    assert page.state["discussion"]["invited_ms"] == 0 and page.state["you"]["place"] == "reading"
    assert await page.press("ask") == "ok" and page.state["discussion"] is None
    assert await page.press("join") == "sorry"
    assert await page.press("pause") == "ok" and page.state["discussion"]["number"] == 77
    assert await page.press("join") == "ok" and page.state["you"]["place"] == "room"
    page.server.discussion, page.server.over = None, "one_left"
    assert await page.press("wait") == "ok" and page.state["over"] == "one_left"
    assert await page.press("leave") == "ok" and page.state["over"] is None


async def test_it_says_what_the_real_one_says_and_no_more(page, tmp_path, made_night):
    async with running(tmp_path, made_night) as server:
        await server.inviter()
        guest = await server.guest(name="Asha")
        page.server.be("en", "room").people = [somebody(1, "Rajesh", 0)]
        assert await page.press("wait") == "ok"
        assert set(guest.state) == set(page.state) and set(guest.state["you"]) == set(page.state["you"])
        assert set(guest.state["people"][0]) == set(page.state["people"][0])
        assert guest.state["night"] == page.state["night"] == {"number": 1, "called": None, "waits": False}
