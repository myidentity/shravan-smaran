"""A discussion over real web sockets: who is told of it, who never hears what, the timers, and Svaram who is sent for."""

import asyncio
import time

import pytest

from server.app import LIVE
from server.live import Times
from tests.made_night import FIRST
from tests.server_web import running

CALM = Times(count=0.05, leaves_room=60, left_out=60)
SOON = Times(count=0.05, leaves_room=0.3, left_out=0.6, nobody_came=0.4, says_why=0.4)


async def reader(server, line=None, **about):
    one = await server.guest(**about)
    await one.press("start")
    await one.until_place("reading")
    if line:
        await one.send(t="at", line=line)
        await one.until(lambda state: state["you"]["line"] == line)
    return one


async def settled(*pages):
    """How much each has been told, once all that was on its way has come."""
    for page in pages:
        await page.heard_since(0)
    return [len(page.told) for page in pages]


async def ok(page, t, **what):
    answer = await page.press(t, **what)
    assert answer["t"] == "ok", t
    return page.state


def open_now(server):
    return server.stored("SELECT number FROM discussions WHERE ended_at IS NULL")


async def test_each_is_told_of_it_as_it_concerns_them(tmp_path, made_night):
    async with running(tmp_path, made_night, times=CALM) as server:
        one, invited, asks = [await reader(server, line) for line in (9, 6, 7)]
        at_the_door = await server.guest()
        await ok(at_the_door, "leave")
        await ok(asks, "ask")
        state = await ok(one, "discuss")
        ((number,),) = open_now(server)
        assert state["you"]["place"] == "room"
        told = state["discussion"]
        assert (told["number"], told["line"], told["by"], told["invited_ms"]) == (number, 9, one.id, 0)
        assert set(told) == {"number", "line", "by", "open_ms", "invited_ms"} and 0 <= told["open_ms"] < 1000
        state = await invited.until(lambda state: state["discussion"])
        assert state["you"]["place"] == "reading", "the book plays on"
        assert 29000 < state["discussion"]["invited_ms"] <= 30000 and state["discussion"]["line"] == 9
        await settled(asks, at_the_door)
        assert asks.state["discussion"] is None and at_the_door.state["discussion"] is None
        assert not any(message.get("discussion") for message in at_the_door.told)
        state = await ok(asks, "pause")
        assert state["discussion"]["number"] == number and state["discussion"]["invited_ms"] == 0, "she finds the button"
        state = await ok(at_the_door, "come_in")
        assert state["discussion"]["number"] == number


async def test_what_somebody_does_about_an_invitation_is_told_to_nobody(tmp_path, made_night):
    async with running(tmp_path, made_night, times=CALM) as server:
        one, two, three = [await reader(server) for _ in range(3)]
        await ok(one, "discuss")
        await two.until(lambda state: state["discussion"])
        await three.until(lambda state: state["discussion"])
        before = await settled(one, two, three)
        assert (await ok(two, "not_now"))["discussion"]["invited_ms"] == 0
        await settled(one, two, three)
        assert len(one.told) == before[0] + 1 and len(three.told) == before[2] + 1, "only the answer to the press of the test itself"
        assert three.state["discussion"]["invited_ms"] > 0
        assert set(one.state["people"][0]) == {"id", "name", "language", "colour", "inviter", "place", "line"}


async def test_an_invitation_that_has_run_out_brings_no_word_of_its_own(tmp_path, made_night):
    """Else another's private press would show as a message that changes nothing."""
    async with running(tmp_path, made_night, times=Times(count=0.05, invitation=0.1)) as server:
        one, two, three = [await reader(server) for _ in range(3)]
        await ok(one, "discuss")
        await two.until(lambda state: state["discussion"])
        await ok(three, "ask")
        (told,) = await settled(two)
        await asyncio.sleep(0.15)
        await ok(three, "ask")
        assert await two.heard_since(told) == []
        assert (await ok(two, "pause"))["discussion"]["invited_ms"] == 0


async def test_joining_leaves_the_own_room_truly_and_svaram_is_sent_once(tmp_path, made_night):
    async with running(tmp_path, made_night, times=CALM) as server:
        one, two = await reader(server), await reader(server)
        assert await one.press("pass", room="own")
        await ok(one, "discuss")
        ((number,),) = open_now(server)
        await server.called("close", one.id)
        await server.called("send to", number)
        assert ("close", two.id) not in server.calls.done
        assert (await one.press("pass", room="own"))["t"] == "sorry"
        assert (await one.press("pass", room="club"))["t"] == "pass"
        await ok(two, "join")
        await server.called("close", two.id)
        assert (await two.press("pass", room="own"))["t"] == "sorry"
        await ok(two, "discuss")
        assert server.calls.done.count(("send to", number)) == 1
        await ok(two, "call_svaram")
        await asyncio.sleep(0.02)
        assert server.calls.done.count(("send to", number)) == 2, "LiveKit's part looks whether Svaram is missing"


async def test_a_new_microphone_word_reaches_the_room_when_a_discussion_opens(tmp_path, made_night):
    async with running(tmp_path, made_night, times=CALM) as server:
        one, two = await reader(server), await reader(server)
        await ok(one, "join")
        before = one.state["stirred"]
        await ok(two, "discuss")
        assert (await one.until(lambda state: state["discussion"]))["stirred"] != before


async def test_and_then_takes_only_the_one_who_presses(tmp_path, made_night):
    async with running(tmp_path, made_night, times=CALM) as server:
        one, two, three = [await reader(server, line) for line in (9, 6, 7)]
        await ok(one, "discuss")
        await ok(two, "join")
        await ok(three, "join")
        state = await ok(two, "go_on")
        assert (state["you"]["place"], state["you"]["line"], state["count"]) == ("reading", 6, None)
        await server.called("put out", two.id)
        await server.called("send", two.id)
        await settled(one, three)
        assert one.state["you"]["place"] == three.state["you"]["place"] == "room"
        assert one.state["discussion"] and one.state["over"] is None
        assert (await one.press("start"))["t"] == "sorry"


async def test_who_is_left_is_told_why_and_nobody_else_is(tmp_path, made_night):
    async with running(tmp_path, made_night, times=CALM) as server:
        one, two, reads = [await reader(server) for _ in range(3)]
        await ok(one, "discuss")
        await ok(two, "join")
        state = await ok(one, "leave")
        assert (state["over"], state["discussion"]) == (None, None)
        state = await two.until(lambda state: state["over"])
        assert (state["over"], state["discussion"], state["you"]["place"]) == ("one_left", None, "room")
        await reads.until(lambda state: state["discussion"] is None)
        assert (await ok(one, "come_in"))["over"] is None, "she has left the room since"
        assert reads.state["over"] is None
        await ok(two, "go_on")
        assert (await ok(two, "join"))["over"] is None


async def test_the_sentence_goes_after_a_while_and_when_a_new_one_opens(tmp_path, made_night):
    async with running(tmp_path, made_night, times=SOON) as server:
        one, two = await reader(server), await reader(server)
        await ok(one, "discuss")
        assert (await one.until(lambda state: state["over"]))["over"] == "nobody_came"
        await one.until(lambda state: state["over"] is None)
        await ok(one, "discuss")
        await one.until(lambda state: state["over"])
        state = await ok(two, "discuss")
        assert state["discussion"] and (await one.until(lambda state: state["discussion"]))["over"] is None


async def test_nobody_comes(tmp_path, made_night):
    async with running(tmp_path, made_night, times=SOON) as server:
        one, two = await reader(server), await reader(server)
        began = time.monotonic()
        await ok(one, "discuss")
        await one.until(lambda state: state["over"])
        assert 0.35 < time.monotonic() - began < 1
        assert server.stored("SELECT why FROM discussions") == [("nobody_came",)]
        await two.until(lambda state: state["discussion"] is None)
        assert one.state["you"]["place"] == "room"


async def test_the_button_is_there_only_with_somebody_to_talk_to_and_something_to_talk_about(tmp_path, made_night):
    async with running(tmp_path, made_night, times=SOON) as server:
        one = await reader(server)
        assert one.state["may_discuss"] is False and (await one.press("discuss"))["t"] == "sorry"
        two = await server.guest()
        await one.until(lambda state: state["may_discuss"])
        assert two.state["may_discuss"] is False, "nobody in the room has begun"
        await ok(one, "join")
        await two.until(lambda state: state["may_discuss"])
        await two.socket.close()
        await one.until(lambda state: not state["may_discuss"])
        assert (await one.press("discuss"))["t"] == "sorry" and open_now(server) == []


async def test_whoever_loses_the_line_for_long_is_in_it_no_more(tmp_path, made_night):
    async with running(tmp_path, made_night, times=SOON) as server:
        one, two = await reader(server), await reader(server)
        await ok(one, "discuss")
        await ok(two, "join")
        await two.socket.close()
        await asyncio.sleep(0.1)
        assert open_now(server)
        assert (await one.until(lambda state: state["over"]))["over"] == "one_left"
        await server.called("put out", two.id)


@pytest.mark.parametrize("t", ["discuss", "join", "not_now", "call_svaram"])
async def test_a_stranger_and_somebody_at_the_door_can_do_nothing_about_it(tmp_path, made_night, t):
    async with running(tmp_path, made_night, times=CALM) as server:
        one, _ = await reader(server), await reader(server)
        await ok(one, "discuss")
        stranger = await server.browser()
        assert (await stranger.press(t))["t"] == "sorry"
        await stranger.hello()
        assert (await stranger.press(t))["t"] == "sorry"
        await stranger.press("language", code="en")
        assert (await stranger.press(t))["t"] == "sorry" and stranger.state["you"]["place"] == "door"


async def test_nonsense_as_a_line_is_ignored(tmp_path, made_night):
    async with running(tmp_path, made_night, times=CALM) as server:
        one, two = await reader(server), await reader(server)
        assert (await ok(one, "discuss", line=[5], here=[1, 2], number=5))["discussion"]["line"] == FIRST
        assert (await ok(two, "join", line=10**400))["you"]["line"] == FIRST


async def stopped_in_a_discussion(tmp_path, night, people=2):
    async with running(tmp_path, night, times=CALM) as server:
        pages = [await reader(server) for _ in range(2)]
        await ok(pages[0], "discuss")
        if people == 2:
            await ok(pages[1], "join")
        ((number,),) = open_now(server)
    assert open_now(server) == [(number,)], "a stopped server is nobody's leaving"
    return server, number, pages


async def back(server, browser):
    page = await server.browser(like=browser, word=browser.word)
    await page.hello(fresh=False)
    return page


async def test_a_server_that_starts_again_goes_on_with_it(tmp_path, made_night):
    before, number, pages = await stopped_in_a_discussion(tmp_path, made_night)
    async with running(tmp_path, made_night, times=SOON, club=(before.link, before.key)) as server:
        one, two = [await back(server, page) for page in pages]
        await server.called("send to", number)
        await asyncio.sleep(0.6)
        assert await two.heard_since(len(two.told)) == []
        assert one.state["discussion"]["number"] == two.state["discussion"]["number"] == number
        await ok(one, "leave")
        assert (await two.until(lambda state: state["over"]))["over"] == "one_left"


async def test_a_server_that_starts_again_ends_it_when_only_one_comes_back(tmp_path, made_night):
    before, _, pages = await stopped_in_a_discussion(tmp_path, made_night)
    async with running(tmp_path, made_night, times=SOON, club=(before.link, before.key)) as server:
        one = await back(server, pages[0])
        assert (await one.until(lambda state: state["over"]))["over"] == "one_left"


async def test_a_server_that_starts_again_ends_it_when_nobody_comes_back(tmp_path, made_night):
    before, _, _ = await stopped_in_a_discussion(tmp_path, made_night)
    async with running(tmp_path, made_night, times=SOON, club=(before.link, before.key)) as server:
        places = lambda: server.stored("SELECT DISTINCT place FROM people WHERE inviter = 0")  # noqa: E731
        async with asyncio.timeout(3):
            while open_now(server) or places() != [("door",)]:  # with the first of them who is missed it is over, and the second is missed a moment later
                await asyncio.sleep(0.02)
        assert server.stored("SELECT why FROM discussions") == [("one_left",)]
        assert "send to" not in [what[0] for what in server.calls.done], "Svaram comes back when somebody does"


async def test_two_minutes_are_counted_from_the_ask_also_after_a_new_start(tmp_path, made_night):
    before, _, pages = await stopped_in_a_discussion(tmp_path, made_night, people=1)
    await asyncio.sleep(0.4)
    times = Times(count=0.05, leaves_room=60, left_out=60, nobody_came=0.3)
    async with running(tmp_path, made_night, times=times, club=(before.link, before.key)) as server:
        await asyncio.sleep(0.05)
        assert open_now(server) == []
        one = await back(server, pages[0])
        assert one.state["over"] == "nobody_came"


async def test_an_end_that_nobody_was_told_of_yet_does_not_hide_behind_the_next_one(tmp_path, made_night):
    """The store has moved on by two discussions since it was last looked at."""
    async with running(tmp_path, made_night, times=CALM) as server:
        one, two = await reader(server), await reader(server)
        await ok(one, "discuss")
        first = one.state["discussion"]["number"]
        moves = server.app[LIVE].moves
        moves.end_discussion(1, "quiet")
        moves.discuss(one.id, None, {one.id, two.id})
        state = await ok(one, "call_svaram")
        assert state["discussion"]["number"] != first and state["over"] is None


async def test_a_new_page_of_hers_finds_her_in_it_and_an_invitation_runs_on(tmp_path, made_night):
    async with running(tmp_path, made_night, times=CALM) as server:
        one, two, three = [await reader(server) for _ in range(3)]
        await ok(one, "discuss")
        await ok(two, "join")
        newer = await server.browser(like=two)
        await newer.hello()
        assert newer.state["you"]["place"] == "room" and newer.state["discussion"]["number"]
        assert server.stored("SELECT count(*) FROM attendances WHERE person = ?", two.id) == [(1,)]
        await asyncio.sleep(0.05)
        again = await server.browser(like=three, word=three.word)
        await again.hello(fresh=False)
        assert 0 < again.state["discussion"]["invited_ms"] <= 29950
