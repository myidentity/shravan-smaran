"""A call that nobody uses is closed by the server's own clock, and entered again after a press."""

import asyncio
import sqlite3
import time
from dataclasses import replace

import pytest

from server.app import STORE
from server.live import Times
from tests.server_web import StandInCalls, running

SOON = Times(count=0.05, leaves_room=60, left_out=60, rest=0.2, look_again=0.1, longest_talk=0.6, longest_question=0.6)


class Used(StandInCalls):
    """Rooms in which a microphone is open."""

    def __init__(self, *used):
        super().__init__()
        self.used, self.looked = set(used), 0

    async def is_used(self, link, person):
        self.looked += 1
        return (person or "club") in self.used


async def quiet(server, seconds=0.35):
    """The calls that were closed until now."""
    await asyncio.sleep(seconds)
    return [what for what in server.calls.done if what[0] in ("close", "close club")]


async def own_quiet(server, seconds=0.35):
    return [what for what in await quiet(server, seconds) if what[0] == "close"]


async def may_enter(browser, room):
    return (await browser.press("pass", room=room))["t"] == "pass"


async def reader(server, **about):
    one = await server.guest(**about)
    await one.press("start")
    await one.until_place("reading")
    return one


async def test_a_paused_book_loses_its_call_and_a_question_enters_it_again(tmp_path, made_night):
    async with running(tmp_path, made_night, times=SOON) as server:
        one = await reader(server)
        await one.press("pause")
        assert await may_enter(one, "own")
        assert await own_quiet(server) == [("close", one.id)]
        assert not await may_enter(one, "own"), "an old page that wants to come back by itself"
        server.calls.done.clear()
        await one.press("ask")
        assert await may_enter(one, "own")
        await server.called("send", one.id)


async def test_the_book_that_goes_on_after_a_rest_has_svaram_with_it_again(tmp_path, made_night):
    async with running(tmp_path, made_night, times=SOON) as server:
        one = await reader(server)
        await one.press("pause")
        await quiet(server)
        server.calls.done.clear()
        await one.press("go_on")
        assert await may_enter(one, "own")
        await server.called("send", one.id)


async def test_lines_that_begin_hold_the_call_and_the_same_line_again_does_not(tmp_path, made_night):
    async with running(tmp_path, made_night, times=SOON) as server:
        one = await reader(server)
        for line in range(5, 9):
            await one.send(t="at", line=line)
            assert await own_quiet(server, 0.1) == []
        for _ in range(5):
            await one.send(t="at", line=8)
            await asyncio.sleep(0.07)
        assert ("close", one.id) in server.calls.done


async def test_the_clubs_room_rests_for_everybody_and_one_press_wakes_it_for_everybody(tmp_path, made_night):
    async with running(tmp_path, made_night, times=SOON) as server:
        one, two = await server.guest(), await server.guest()
        await one.until(lambda state: len(state["people"]) == 1)
        assert await quiet(server) == [("close club",)]
        assert not await may_enter(one, "club") and not await may_enter(two, "club")
        before = two.state["stirred"]
        await one.send(t="stir")
        state = await two.until(lambda state: state["stirred"] != before)
        assert state["stirred"] == one.state["stirred"] or await one.until(lambda state_: state_["stirred"] == state["stirred"])
        assert await may_enter(one, "club") and await may_enter(two, "club")
        assert await quiet(server) == [("close club",)] * 2


async def test_presses_hold_the_call(tmp_path, made_night):
    async with running(tmp_path, made_night, times=SOON) as server:
        one = await server.guest()
        for _ in range(5):
            await one.send(t="stir")
            assert await quiet(server, 0.1) == []


async def test_an_open_microphone_holds_the_call_but_not_for_ever(tmp_path, made_night):
    async with running(tmp_path, made_night, times=SOON, calls=Used("club")) as server:
        one = await server.guest()
        assert await quiet(server, 0.45) == []
        assert await may_enter(one, "club") and server.calls.looked > 1
        assert await quiet(server, 0.4) == [("close club",)]


async def test_a_microphone_that_has_closed_holds_nothing(tmp_path, made_night):
    async with running(tmp_path, made_night, times=SOON, calls=Used("club")) as server:
        await server.guest()
        assert await quiet(server, 0.3) == []
        server.calls.used.clear()
        assert await quiet(server, 0.2) == [("close club",)]


async def test_a_page_that_only_connects_again_and_asks_for_passes_holds_nothing(tmp_path, made_night):
    async with running(tmp_path, made_night, times=SOON) as server:
        one = await server.guest()
        for _ in range(4):
            one = await server.browser(like=one, word=one.word)
            await one.hello(fresh=False)
            await one.press("pass", room="club")
            await asyncio.sleep(0.08)
        assert ("close club",) in server.calls.done
        assert not await may_enter(one, "club")
        newer = await server.browser(like=one)
        await newer.hello()
        assert await may_enter(newer, "club"), "a page that she has just opened is a press of hers"


async def test_a_livekit_that_does_not_answer_is_asked_again(tmp_path, made_night):
    class Late(StandInCalls):
        failures = 2

        async def close_club_room(self, link):
            if self.failures:
                self.failures -= 1
                raise OSError("nobody there: " + link)
            await super().close_club_room(link)

    async with running(tmp_path, made_night, times=SOON, calls=Late()) as server:
        await server.guest()
        await server.called("close club")


async def test_a_server_that_has_just_started_counts_for_the_calls_it_finds(tmp_path, made_night):
    async with running(tmp_path, made_night) as server:
        one, two = await server.guest(), await server.guest()
        await one.press("start")
        await one.until_place("reading")
        await two.press("leave")
        await two.press("come_in")
    async with running(tmp_path, made_night, times=SOON, club=(server.link, server.key)) as again:
        assert sorted(await quiet(again), key=str) == [("close club",), ("close", one.id)]


async def test_nobody_outside_the_room_is_told_that_somebody_in_it_stirs(tmp_path, made_night):
    async with running(tmp_path, made_night) as server:
        reads = await reader(server)
        here, at_the_door = await server.guest(), await server.guest()
        await at_the_door.press("leave")
        told = len(reads.told), len(at_the_door.told)
        await reads.heard_since(0), await at_the_door.heard_since(0)
        told = len(reads.told), len(at_the_door.told)
        await here.send(t="stir")
        await here.until(lambda state: state["stirred"])
        assert await reads.heard_since(told[0]) == [] and await at_the_door.heard_since(told[1]) == []
        assert reads.state["stirred"] is None and at_the_door.state["stirred"] is None


@pytest.mark.parametrize("before_hello", [True, False])
async def test_a_stir_of_nobody_changes_nothing(tmp_path, made_night, before_hello):
    async with running(tmp_path, made_night) as server:
        one = await server.browser()
        if not before_hello:
            await one.hello()
        await one.send(t="stir")
        assert (await one.press("pass", room="club"))["t"] == "sorry"


async def talking(server):
    """Two in a discussion, both in the room."""
    one, two = await reader(server), await reader(server)
    assert (await one.press("discuss"))["t"] == "ok"
    assert (await two.press("join"))["t"] == "ok"
    return one, two


def heard(server):
    """An ear of Svaram's has heard words just now."""
    with sqlite3.connect(server.db_path) as db:
        db.execute("UPDATE discussions SET heard_at = ?", (time.time(),))


def why(server):
    return server.stored("SELECT why FROM discussions ORDER BY id DESC LIMIT 1")[0][0]


async def test_a_discussion_in_which_nobody_speaks_or_presses_ends_and_its_room_is_closed(tmp_path, made_night):
    async with running(tmp_path, made_night, times=SOON) as server:
        one, two = await talking(server)
        assert why(server) is None and one.state["discussion"]
        for page in (one, two):
            state = await page.until(lambda state: state["over"])
            assert (state["over"], state["discussion"], state["you"]["place"]) == ("quiet", None, "room")
        await server.called("close club")
        assert not await may_enter(one, "club")
        await one.send(t="stir")
        assert await may_enter(two, "club"), "one press, and they talk on without Svaram"


async def test_words_that_svaram_hears_hold_the_call_as_long_as_they_come(tmp_path, made_night):
    async with running(tmp_path, made_night, times=replace(SOON, longest_talk=5)) as server:
        await talking(server)
        for _ in range(4):
            await asyncio.sleep(0.1)
            heard(server)
        await asyncio.sleep(0.1)
        assert why(server) is None and ("close club",) not in server.calls.done
        await server.called("close club")
        assert why(server) == "quiet"


async def test_a_discussion_in_which_people_talk_ends_at_last_and_says_why(tmp_path, made_night):
    async with running(tmp_path, made_night, times=SOON) as server:
        one, two = await talking(server)
        began = time.monotonic()
        while why(server) is None:
            heard(server)
            await asyncio.sleep(0.02)
            assert time.monotonic() - began < 2
        assert 0.5 < time.monotonic() - began
        assert (await two.until(lambda state: state["over"]))["over"] == "too_long"
        await server.called("close club")


async def test_open_microphones_hold_a_discussion_no_longer_either(tmp_path, made_night):
    async with running(tmp_path, made_night, times=SOON, calls=Used("club")) as server:
        one, _ = await talking(server)
        assert (await one.until(lambda state: state["over"]))["over"] == "too_long"


async def test_the_longest_time_is_not_overstepped_until_the_next_look(tmp_path, made_night):
    async with running(tmp_path, made_night, times=replace(SOON, look_again=60), calls=Used("club")) as server:
        one, _ = await talking(server)
        assert (await one.until(lambda state: state["over"]))["over"] == "too_long"


async def test_an_end_that_cannot_be_written_closes_no_call_and_is_tried_again(tmp_path, made_night):
    async with running(tmp_path, made_night, times=SOON) as server:
        one, _ = await talking(server)
        server.app[STORE].db.execute("PRAGMA query_only = ON")
        await asyncio.sleep(0.4)
        assert ("close club",) not in server.calls.done and one.state["over"] is None
        server.app[STORE].db.execute("PRAGMA query_only = OFF")
        await server.called("close club")
        assert why(server) == "quiet"


def heard_alone(server, person):
    """Svaram has heard words of theirs in private just now."""
    with sqlite3.connect(server.db_path) as db:
        db.execute("UPDATE seen SET heard_at = ? WHERE person = ?", (time.time(), person))


async def test_words_to_svaram_in_private_hold_the_call_like_presses_however_long(tmp_path, made_night):
    """Without a press for longer than the longest time. The microphone counts for nothing here: only the words do. The silence that ends it is long enough for a machine that stands
    still for a moment between two of them."""
    async with running(tmp_path, made_night, times=replace(SOON, rest=0.6)) as server:
        one = await reader(server)
        await one.press("ask")
        began = time.monotonic()
        while time.monotonic() - began < 1.2:
            heard_alone(server, one.id)
            await asyncio.sleep(0.05)
            assert ("close", one.id) not in server.calls.done, f"closed after {time.monotonic() - began:.1f} s"
        assert await may_enter(one, "own")
        await server.called("close", one.id)
        assert time.monotonic() - began < 2.5


async def test_an_open_microphone_without_words_holds_it_only_for_the_longest_time_after_the_last_word(tmp_path, made_night):
    async with running(tmp_path, made_night, times=SOON) as server:
        one = await reader(server)
        server.calls.is_used = Used(one.id).is_used
        await one.press("ask")
        await asyncio.sleep(0.4)
        heard_alone(server, one.id)
        said = time.monotonic()
        await server.called("close", one.id)
        assert 0.5 < time.monotonic() - said < 1.0
