"""A server that was stopped, and another one on the same file."""

import asyncio
import time

from server.app import LIVE
from server.live import Times
from server.store import Store
from tests.server_web import QUICK, running

LONG = Times(count=60)


async def back(server, browser, fresh=False):
    """The same page, connected to the server that runs now."""
    page = await server.browser(like=browser, word=browser.word)
    answer = await page.hello(fresh=fresh)
    return answer, page


async def stopped_in_a_count(tmp_path, night, ends):
    """A server that stopped while somebody's count ran; the count is to end at `ends`."""
    async with running(tmp_path, night, times=LONG) as server:
        one = await server.guest()
        await one.press("start")
    store = Store(server.db_path)
    assert store.club_of(server.link).count_by == one.id
    with store.change():
        store.set_count(1, one.id, ends)
    store.close()
    return (server.link, server.key), one


async def test_everybody_is_at_their_line(tmp_path, made_night):
    async with running(tmp_path, made_night) as server:
        one, two = await server.guest("en", name="Asha"), await server.guest("kn", name="Ravi")
        await one.press("start")
        await one.until_place("reading")
        await two.until_place("reading")
        await one.send(t="at", line=9)
        await one.press("pass", room="own")
        await two.press("pause", line=6)
    async with running(tmp_path, made_night, club=(server.link, server.key)) as again:
        _, one = await back(again, one)
        _, two = await back(again, two)
        assert (one.state["you"]["place"], one.state["you"]["line"]) == ("reading", 9)
        assert (two.state["you"]["place"], two.state["you"]["line"], two.state["you"]["language"]) == ("paused", 6, "kn")
        assert two.state["people"][0]["name"] == "Asha"


async def test_a_count_ends_when_it_would_have_ended(tmp_path, made_night):
    ends = time.time() + 0.4
    club, one = await stopped_in_a_count(tmp_path, made_night, ends)
    async with running(tmp_path, made_night, club=club) as again:
        _, one = await back(again, one)
        assert one.state["you"]["place"] == "room" and 0 < one.state["count"]["left_ms"] <= 400
        await one.until_place("reading")
        assert ends <= time.time() < ends + 0.3


async def test_a_count_whose_time_has_passed_ends_at_once(tmp_path, made_night):
    club, one = await stopped_in_a_count(tmp_path, made_night, ends=time.time() - 100)
    async with running(tmp_path, made_night, club=club) as again:
        await again.called("send", one.id)  # before anybody has connected
        _, one = await back(again, one)
        assert one.state["you"]["place"] == "reading"


async def test_a_page_that_was_replaced_is_refused_also_after_a_restart(tmp_path, made_night):
    async with running(tmp_path, made_night) as server:
        older = await server.guest()
        newer = await server.browser(like=older)
        await newer.hello()
    async with running(tmp_path, made_night, club=(server.link, server.key)) as again:
        answer, page = await back(again, older)
        assert answer["t"] == "sorry" and page.told[0]["t"] == "replaced"
        answer, page = await back(again, newer)
        assert answer["t"] == "ok" and page.state["you"]["place"] == "room"


async def test_whoever_does_not_come_back_leaves_the_room(tmp_path, made_night):
    async with running(tmp_path, made_night) as server:
        one, two = await server.guest(), await server.guest()
    assert server.stored("SELECT place FROM people WHERE place = 'room'") == [("room",), ("room",)]
    async with running(tmp_path, made_night, times=QUICK, club=(server.link, server.key)) as again:
        _, one = await back(again, one)
        await one.until(lambda state: state["people"] == [])
        assert again.stored("SELECT place FROM people WHERE id = ?", two.id) == [("door",)]
        assert one.state["you"]["place"] == "room"


async def test_a_server_that_stops_takes_nobody_out_of_the_room(tmp_path, made_night):
    async with running(tmp_path, made_night, times=QUICK) as server:
        one = await server.guest()
        await one.socket.close()
        await asyncio.sleep(0.05)
        server.app[LIVE].stop()
        await asyncio.sleep(0.3)
        assert server.stored("SELECT place FROM people WHERE id = ?", one.id) == [("room",)]
