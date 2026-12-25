"""Her call over real web sockets: it opens with her question and with nothing else, and ends with it."""

import asyncio
import sqlite3
import time

import pytest

from server.close import close_calls
from server.live import Times
from server.settings import identity
from server.store import Store
from tests.made_night import FIRST
from tests.server_livekit import MadeLiveKit
from tests.server_web import StandInCalls, running
from tests.test_server_minutes import Rooms, until
from tests.test_server_rooms import room_of

SOON = Times(look_again=0.1, after_microphone=0.4, longest_question=60)


class Talking(Rooms):
    """Everybody in a room has an open microphone."""

    async def is_used(self, link, person):
        return True


def calls_of(server, what, person):
    return server.calls.done.count((what, person))


async def settle():
    await asyncio.sleep(0.05)


async def test_a_call_opens_with_her_question_and_with_nothing_else(tmp_path, made_night):
    async with running(tmp_path, made_night) as server:
        one = await server.reader("ear")
        for t, what in [
            ("pause", {}), ("go_on", {"way": "ear"}), ("go_on", {"way": "eye"}), ("typed", {"q": 1, "text": "Who?"}), ("restart", {"way": "ear"}),
        ]:
            assert (await one.press(t, **what))["t"] == "ok"
            assert (await one.press("pass", room="own"))["t"] == "sorry"
        await settle()
        assert server.calls.done == []
        assert (await one.press("ask"))["t"] == "ok"
        await server.called("send", one.number)
        assert one.you["place"] == "asking" and one.you["ask"] == server.stored("SELECT number FROM asks ORDER BY id DESC")[0][0]
        given = await one.press("pass", room="own")
        assert given["t"] == "pass" and (given["room"], given["token"]) == ("own", f"pass-{one.number}-own")
        assert (await one.press("pass", room="club"))["t"] == "sorry"


@pytest.mark.parametrize("way", ["ear", "eye"])
@pytest.mark.parametrize(("then", "what"), [("go_on", {"way": "ear"}), ("go_on", {"way": "eye"}), ("leave", {}), ("restart", {"way": "ear"})])
async def test_it_ends_when_the_book_goes_on_or_she_leaves(tmp_path, made_night, way, then, what):
    async with running(tmp_path, made_night) as server:
        one = await server.reader(way)
        await one.press("ask")
        await one.press(then, **what)
        await server.called("close", one.number)
        assert (await one.press("pass", room="own"))["t"] == "sorry" and one.you["ask"] is None


async def test_by_eye_it_ends_with_the_answer_and_by_ear_the_answer_is_said_to_its_end(tmp_path, made_night):
    async with running(tmp_path, made_night, times=SOON, calls=Talking()) as server:
        eye, ear = await server.reader("eye"), await server.reader("ear")
        for one in (eye, ear):
            await one.press("ask")
            await one.press("pause")
        await settle()
        assert (eye.you["place"], ear.you["place"]) == ("text", "paused")
        assert (calls_of(server, "close", eye.number), calls_of(server, "close", ear.number)) == (1, 0)
        assert (await ear.press("pass", room="own"))["t"] == "sorry"
        await server.called("close", ear.number)


async def test_what_she_types_while_she_asks_aloud_ends_that(tmp_path, made_night):
    async with running(tmp_path, made_night) as server:
        one = await server.reader("eye")
        await one.press("ask")
        await one.ask_in_writing(1)
        assert one.you["place"] == "text"
        await server.called("close", one.number)
        assert calls_of(server, "send", one.number) == 1


async def test_a_new_page_of_hers_ends_the_call_of_the_older(tmp_path, made_night):
    async with running(tmp_path, made_night) as server:
        one = await server.reader("ear")
        await one.press("ask")
        await (await server.alone(like=one)).hello()
        await server.called("close", one.number)


async def test_a_page_that_has_gone_leaves_no_call_behind(tmp_path, made_night):
    async with running(tmp_path, made_night, times=SOON) as server:
        one = await server.reader("ear")
        await one.press("ask")
        await one.socket.close()
        began = time.monotonic()
        await server.called("close", one.number)
        assert time.monotonic() - began < 0.6
        back = await server.alone(like=one, word=one.word)
        await back.hello(fresh=False)
        assert back.you["place"] == "asking" and (await back.press("pass", room="own"))["t"] == "sorry"
        assert (await back.press("ask"))["t"] == "ok" and (await back.press("pass", room="own"))["t"] == "pass"


async def test_a_server_that_starts_again_ends_what_nobody_uses(tmp_path, made_night):
    async with running(tmp_path, made_night) as server:
        one = await server.reader("ear")
        await one.press("ask")
    async with running(tmp_path, made_night, times=SOON, club=(server.link, server.key)) as again:
        await again.called("close", one.number)


async def test_who_comes_back_with_an_old_pass_is_out_again_soon(tmp_path, made_night):
    calls = Rooms()
    async with running(tmp_path, made_night, times=SOON, calls=calls) as server:
        one = await server.reader("ear")
        await one.press("ask")
        room = room_of(Store(server.db_path), one.number)
        await one.press("go_on", way="ear")
        await server.called("close", one.number)
        for _ in range(3):
            calls.enter(room, identity(one.number), "agent-1")
            await until(lambda: room not in calls.there, 0.6)
    calls.enter(room, identity(one.number))
    async with running(tmp_path, made_night, times=SOON, calls=calls, club=(server.link, server.key)):
        await until(lambda: room not in calls.there, 0.6)


async def test_a_room_that_nobody_has_been_in_for_ten_minutes_is_not_looked_for_any_more(tmp_path, made_night):
    class Asked(Talking):
        rooms = ()

        async def crowd(self, rooms):
            self.rooms = set(rooms)
            return await super().crowd(rooms)

    class Later:
        by = 0

        def __call__(self):
            return time.time() + self.by

    calls, clock = Asked(), Later()
    plenty = dict.fromkeys(("minutes_a_person", "minutes_an_address", "minutes_a_day"), 1e9)
    async with running(tmp_path, made_night, times=SOON, calls=calls, clock=clock, **plenty) as server:
        gone, talks = await server.reader("ear"), await server.reader("ear")
        for page in (gone, talks):
            await page.press("ask")
        her, other = (room_of(Store(server.db_path), page.number) for page in (gone, talks))
        calls.enter(other, identity(talks.number), "agent-1")
        await until(lambda: {her, other} <= set(calls.rooms))
        clock.by = 599
        await asyncio.sleep(0.25)
        assert {her, other} <= set(calls.rooms)
        clock.by = 605
        await until(lambda: her not in calls.rooms)
        assert other in calls.rooms


async def test_after_a_stop_her_call_is_closed_and_only_rooms_that_may_be_open_are_asked_for(tmp_path, made_night):
    made = MadeLiveKit()
    address = await made.run()
    try:
        store = Store(tmp_path / "club.db")
        asked, never = [store.add_reader("en", "ear", "paused", FIRST, "a-page", time.time()) for _ in range(2)]
        store.add_ask(asked, time.time() - 3600)
        made.rooms = {room_of(store, asked): [], "somebody-elses": []}
        assert await close_calls(address, tmp_path / "club.db") == 1 and list(made.rooms) == ["somebody-elses"]
        assert room_of(store, never) not in str(made.asked)
    finally:
        await made.stop()


async def test_the_book_and_the_text_go_on_when_livekit_is_away(tmp_path, made_night):
    class Away(StandInCalls):
        async def send_worker(self, link, person):
            raise OSError("nobody there")

        close_own_room = crowd = is_used = send_worker

    async with running(tmp_path, made_night, times=SOON, calls=Away()) as server:
        one = await server.reader("eye")
        for number in range(2):
            assert (await one.press("ask"))["t"] == "ok"
            assert (await one.ask_in_writing(number))["kind"] == "answer"
            assert (await one.press("go_on", way="ear"))["t"] == "ok"


# What may be used up


async def test_calls_at_one_moment(tmp_path, made_night):
    async with running(tmp_path, made_night, calls_an_address=2, calls_at_once=50) as server:
        one, two, three = [await server.reader("eye") for _ in range(3)]
        for page in (one, two, one):
            assert (await page.press("ask"))["t"] == "ok"
        answer = await three.press("ask")
        assert (answer["t"], answer["why"], three.you["place"], three.state["over"]) == ("sorry", "calls", "text", None)
        assert server.stored("SELECT count(*) FROM asks WHERE person = ?", three.number) == [(0,)]
        await one.press("go_on", way="eye")
        await server.called("close", one.number)
        await settle()
        assert (await three.press("ask"))["t"] == "ok"


async def test_when_her_minutes_are_over_the_call_is_closed_and_she_can_only_type(tmp_path, made_night):
    calls = Talking()
    async with running(tmp_path, made_night, times=SOON, calls=calls, minutes_a_person=0.02) as server:
        one, other = await server.reader("ear"), await server.reader("ear")
        for page in (one, other):
            await page.press("ask")
        store = Store(server.db_path)
        calls.enter(room_of(store, one.number), identity(one.number), "agent-1")
        await one.until(lambda state: state["over"] == "talk")
        await until(lambda: calls.there == {})
        for press in ({"t": "ask"}, {"t": "pass", "room": "own"}):
            answer = await one.press(**press)
            assert (answer["t"], answer["why"]) == ("sorry", "talk")
        assert (await one.ask_in_writing(1))["kind"] == "answer"
        assert (await one.press("go_on", way="ear"))["t"] == "ok"
        assert other.state["over"] is None and (await other.press("ask"))["t"] == "ok"
        mark = store.mark_of(one.number)
        minutes = server.stored("SELECT minutes FROM addresses WHERE mark = ?", mark)[0][0]
        assert minutes == pytest.approx(server.stored("SELECT total(used) FROM minutes")[0][0]) and minutes >= 0.02


@pytest.mark.parametrize("number", ["minutes_an_address", "minutes_a_day"])
async def test_her_address_and_everybody_have_a_most_too(tmp_path, made_night, number):
    calls = Talking()
    async with running(tmp_path, made_night, times=SOON, calls=calls, **{number: 0.01}) as server:
        one, other = await server.reader("ear"), await server.reader("eye")
        await one.press("ask")
        calls.enter(room_of(Store(server.db_path), one.number), identity(one.number), "agent-1")
        await other.until(lambda state: state["over"] == "talk")
        assert (await other.press("ask"))["why"] == "talk"
        guest = await server.guest()
        assert guest.state["enough"] is (number == "minutes_a_day")


@pytest.mark.parametrize("over", ["talk", "all"])
async def test_when_the_rupees_are_used_up_she_is_told_what_is_left_and_nobody_is_sent(tmp_path, made_night, over):
    async with running(tmp_path, made_night) as server:
        one = await server.reader("ear")
        server.written.used_up = over
        answer = await one.press("ask")
        assert (answer["t"], answer["why"]) == ("sorry", over)
        await one.press("pause")
        assert one.state["over"] == over and one.you["place"] == "paused"
        await settle()
        assert calls_of(server, "send", one.number) == 0


async def test_words_that_svaram_hears_and_presses_hold_an_open_microphone(tmp_path, made_night):
    times = Times(look_again=0.1, after_microphone=0.2, longest_question=0.4)
    async with running(tmp_path, made_night, times=times, calls=Talking()) as server:
        one = await server.reader("ear")
        await one.press("ask")
        for turn in range(12):
            if turn % 2:
                await one.send(t="stir")
            else:
                with sqlite3.connect(server.db_path) as db:
                    db.execute("UPDATE seen SET heard_at = ? WHERE person = ?", (time.time(), one.number))
            await asyncio.sleep(0.07)
        assert calls_of(server, "close", one.number) == 0
        await server.called("close", one.number)
