"""The open evening when something comes between: a page that is loaded again, a line that dies, a second tab, a second visitor, a server that starts anew, and the tops."""

import asyncio
import sqlite3
import time

import pytest

from book.day import day_of
from server.live import Times
from tests.made_evening import FROM
from tests.made_night import LAST
from tests.made_written import MadeWritten
from tests.server_visitor import running, visitor

pytestmark = pytest.mark.asyncio


# A page that is loaded again, at every step


async def test_back_out_of_the_count_and_in_again_counts_anew(tmp_path, made_night):
    async with running(tmp_path, made_night, times=Times(count=0.3)) as server:
        page = await (await visitor(server)).join()
        assert (await page.press("leave"))["t"] == "ok" and page.state == {**page.state, "t": "visit", "open": True, "over": False}
        await asyncio.sleep(0.4)
        assert await page.now() == "visit", "the count is over for nobody"
        assert (await page.press("join_now", code="en"))["t"] == "ok" and page.state["count"]
        assert (await page.until_place("reading"))["you"]["line"] == FROM
        assert len(server.stored("SELECT id FROM clubs WHERE kind = 'evening'")) == 1, "it is the same evening"


async def test_back_out_of_the_book_and_in_again_goes_on_where_it_was(tmp_path, made_night):
    async with running(tmp_path, made_night) as server:
        page = await (await visitor(server)).reads()
        await page.send(t="at", line=FROM + 1)
        await page.press("leave")
        assert page.state["open"] is True
        await page.press("join_now", code="kn")
        you = page.state["you"]
        assert (you["place"], you["line"], you["language"]) == ("reading", FROM + 1, "en"), "the language stays the visit's own"


async def test_a_new_page_in_the_count_and_with_the_book_finds_her_there(tmp_path, made_night):
    async with running(tmp_path, made_night, times=Times(count=0.4)) as server:
        page = await (await visitor(server)).join()
        again = await visitor(server, like=page)
        await again.hello()
        assert again.state["count"] and again.place == "room"
        await again.until_place("reading")
        await again.send(t="at", line=FROM + 1)
        last = await visitor(server, like=page)
        await last.hello()
        assert last.place == "paused" and last.state["you"]["line"] == FROM + 1, "a new page has no sound that may play yet"


async def test_a_new_page_in_the_talk_is_in_the_talk_and_svaram_is_sent_if_it_is_missing(tmp_path, made_night):
    async with running(tmp_path, made_night) as server:
        page = await (await visitor(server)).talks()
        await asyncio.sleep(0.05)
        server.calls.done.clear()
        again = await visitor(server, like=page)
        await again.hello()
        assert again.place == "room" and again.state["discussion"]
        await server.called("send to", again.state["discussion"]["number"])


async def test_a_new_page_at_the_end_is_the_first_screen_and_a_second_evening_can_be_begun(tmp_path, made_night):
    async with running(tmp_path, made_night) as server:
        page = await (await visitor(server)).talks()
        await page.press("enough")
        again = await visitor(server, like=page)
        await again.hello()
        assert (again.state["t"], again.state["open"], again.state["over"]) == ("visit", False, False)
        await again.press("join_now", code="en")
        assert again.state["count"] and again.state["evening"]["turn"] == 0


@pytest.mark.parametrize("step", ["count", "reading", "paused", "room", "ended"])
async def test_a_line_that_dies_and_comes_back_finds_everything_as_it_was(tmp_path, made_night, step):
    async with running(tmp_path, made_night, times=Times(count=0.3)) as server:
        page = await (await visitor(server)).join()
        if step != "count":
            await page.until_place("reading")
        if step == "paused":
            await page.press("pause")
        if step in ("room", "ended"):
            await page.read_to_the_end()
        if step == "ended":
            await page.press("enough")
        await page.socket.close()
        again = await visitor(server, like=page, word=page.word)
        assert (await again.hello(fresh=False))["t"] == "ok"
        assert again.place == {"count": "room"}.get(step, step) and bool(again.state["count"]) == (step == "count")


async def test_a_second_tab_takes_the_evening_and_the_first_one_is_told(tmp_path, made_night):
    async with running(tmp_path, made_night) as server:
        page = await (await visitor(server)).reads()
        tab = await visitor(server, like=page)
        await tab.hello()
        while (await page.next())["t"] != "replaced":
            pass
        assert (await page.press("pause"))["t"] == "sorry" and (await page.press("join_now", code="en"))["t"] == "sorry"
        assert (await tab.press("go_on"))["t"] == "ok"
        assert (await page.hello(fresh=False))["t"] == "sorry" and page.told[-2]["t"] == "replaced", "it does not come back by itself"


async def test_a_tab_that_stood_on_the_first_screen_joins_the_evening_that_is_open(tmp_path, made_night):
    async with running(tmp_path, made_night) as server:
        page = await (await visitor(server)).join()
        await page.press("leave")
        tab = await visitor(server, like=page)
        await tab.hello()
        await page.press("join_now", code="en")
        assert (await tab.press("join_now", code="en"))["t"] == "ok" and tab.place in ("room", "reading")
        assert len(server.stored("SELECT id FROM clubs WHERE kind = 'evening'")) == 1


# Two visitors


async def test_two_visitors_at_once_never_see_each_other(tmp_path, made_night):
    async with running(tmp_path, made_night) as server:
        reads_alone = await server.reader(language="kn")  # the second one has a row of her own already
        one, two = await (await visitor(server)).talks(), await (await visitor(server, like=reads_alone)).talks("kn")
        for page in (one, two):
            assert [bool(person["played"]) for person in page.state["people"]] == [True] * 3 and page.state["inside"] is False
        assert one.state["discussion"]["number"] != two.state["discussion"]["number"]
        assert {one["id"] for one in one.state["people"]}.isdisjoint({one["id"] for one in two.state["people"]})
        told = len(two.told)
        await one.press("enough")
        assert await two.heard_since(told) == [] and await two.now() == "room"


async def test_the_link_of_an_evening_and_the_secret_of_its_visitor_open_nothing_at_a_clubs_address(tmp_path, made_night):
    async with running(tmp_path, made_night) as server:
        page = await (await visitor(server)).join()
        ((link,),) = server.stored("SELECT link FROM clubs WHERE kind = 'evening'")
        async with server.http.get(f"{server.address}/c/{link}") as answer:
            assert answer.status == 404
        stranger = await server.browser()
        stranger.link, stranger.secret = link, page.secret
        assert (await stranger.hello())["t"] == "sorry" and stranger.told[0]["t"] == "no_club"
        assert link not in "".join(map(str, page.told)), "her own page is not told it either"


# The server starts anew


@pytest.mark.parametrize("step", ["reading", "room"])
async def test_the_server_starts_anew_in_the_middle(tmp_path, made_night, step):
    async with running(tmp_path, made_night) as server:
        page = await (await visitor(server)).reads()
        if step == "room":
            await page.read_to_the_end()
        club = server.link, server.key
    async with running(tmp_path, made_night, club=club, times=Times(evening_quiet=0.4, look_at_store=0.05)) as server:
        again = await visitor(server, like=page, word=page.word)
        assert (await again.hello(fresh=False))["t"] == "ok" and again.place == step
        if step == "room":
            await asyncio.wait_for(again.until_place("ended"), 2)


async def test_a_talk_to_which_nobody_comes_back_after_the_start_is_over(tmp_path, made_night):
    async with running(tmp_path, made_night) as server:
        page = await (await visitor(server)).talks()
        club = server.link, server.key
    async with running(tmp_path, made_night, club=club, times=Times(leaves_room=0.1)) as server:
        await server.called("close club")
        assert server.stored("SELECT count(*) FROM my_cards") == [(3,)] and page.secret


# The tops


async def test_when_the_evening_is_over_for_today_the_first_screen_says_so_and_so_does_the_press(tmp_path, made_night):
    async with running(tmp_path, made_night, written=MadeWritten()) as server:
        page = await visitor(server)
        await page.hello()
        assert page.state["over"] is False
        server.written.a_visit = False
        answer = await page.press("join_now", code="en")
        assert (answer["t"], answer["why"]) == ("sorry", "evening") and server.stored("SELECT count(*) FROM clubs") == [(1,)]
        late = await visitor(server)
        await late.hello()
        assert late.state["over"] is True


async def test_whichever_top_it_is_the_page_is_told_one_thing(tmp_path, made_night):
    async with running(tmp_path, made_night, people_a_minute=1) as server:
        await (await visitor(server)).join()
        second = await visitor(server)
        await second.hello()
        answer = await second.press("join_now", code="en")
        assert (answer["t"], answer["why"]) == ("sorry", "evening"), "too many new people from there"


async def test_rupees_that_end_on_the_way_let_svaram_finish_and_then_it_was_the_evening(tmp_path, made_night):
    times = Times(count=0.1, look_at_store=0.05, evening_last_words=0.5)
    async with running(tmp_path, made_night, times=times, written=MadeWritten()) as server:
        page = await (await visitor(server)).talks()
        server.written.used_up = "talk"
        await asyncio.sleep(0.3)
        assert await page.now() == "room"
        await asyncio.wait_for(page.until_place("ended"), 1.5)
        assert page.state["evening"]["why"] == "top" and server.stored("SELECT count(*) FROM my_cards") == [(3,)]
        await server.called("close club")


async def test_minutes_that_end_on_the_way_end_it_at_once(tmp_path, made_night):
    async with running(tmp_path, made_night, times=Times(count=0.1, look_at_store=0.05), minutes_a_visit=5) as server:
        page = await (await visitor(server)).talks()
        ((club,),) = server.stored("SELECT id FROM clubs WHERE kind = 'evening'")
        uses(server, club, 5)
        await asyncio.wait_for(page.until_place("ended"), 1.5)
        assert page.state["evening"]["why"] == "top"


async def test_a_top_that_was_reached_while_the_book_was_read_ends_it_without_a_talk(tmp_path, made_night):
    async with running(tmp_path, made_night, times=Times(count=0.1), minutes_a_visit=5) as server:
        page = await (await visitor(server)).reads()
        ((club,),) = server.stored("SELECT id FROM clubs WHERE kind = 'evening'")
        uses(server, club, 5)
        await page.read_to_the_end()
        assert page.place == "ended" and page.state["evening"]["why"] == "top" and page.state["you"]["line"] == LAST
        await asyncio.sleep(0.05)
        assert not [what for what in server.calls.done if what[0] == "send to"] and server.stored("SELECT count(*) FROM my_cards") == [(3,)]


def uses(server, club, minutes):
    """So long a call of this evening has lasted."""
    with sqlite3.connect(server.db_path) as db:
        db.execute("INSERT INTO minutes (day, club, used) VALUES (?, ?, ?)", (day_of(time.time()), club, minutes))


async def test_a_third_evening_of_one_day_is_begun_and_a_fourth(tmp_path, made_night):
    """Two a day were all once, and whoever came again was told that the evening is over. How often somebody comes is not counted any more."""
    async with running(tmp_path, made_night) as server:
        page = await visitor(server)
        for _ in range(4):
            await page.talks()
            await page.press("leave")
            assert page.state["over"] is False
