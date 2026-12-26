"""The club over real web sockets: who is told what, when, and after what."""

import asyncio
import json
import re
import time
from pathlib import Path

import pytest

from server.app import STORE
from server.live import Times
from tests.made_night import FIRST, LAST
from tests.server_web import CALM, PATIENCE, QUICK, StandInCalls, running


@pytest.mark.parametrize(("book", "starts_again_at"), [("one_night", FIRST), ("made_night", 14)])  # with Night Two here it is that one now
async def test_two_guests_walk_from_the_door_to_the_last_line_and_start_again(tmp_path, request, book, starts_again_at):
    async with running(tmp_path, request.getfixturevalue(book)) as server:
        one, two = await server.guest("en", name="Asha"), await server.guest("kn", name="Ravi")
        assert (await one.press("start"))["t"] == "ok"
        assert one.state["count"]["by"] == one.id and 0 < one.state["count"]["left_ms"] <= 150
        assert (await two.until(lambda state: state["count"]))["count"]["by"] == one.id
        await one.until_place("reading")
        await two.until_place("reading")
        await server.called("send", one.id)
        await server.called("send", two.id)
        await one.send(t="at", line=8)
        state = await two.until(lambda state: state["people"][0]["line"] == 8)
        assert state["people"][0]["name"] == "Asha" and state["you"]["line"] == FIRST
        await one.send(t="at", line=LAST)
        await one.press("ended")
        assert (one.state["you"]["place"], one.state["you"]["line"]) == ("ended", LAST)
        await server.called("close", one.id)
        assert (await one.press("pass", room="club"))["t"] == (await one.press("pass", room="own"))["t"] == "sorry"
        await one.press("come_in")
        assert (one.state["you"]["place"], one.state["you"]["line"]) == ("room", starts_again_at)
        await one.press("start")
        await one.until_place("reading")
        assert one.state["you"]["line"] == starts_again_at
        assert two.state["you"]["place"] == "reading"


async def test_the_state_comes_before_the_ok(tmp_path, made_night):
    async with running(tmp_path, made_night) as server:
        one = await server.guest()
        for t in ("start", "wait", "leave"):
            told = len(one.told)
            await one.press(t)
            assert [message["t"] for message in one.told[told:]] == ["state", "ok"]


async def test_nobody_hears_of_a_change_that_could_not_be_written(tmp_path, made_night):
    async with running(tmp_path, made_night) as server:
        one, two = await server.guest(name="Asha"), await server.guest(name="Ravi")
        await one.until(lambda state: len(state["people"]) == 1)
        told_one, told_two = len(one.told), len(two.told)
        server.app[STORE].db.execute("PRAGMA query_only = ON")
        for t in ("start", "leave"):
            assert (await one.press(t))["t"] == "sorry"
        assert (await (await server.browser()).hello())["t"] == "ok"  # a stranger's hello writes nothing
        assert [message["t"] for message in one.told[told_one:]] == ["sorry", "sorry"]
        assert await two.heard_since(told_two) == []
        assert server.calls.done == []
        server.app[STORE].db.execute("PRAGMA query_only = OFF")
        assert (await one.press("leave"))["t"] == "ok"


async def test_the_end_of_a_count_that_cannot_be_written_comes_later(tmp_path, made_night):
    async with running(tmp_path, made_night) as server:
        one = await server.guest()
        await one.press("start")
        server.app[STORE].db.execute("PRAGMA query_only = ON")
        await asyncio.sleep(0.25)
        assert (await one.press("pass", room="club"))["t"] == "pass"
        assert one.state["you"]["place"] == "room"
        server.app[STORE].db.execute("PRAGMA query_only = OFF")
        await one.until_place("reading")


async def test_wait_stops_the_count_for_everybody(tmp_path, made_night):
    async with running(tmp_path, made_night) as server:
        one, two = await server.guest(), await server.guest()
        await one.press("start")
        await two.press("wait")
        await one.until(lambda state: state["count"] is None)
        await asyncio.sleep(0.25)
        assert await one.heard_since(len(one.told)) == []
        assert one.state["you"]["place"] == two.state["you"]["place"] == "room"


async def test_a_page_without_connection_leaves_the_room_after_a_while(tmp_path, made_night):
    async with running(tmp_path, made_night, times=QUICK) as server:
        one, two = await server.guest(), await server.guest()
        await one.until(lambda state: len(state["people"]) == 1)
        await two.socket.close()
        await one.until(lambda state: state["people"] == [])
        assert server.stored("SELECT place FROM people WHERE id = ?", two.id) == [("door",)]


async def test_a_page_that_is_soon_back_never_left(tmp_path, made_night):
    async with running(tmp_path, made_night, times=QUICK) as server:
        one, two = await server.guest(), await server.guest()
        await one.until(lambda state: len(state["people"]) == 1)
        told = len(one.told)
        await two.socket.close()
        back = await server.browser(like=two, word=two.word)
        assert (await back.hello(fresh=False))["t"] == "ok"
        await asyncio.sleep(0.3)
        assert await one.heard_since(told) == []
        assert back.state["you"]["place"] == "room"


async def test_a_reader_without_a_page_keeps_the_place_and_is_shown_to_nobody(tmp_path, made_night):
    async with running(tmp_path, made_night, times=QUICK) as server:
        one, two = await server.guest(), await server.guest()
        await one.press("start")
        await two.until_place("reading")
        await two.send(t="at", line=7)
        await one.until(lambda state: state["people"] and state["people"][0]["line"] == 7)
        await two.socket.close()
        await one.until(lambda state: state["people"] == [])
        assert server.stored("SELECT place, line FROM people WHERE id = ?", two.id) == [("reading", 7)]
        back = await server.browser(like=two, word=two.word)
        await back.hello(fresh=False)
        assert (back.state["you"]["place"], back.state["you"]["line"]) == ("reading", 7)
        await one.until(lambda state: len(state["people"]) == 1)


async def test_the_newer_page_is_theirs_and_the_older_never_comes_back_by_itself(tmp_path, made_night):
    async with running(tmp_path, made_night) as server:
        older = await server.guest(name="Asha")
        await older.press("start")
        await older.until_place("reading")
        newer = await server.browser(like=older)
        assert (await newer.hello())["t"] == "ok"
        assert newer.state["you"]["place"] == "paused"
        assert (await older.next())["t"] == "replaced"
        assert (await older.press("go_on"))["t"] == "sorry"
        for page in (older, await server.browser(like=older, word=older.word)):
            assert (await page.hello(fresh=False))["t"] == "sorry"
            assert page.told[-2]["t"] == "replaced"
        assert await newer.heard_since(len(newer.told)) == []
        pressed = await server.browser(like=older, word=older.word)
        assert (await pressed.hello(fresh=True))["t"] == "ok"
        assert (await newer.next())["t"] == "replaced"


@pytest.mark.parametrize(
    "nonsense",
    [
        "{", "", "[]", "5", "null", '"at"', "[" * 4000, '{"t": "at"}', '{"t": ["at"]}', '{"t": "dance", "n": 900}',
        '{"t": "leave"}', '{"t": "leave", "n": true}', '{"t": "leave", "n": "7"}', '{"t": "leave", "n": 1e999}',
        '{"t": "pause", "n": -1}', '{"t": "at", "line": true}', '{"t": "at", "line": 1e999}', '{"t": "at", "line": NaN}',
        '{"t": "at", "line": -5}', '{"t": "at", "line": "8"}', '{"t": "at", "line": 8.5}', '{"t": "at", "line": 3}',
        '{"t": "at", "line": {"line": 8}}', '{"t": "at", "line": ' + "9" * 400 + "}",
        '{"t": "at", "line": ' + "9" * 4000 + "}", '{"n": 5}',
    ],
    ids=lambda text: text[:24] or "empty",
)
async def test_nonsense_changes_nothing_and_closes_nothing(tmp_path, made_night, nonsense):
    async with running(tmp_path, made_night) as server:
        one = await server.guest()
        await one.press("start")
        await one.until_place("reading")
        before = server.stored("SELECT * FROM people")
        told = len(one.told)
        await one.socket.send_str(nonsense)
        assert await one.heard_since(told) == []
        assert server.stored("SELECT * FROM people") == before
        assert (await one.press("pause"))["t"] == "ok"


@pytest.mark.parametrize("line", [True, "8", 8.5, -5, 3, {"line": 8}, None, float("nan"), float("inf"), int("9" * 400)])
async def test_a_pause_with_a_senseless_line_is_a_pause(tmp_path, made_night, line):
    async with running(tmp_path, made_night) as server:
        one = await server.guest()
        await one.press("start")
        await one.until_place("reading")
        assert (await one.press("pause", line=line))["t"] == "ok"
        assert (one.state["you"]["place"], one.state["you"]["line"]) == ("paused", FIRST)


async def test_a_message_that_is_too_long_ends_only_its_own_connection(tmp_path, made_night):
    async with running(tmp_path, made_night) as server:
        one, two = await server.guest(), await server.guest()
        await one.socket.send_str(json.dumps({"t": "come_in", "n": 90, "name": "a" * 5000}))
        async with asyncio.timeout(PATIENCE):
            while not one.socket.closed:
                await one.socket.receive()
        assert one.socket.close_code == 1009
        assert (await two.press("leave"))["t"] == "ok"


@pytest.mark.parametrize("what", [{"link": 5}, {"link": None}, {"page": ""}, {"page": ["a"]}, {"link": "ಕ"}, {"page": "\ud83d"}])
async def test_a_hello_that_makes_no_sense_is_refused(tmp_path, made_night, what):
    async with running(tmp_path, made_night) as server:
        one = await server.browser()
        about = {"link": server.link, "page": "a-page", "fresh": True, **what}
        assert (await one.press("hello", **about))["t"] == "sorry"
        assert (await one.hello(secret="\ud83d", inviter={"a": 1}))["t"] == "ok"
        assert one.state["you"] is None


async def test_no_club_has_this_link(tmp_path, made_night):
    async with running(tmp_path, made_night) as server:
        one = await server.browser()
        one.link = "nothing"
        assert (await one.hello())["t"] == "sorry"
        assert [message["t"] for message in one.told] == ["no_club", "sorry"]


async def test_a_livekit_that_never_answers_holds_nobody_up(tmp_path, made_night):
    class Silent(StandInCalls):
        async def send_worker(self, link, person):
            await asyncio.Event().wait()

        async def close_own_room(self, link, person):
            raise OSError("nobody there: " + link)

    async with running(tmp_path, made_night, calls=Silent()) as server:
        one = await server.guest()
        await one.press("start")
        await one.until_place("reading")
        for t in ("ask", "go_on", "pause", "leave", "come_in"):
            assert (await one.press(t))["t"] == "ok"


async def test_a_press_before_any_hello_is_refused(tmp_path, made_night):
    async with running(tmp_path, made_night, times=CALM) as server:
        one = await server.browser()
        assert (await one.press("start"))["t"] == "sorry"
        assert (await one.press("language", code="en"))["t"] == "sorry"
        assert (await one.press("pass", room="club"))["t"] == "sorry"


async def test_the_server_says_something_when_nothing_else_is_said(tmp_path, made_night):
    async with running(tmp_path, made_night, times=Times(leaves_room=60, heartbeat=0.1)) as server:
        one = await server.guest()
        began = time.monotonic()
        assert [(await one.next())["t"] for _ in range(3)] == ["here"] * 3
        assert 0.25 < time.monotonic() - began < 1


@pytest.mark.parametrize("known", [True, False])
async def test_a_page_may_always_ask_whether_the_line_is_alive(tmp_path, made_night, known):
    async with running(tmp_path, made_night) as server:
        one = await (server.guest() if known else server.browser())
        told = len(one.told)
        assert (await one.press("here"))["t"] == "ok"
        assert len(one.told) == told + 1


def test_a_page_notices_a_dead_line_before_its_person_is_taken_to_the_door():
    """The server lets a line go half a heartbeat after a ping that is not answered."""
    page = (Path(__file__).parent.parent / "page" / "js" / "socket.js").read_text(encoding="utf-8")
    silence = int(re.search(r"const SILENCE = (\d+);", page)[1]) / 1000
    assert silence > 2 * Times().heartbeat, "one word that is late is no dead line"
    assert Times().heartbeat / 2 + Times().leaves_room >= silence + 10


@pytest.mark.parametrize("way", ["leave", "start", "line lost"])
async def test_whoever_leaves_the_room_is_put_out_of_its_call(tmp_path, made_night, way):
    async with running(tmp_path, made_night, times=QUICK if way == "line lost" else CALM) as server:
        one, two = await server.guest(), await server.guest()
        if way == "line lost":
            await one.socket.close()
        else:
            await one.press(way)
        await server.called("put out", one.id)
        await asyncio.sleep(0.05)
        assert (("put out", two.id) in server.calls.done) == (way == "start")


async def test_nobody_is_put_out_who_was_not_in_the_room(tmp_path, made_night):
    async with running(tmp_path, made_night) as server:
        one = await server.guest()
        await one.press("wait")
        await one.press("start")
        await one.until_place("reading")
        await server.called("put out", one.id)
        server.calls.done.clear()
        for t in ("pause", "ask", "go_on", "leave"):
            await one.press(t)
        await server.called("close", one.id)
        assert ("put out", one.id) not in server.calls.done


async def test_the_thirteenth_is_told_that_the_club_is_full(tmp_path, made_night):
    async with running(tmp_path, made_night) as server:
        await server.inviter()
        guests = [await server.guest() for _ in range(11)]
        late = await server.browser()
        assert (await late.hello())["t"] == "ok"
        assert (await late.press("language", code="en"))["t"] == "sorry"
        assert late.told[-2] == {"t": "full"} and late.secret is None
        await guests[0].press("leave")
        assert (await guests[0].press("come_in"))["t"] == "ok"
        assert "full" not in [message["t"] for message in guests[0].told]
