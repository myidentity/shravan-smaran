"""No page, whatever it sends, holds a call without end: LiveKit's minutes are counted by the server's own clock, and there is
a most of them a day."""

import asyncio
from dataclasses import replace
from datetime import datetime

import pytest

from book.day import INDIA, day_of
from server.live import Times
from server.settings import club_room, identity, own_room
from server.store import Store
from tests.server_web import StandInCalls, running

SOON = Times(count=0.05, leaves_room=60, left_out=60, rest=0.3, look_again=0.1, longest_talk=60, longest_question=60)
PLENTY = {"minutes_a_club": 1000, "minutes_a_day": 1000}


class Rooms(StandInCalls):
    """LiveKit's rooms, and who is in them, whether the server likes it or not."""

    def __init__(self):
        super().__init__()
        self.there = {}
        self.silent = 0  # so many times more LiveKit does not answer when somebody is to be put out

    def enter(self, room, *people):
        self.there.setdefault(room, set()).update(people)

    async def crowd(self, rooms):
        return {room: sorted(people) for room, people in self.there.items() if people and room in rooms}

    async def close_club_room(self, link):
        await super().close_club_room(link)
        self.there.pop(club_room(link), None)

    async def put_out(self, link, person):
        await super().put_out(link, person)
        if self.silent:
            self.silent -= 1
            raise TimeoutError
        self.there.get(club_room(link), set()).discard(identity(person))

    async def close_own_room(self, link, person):
        await super().close_own_room(link, person)
        self.there.pop(own_room(link, person), None)


async def until(true, seconds=2.0):
    async with asyncio.timeout(seconds):
        while not true():
            await asyncio.sleep(0.01)


async def reader(server):
    one = await server.guest()
    await one.press("start")
    await one.until_place("reading")
    return one


@pytest.mark.parametrize("where", ["club", "own"])
async def test_who_comes_back_into_a_resting_room_with_an_old_pass_is_out_again_soon(tmp_path, made_night, where):
    calls = Rooms()
    async with running(tmp_path, made_night, times=SOON, calls=calls, **PLENTY) as server:
        one = await (server.guest() if where == "club" else reader(server))
        room = club_room(server.link) if where == "club" else own_room(server.link, one.id)
        await server.called(*(("close club",) if where == "club" else ("close", one.id)))
        for _ in range(3):  # the pass from before the rest still opens the door
            calls.enter(room, "p-2", "agent-1")
            await until(lambda: room not in calls.there, 0.6)
        assert (await one.press("pass", room=where))["t"] == "sorry"


async def test_nobody_stays_in_the_room_of_somebody_who_is_at_the_door(tmp_path, made_night):
    calls = Rooms()
    async with running(tmp_path, made_night, calls=calls) as server:
        one = await server.guest()
        await one.press("leave")
    async with running(tmp_path, made_night, times=SOON, calls=calls, club=(server.link, server.key), **PLENTY):
        calls.enter(own_room(server.link, one.id), "p-2")
        await until(lambda: calls.there == {}, 0.6)


async def test_presses_without_end_hold_a_call_no_longer_than_the_most_of_a_day(tmp_path, made_night):
    calls = Rooms()
    most = {"minutes_a_club": 0.02, "minutes_a_day": 1}  # 1.2 person-seconds: two people for some 0.6 s
    async with running(tmp_path, made_night, times=SOON, calls=calls, **most) as server:
        one = await reader(server)
        room = own_room(server.link, one.id)
        calls.enter(room, f"p-{one.id}", "agent-1")
        began = asyncio.get_running_loop().time()
        while room in calls.there:
            await one.send(t="stir")
            await asyncio.sleep(0.05)
            assert asyncio.get_running_loop().time() - began < 3, "it is held for ever"
        assert asyncio.get_running_loop().time() - began > 0.35, "the most is counted, and not guessed"
        state = await one.until(lambda state: state["enough"])
        assert state["you"]["place"] == "reading", "the book goes on"
        calls.done.clear()
        for press in ("pause", "ask"):
            assert (await one.press(press))["t"] == "ok"
        await one.send(t="stir")
        assert (await one.press("pass", room="own"))["t"] == "sorry"
        assert ("send", one.id) not in calls.done, "nor is Svaram sent into a room that may not be open"


async def test_one_clubs_talk_does_not_use_up_anothers_day_but_the_whole_store_has_a_most_too(tmp_path, made_night):
    calls = Rooms()
    async with running(tmp_path, made_night, times=SOON, calls=calls, minutes_a_club=0.003, minutes_a_day=1000) as server:
        store = Store(server.db_path)
        other, _ = store.make_club("Asha", "Another", None, made_night.first, 0.0)
        one = await server.guest()
        calls.enter(club_room(server.link), "p-2", "p-3")
        await one.until(lambda state: state["enough"])
        stranger = await server.browser()
        stranger.link = other
        await stranger.come()
        assert stranger.state["enough"] is False and (await stranger.press("pass", room="club"))["t"] == "pass"
    async with running(tmp_path, made_night, times=SOON, club=(other, ""), minutes_a_club=1000, minutes_a_day=0.003) as server:
        late = await server.guest()
        assert late.state["enough"] is True


async def test_the_most_is_kept_when_the_server_starts_again(tmp_path, made_night):
    calls = Rooms()
    most = {"minutes_a_club": 0.003, "minutes_a_day": 1000}  # before the rest closes the room
    async with running(tmp_path, made_night, times=SOON, calls=calls, **most) as server:
        one = await server.guest()
        calls.enter(club_room(server.link), "p-2", "p-3")
        await one.until(lambda state: state["enough"])
    async with running(tmp_path, made_night, times=SOON, calls=calls, club=(server.link, server.key), **most) as again:
        back = await again.browser(like=one)
        await back.hello()
        assert back.state["enough"] is True
        assert (await back.press("pass", room="club"))["t"] == "sorry"


async def test_a_livekit_that_does_not_answer_does_not_stop_the_counting(tmp_path, made_night):
    class Deaf(Rooms):
        deaf = False

        async def crowd(self, rooms):
            if self.deaf:
                raise OSError("nobody there")
            return await super().crowd(rooms)

    calls = Deaf()
    async with running(tmp_path, made_night, times=SOON, calls=calls, minutes_a_club=0.02, minutes_a_day=1000) as server:
        one = await server.guest()
        calls.enter(club_room(server.link), "p-2", "p-3", "p-4", "p-5")
        await asyncio.sleep(0.25)
        calls.deaf = True
        await one.until(lambda state: state["enough"])


@pytest.mark.parametrize(
    ("moment", "day"),
    [((2026, 12, 25, 4, 59), "2026-12-24"), ((2026, 12, 25, 5, 0), "2026-12-25"), ((2026, 12, 26, 0, 30), "2026-12-25")],
)
def test_a_day_begins_at_five_in_the_morning_in_india(moment, day):
    assert day_of(datetime(*moment, tzinfo=INDIA).timestamp()) == day


def test_the_minutes_of_a_day_are_added_up_for_a_club_and_for_all(tmp_path, made_night):
    store = Store(tmp_path / "club.db")
    one, two = (store.club_of(store.make_club("A", "B", None, 4, 0.0)[0]).id for _ in range(2))
    for club, minutes in ((one, 1.5), (one, 2.0), (two, 4.0)):
        store.add_minutes("2026-12-25", club, minutes)
    store.add_minutes("2026-12-26", one, 9.0)
    assert store.minutes("2026-12-25", one) == 3.5 and store.minutes("2026-12-25") == 7.5
    assert store.minutes("2026-12-27", one) == store.minutes("2026-12-27") == 0


AWAKE = replace(SOON, rest=60)  # nobody has been quiet for long: only the most of the day can end it


@pytest.mark.parametrize("silent", [0, 2])
async def test_who_has_left_is_put_out_of_the_call_however_often_it_takes(tmp_path, made_night, silent):
    """LiveKit may be silent just then, and whoever had a pass but had not come in yet can still use it from the door."""
    calls = Rooms()
    async with running(tmp_path, made_night, times=AWAKE, calls=calls, **PLENTY) as server:
        stays, goes = await server.guest(), await server.guest()
        room = club_room(server.link)
        calls.enter(room, identity(stays.id), "agent-1")
        if silent:
            calls.enter(room, identity(goes.id))
            calls.silent = silent
        await goes.press("leave")
        if not silent:
            await server.called("put out", goes.id)
            calls.enter(room, identity(goes.id))  # with the pass from before
        await until(lambda: calls.there[room] == {identity(stays.id), "agent-1"})
        await asyncio.sleep(0.3)
        assert ("put out", stays.id) not in calls.done and ("close club",) not in calls.done


async def test_one_whom_livekit_does_not_put_out_keeps_nobody_else_in(tmp_path, made_night):
    class Stubborn(Rooms):
        async def put_out(self, link, person):
            if person == first.id:
                raise TimeoutError
            await super().put_out(link, person)

    calls = Stubborn()
    async with running(tmp_path, made_night, times=AWAKE, calls=calls, **PLENTY) as server:
        stays, first, second = [await server.guest() for _ in range(3)]
        for page in (first, second):
            await page.press("leave")
        await server.called("put out", second.id)
        room = club_room(server.link)
        calls.enter(room, *(identity(page.id) for page in (stays, first, second)))
        await until(lambda: calls.there[room] == {identity(stays.id), identity(first.id)})


async def two_who_read(server):
    """Both with the book, so that they have something to talk about."""
    pages = [await server.guest(), await server.guest()]
    await pages[0].press("start")
    for page in pages:
        await page.until_place("reading")
    return pages


def discussions(server):
    return server.stored("SELECT ended_at IS NULL, why FROM discussions")


async def test_a_discussion_ends_with_the_most_of_the_day_and_says_that_it_was_long(tmp_path, made_night):
    calls = Rooms()
    async with running(tmp_path, made_night, times=AWAKE, calls=calls, minutes_a_club=0.02, minutes_a_day=1) as server:
        one, other = await two_who_read(server)
        assert (await one.press("discuss"))["t"] == "ok"
        assert (await other.press("join"))["t"] == "ok"
        assert discussions(server) == [(1, None)]
        calls.enter(club_room(server.link), f"p-{one.id}", f"p-{other.id}", "agent-1")
        state = await one.until(lambda state: state["enough"] and state["discussion"] is None)
        assert state["over"] == "too_long" and discussions(server) == [(0, "too_long")]


async def test_when_the_day_has_had_its_most_nobody_can_open_a_discussion(tmp_path, made_night):
    calls = Rooms()
    async with running(tmp_path, made_night, times=AWAKE, calls=calls, minutes_a_club=0.02, minutes_a_day=1) as server:
        one, other = await two_who_read(server)
        assert (await one.until(lambda state: len(state["people"]) == 1))["may_discuss"]
        calls.enter(own_room(server.link, one.id), f"p-{one.id}", "agent-1")
        state = await one.until(lambda state: state["enough"])
        assert not state["may_discuss"]
        calls.done.clear()
        assert (await one.press("discuss"))["t"] == "sorry"
        assert discussions(server) == [] and one.state["you"]["place"] == "reading"
        assert not [what for what in calls.done if what[0] == "send to"]
