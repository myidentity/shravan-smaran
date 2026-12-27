"""The visit to the open evening on the real server, from "Join now" to the night's end: whose it is, what may be done where, and that nothing is open before the talk."""

import asyncio
import sqlite3
import time

import pytest

from server.hour import in_india
from server.live import Times
from tests.made_evening import FROM
from tests.made_night import FIRST, LAST
from tests.server_visitor import THREE, running, visitor

pytestmark = pytest.mark.asyncio
SENT = ("send", "send to")


def talk_of(server):
    return server.stored("SELECT number, line, ended_at, why FROM discussions ORDER BY id DESC LIMIT 1")[0]


async def test_opening_the_page_makes_nothing_and_says_that_one_can_be_begun(tmp_path, made_night):
    async with running(tmp_path, made_night) as server:
        page = await visitor(server)
        assert (await page.hello())["t"] == "ok"
        india = page.state["india"]
        assert page.state == {"t": "visit", "languages": ["en", "kn"], "you": None, "open": False, "over": False, "clubs": True, "club": None, "india": india, "shelf": {"clubs": [], "examples": {"en": [], "kn": []}, "asks": False}}
        assert india == {"weekday": in_india(time.time())["weekday"], "half_hours": india["half_hours"]}
        assert server.stored("SELECT count(*) FROM people") == [(1,)], "only the inviter of the club that was there"


async def test_join_now_makes_a_person_and_the_count_begins_with_all_four_in_sight(tmp_path, made_night):
    async with running(tmp_path, made_night) as server:
        page = await (await visitor(server)).join("kn")
        state = page.state
        assert page.secret and state["count"]["left_ms"] > 0 and page.place == "room" and state["you"]["language"] == "kn"
        assert [(one["name"], one["played"], one["place"]) for one in state["people"]] == [(name, k, "room") for k, name in enumerate(THREE, 1)]
        assert state["evening"] == {"turn": 0, "why": None, "finished": False} and state["may_discuss"] is False
        await page.until_place("reading")
        assert page.state["you"]["line"] == FROM and {one["place"] for one in page.state["people"]} == {"reading"}


async def test_no_call_is_open_and_no_worker_is_sent_before_the_talk(tmp_path, made_night):
    async with running(tmp_path, made_night) as server:
        page = await (await visitor(server)).join()
        for room in ("club", "own"):
            assert (await page.press("pass", room=room))["t"] == "sorry", "in the count"
        await page.until_place("reading")
        for room in ("club", "own"):
            assert (await page.press("pass", room=room))["t"] == "sorry", "with the book"
        await page.press("pause", line=FROM)
        assert (await page.press("go_on"))["t"] == "ok" and page.place == "reading"
        await asyncio.sleep(0.05)
        assert not [what for what in server.calls.done if what[0] in SENT]
        await page.read_to_the_end()
        await server.called("send to", talk_of(server)[0])
        assert (await page.press("pass", room="club"))["t"] == "pass" and ("send" not in {what[0] for what in server.calls.done})


async def test_the_last_line_opens_the_talk_as_far_as_the_night_goes(tmp_path, made_night):
    async with running(tmp_path, made_night) as server:
        page = await (await visitor(server)).reads()
        assert (await page.press("ended"))["t"] == "sorry", "only at the last line"
        await page.read_to_the_end()
        assert page.place == "room" and page.state["discussion"]["line"] == LAST and page.state["people"][0]["place"] == "room"
        assert (await page.press("ended"))["t"] == "sorry" and len(server.stored("SELECT id FROM discussions")) == 1, "once"


@pytest.mark.parametrize("t", ["ask", "discuss", "start", "wait", "join", "not_now", "come_in", "language", "cards", "not_today", "begin"])
async def test_what_an_evening_does_not_have_is_refused_everywhere(tmp_path, made_night, t):
    async with running(tmp_path, made_night) as server:
        page = await (await visitor(server)).join()
        assert (await page.press(t, code="kn", way="ear"))["t"] == "sorry"
        await page.until_place("reading")
        assert (await page.press(t, code="kn", way="ear"))["t"] == "sorry"
        await page.read_to_the_end()
        assert (await page.press(t, code="kn", way="ear"))["t"] == "sorry" and await page.now() == "room"


async def test_nobody_goes_from_the_talk_back_to_the_book_or_over_the_count(tmp_path, made_night):
    async with running(tmp_path, made_night) as server:
        page = await (await visitor(server)).join()
        assert (await page.press("go_on"))["t"] == "sorry" and page.state["count"]
        await page.until_place("reading")
        await page.read_to_the_end()
        assert (await page.press("go_on"))["t"] == "sorry" and await page.now() == "room"


# The end


async def test_and_then_ends_it_in_one_change_and_her_own_row_has_the_cards(tmp_path, made_night):
    async with running(tmp_path, made_night) as server:
        page = await (await visitor(server)).talks()
        told = len(page.told)
        assert (await page.press("enough"))["t"] == "ok"
        states = [one for one in page.told[told:] if one["t"] == "state"]
        assert [(one["you"]["place"], one["discussion"], one["evening"]["why"]) for one in states] == [("ended", None, None)], "one word, no step between"
        await server.called("close club")
        assert (await page.press("pass", room="club"))["t"] == "sorry"
        alone = await server.alone(like=page)
        await alone.hello()
        assert alone.state["cards"] == {"has": True, "today": True}
        assert (alone.you["line"], alone.you["furthest"]) == (FIRST, FIRST - 1), "her own place has not moved"
        assert (await alone.press("cards"))["t"] == "ok" and [len(one["cards"]) for one in alone.told if one["t"] == "cards"] == [3]
        assert [one["evening"] for one in alone.told if one["t"] == "cards"] == [True], "she has not finished the night: the evening gave them"
        assert (await page.press("enough"))["t"] == "sorry" and server.stored("SELECT count(*) FROM my_cards") == [(3,)]


async def test_an_evening_writes_three_cards_and_moves_nothing_else_of_hers(tmp_path, made_night):
    """Her row, her places and her cards in the store, field by field."""
    async with running(tmp_path, made_night) as server:
        page = await (await visitor(server)).talks()
        ((her,),) = server.stored("SELECT made_by FROM clubs WHERE kind = 'evening'")
        row = "SELECT line, furthest, in_book, stop, book, place, way, name, been, inviter, named, home FROM people WHERE id = ?"
        before = server.stored(row, her)
        assert before == [(FIRST, FIRST - 1, 0, 0, 1, "door", "ear", "", 0, 1, 0, None)]
        await page.press("enough")
        assert page.state["evening"] == {"turn": 0, "why": None, "finished": False}
        assert server.stored(row, her) == before and server.stored("SELECT * FROM places") == []
        cards = server.stored("SELECT person, card, question, rung, pressed, due - given FROM my_cards ORDER BY id")
        assert cards == [(her, number, None, 0, None, 0) for number in (1, 3, 4)]


@pytest.mark.parametrize(("line", "finished"), [(LAST, True), (LAST - 1, False)])
async def test_whether_she_has_come_to_the_end_herself_is_said_and_goes_by_her_own_row(tmp_path, made_night, line, finished):
    async with running(tmp_path, made_night) as server:
        page = await (await visitor(server)).join()
        ((her,),) = server.stored("SELECT made_by FROM clubs WHERE kind = 'evening'")
        with sqlite3.connect(server.db_path) as db:
            db.execute("UPDATE people SET furthest = ? WHERE id = ?", (line, her))
        await page.until_place("reading")
        await page.read_to_the_end()
        await page.press("enough")
        assert page.state["evening"]["finished"] is finished


async def test_before_the_talk_nobody_has_a_card(tmp_path, made_night):
    async with running(tmp_path, made_night) as server:
        page = await (await visitor(server)).reads()
        await page.press("leave")
        assert server.stored("SELECT count(*) FROM my_cards") == [(0,)]


async def test_the_row_of_the_visit_never_has_a_card_however_often_the_server_looks(tmp_path, made_night):
    """It stands at the night's end from the beginning. With a card in its name it could not be deleted the next day, and the server would not start."""
    quick = Times(count=0.1, look_again=0.05)
    async with running(tmp_path, made_night, times=quick) as server:
        page = await (await visitor(server)).join()
        await asyncio.sleep(0.4)
        assert server.stored("SELECT count(*) FROM my_cards") == [(0,)] and await page.now() == "reading"


async def test_leaving_the_talk_ends_it_and_shows_the_first_screen_at_once(tmp_path, made_night):
    async with running(tmp_path, made_night) as server:
        page = await (await visitor(server)).talks()
        told = len(page.told)
        assert (await page.press("leave"))["t"] == "ok"
        assert [one["t"] for one in page.told[told:]] == ["visit", "ok"] and page.state["open"] is False
        assert talk_of(server)[2] is not None and server.stored("SELECT count(*) FROM my_cards") == [(3,)]


async def test_ninety_quiet_seconds_end_it_and_a_press_a_word_or_a_turn_is_life(tmp_path, made_night):
    times = Times(count=0.1, leaves_room=60, left_out=60, look_at_store=0.05, evening_quiet=0.6)
    async with running(tmp_path, made_night, times=times) as server:
        page = await (await visitor(server)).talks()
        for sign in ("stir", "heard", "stir", "heard"):
            await asyncio.sleep(0.35)
            if sign == "stir":
                await page.send(t="stir")
            else:
                heard(server)
        assert await page.now() == "room"
        await asyncio.wait_for(page.until_place("ended"), 1.5)
        assert page.state["evening"]["why"] is None and talk_of(server)[3] == "quiet"
        await server.called("close club")


def heard(server):
    """As the worker writes it, for a word of hers and for a turn of the three."""
    with sqlite3.connect(server.db_path) as db:
        db.execute("UPDATE discussions SET heard_at = ?", (time.time(),))


async def test_when_she_has_no_page_any_more_the_three_do_not_talk_on(tmp_path, made_night):
    times = Times(count=0.1, leaves_room=0.2, left_out=0.4)
    async with running(tmp_path, made_night, times=times) as server:
        page = await (await visitor(server)).talks()
        await page.socket.close()
        await server.called("close club")
        assert talk_of(server)[3] == "one_left" and server.stored("SELECT count(*) FROM my_cards") == [(3,)]
        again = await visitor(server, like=page, word=page.word)
        await again.hello(fresh=False)
        assert again.place == "ended", "her page that comes back finds the night's end"


async def test_it_does_not_last_longer_than_an_hour_whatever_is_pressed(tmp_path, made_night):
    times = Times(count=0.1, look_at_store=0.05, longest_talk=0.5)
    async with running(tmp_path, made_night, times=times) as server:
        page = await (await visitor(server)).talks()
        for _ in range(4):
            await page.send(t="stir")
            await asyncio.sleep(0.1)
        await asyncio.wait_for(page.until_place("ended"), 1.5)

