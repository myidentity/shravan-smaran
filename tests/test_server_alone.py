"""Somebody who opens the bare address, over real web sockets: who she is, what her page is told, and what it is never told."""

import asyncio
import json
import time

import pytest

from book.day import day_of
from server.live import Times
from server.store import Store
from tests.made_night import FIRST, LAST
from tests.server_web import ALONE, running

WHOLE = {"t", "languages", "you", "books", "nights", "goes_on", "over", "cards", "club_light"}
NO_CARDS = {"has": False, "today": False}
HERS = {"language", "way", "place", "book", "line", "furthest", "finished", "ask"}


async def test_the_bare_address_gives_the_page_and_opening_it_makes_nothing(tmp_path, made_night):
    async with running(tmp_path, made_night) as server:
        async with server.http.get(f"{server.address}/") as answer:
            assert (answer.status, await answer.text()) == (200, ALONE)
        before = server.stored("SELECT (SELECT count(*) FROM people), (SELECT count(*) FROM clubs), (SELECT count(*) FROM seen)")
        page = await server.alone()
        assert (await page.hello())["t"] == "ok"
        assert page.state == {"t": "reader", "languages": ["en", "kn"], "you": None, "books": [], "nights": [], "goes_on": None, "over": None, "cards": NO_CARDS, "club_light": False}
        for press in ("go_on", "ask", "typed", "leave", "pass", "come_in", "start", "restart", "discuss", "join", "cards", "not_today"):
            assert (await page.press(press, way="ear", q=1, text="Who?", room="own"))["t"] == "sorry"
        assert server.stored("SELECT (SELECT count(*) FROM people), (SELECT count(*) FROM clubs), (SELECT count(*) FROM seen)") == before


@pytest.mark.parametrize(("way", "place"), [("ear", "reading"), ("eye", "text")])
async def test_her_first_press_makes_her_a_person(tmp_path, made_night, way, place):
    async with running(tmp_path, made_night) as server:
        page = await server.alone()
        await page.hello()
        assert (await page.press("begin", code="kn", way="nose"))["t"] == "sorry" and page.secret is None
        assert (await page.press("begin", code="kn", way=way))["t"] == "ok"
        assert [message["t"] for message in page.told[-3:]] == ["who", "reader", "ok"] and len(page.secret) > 30
        assert page.you == {"language": "kn", "way": way, "place": place, "book": "shyamchi_aai", "line": FIRST, "furthest": FIRST - 1, "finished": False, "ask": None}
        assert (await page.press("begin", code="kn", way=way))["t"] == "sorry", "she is somebody already"
        assert server.calls.done == [], "no call opens with the book"


async def test_a_person_without_a_hello_is_nobody(tmp_path, made_night):
    async with running(tmp_path, made_night) as server:
        page = await server.alone()
        assert (await page.press("here"))["t"] == "ok"
        assert (await page.press("begin", code="en", way="ear"))["t"] == "sorry"
        guest = await server.guest()
        for press in ("begin", "typed", "restart", "read_far"):
            assert (await guest.press(press, code="en", way="ear", q=1, text="Who?"))["t"] == "sorry", "nor is it done in a club"


async def test_no_message_to_her_page_speaks_of_anybody_else(tmp_path, made_night):
    async with running(tmp_path, made_night) as server:
        await server.guest(name="Asha")
        other = await server.reader("ear")
        one = await server.reader("eye")
        await one.view(4, 7)
        for t, what in (("ask", {}), ("pause", {}), ("go_on", {"way": "ear"}), ("leave", {}), ("restart", {"way": "eye"})):
            assert (await one.press(t, **what))["t"] == "ok"
        told = len(one.told)
        await other.send(t="at", line=9)
        await other.press("ask")
        assert await one.heard_since(told) == []
        for message in one.told:
            if message["t"] == "reader":
                assert set(message) == WHOLE and (message["you"] is None or set(message["you"]) == HERS)
            else:
                assert message["t"] in ("ok", "who", "here")


async def test_nobody_comes_into_her_book(tmp_path, made_night):
    async with running(tmp_path, made_night) as server:
        one = await server.reader()
        (link,) = server.stored("SELECT link FROM clubs WHERE alone = 1")[0]
        async with server.http.get(f"{server.address}/c/{link}") as answer:
            assert answer.status == 404
        stranger = await server.browser()
        stranger.link = link
        assert (await stranger.hello(secret=one.secret))["t"] == "sorry" and stranger.told[0]["t"] == "no_club"
        guest = await server.guest()
        nobody = await server.alone()
        await nobody.hello(secret=guest.secret)
        assert nobody.state["you"]["line"] == FIRST, "who is in a club has a book of their own at the bare address, and not hers"
        assert link not in json.dumps(one.told)


async def test_a_page_that_changes_from_a_club_to_the_bare_address_leaves_its_person_behind(tmp_path, made_night):
    async with running(tmp_path, made_night, times=Times(leaves_room=0.1, left_out=0.2)) as server:
        guest, other = await server.guest(), await server.guest()
        await other.until(lambda state: state["people"])
        assert (await guest.press("hello", alone=True, page="a-page", fresh=True))["t"] == "ok"
        assert guest.told[-2] == {"t": "reader", "languages": ["en", "kn"], "you": None, "books": [], "nights": [], "goes_on": None, "over": None, "cards": NO_CARDS, "club_light": False}
        await other.until(lambda state: state["people"] == [])


async def test_the_view_moves_her_numbers_without_an_answer_and_only_when_something_shows(tmp_path, made_night):
    async with running(tmp_path, made_night) as server:
        one = await server.reader("eye")
        told = len(one.told)
        await one.view(4, 7)
        await one.view(4, 7)
        await one.view(12, 13)  # looking ahead
        await one.view(None, "7")
        assert [message["t"] for message in await one.heard_since(told)] == ["reader"] and one.numbers == (4, 7)
        assert (await one.press("read_far", first=12, last=13))["t"] == "ok" and one.numbers == (12, 13)
        assert (await one.press("read_far", first=13, last=40))["t"] == "sorry"


async def test_by_ear_to_the_last_line_and_again_from_the_beginning(tmp_path, made_night):
    async with running(tmp_path, made_night) as server:
        one = await server.reader("ear")
        for line in range(FIRST, LAST + 1):
            await one.send(t="at", line=line)
        assert (await one.press("ended"))["t"] == "ok"
        assert (one.you["place"], *one.numbers) == ("ended", LAST, LAST)
        assert (await one.ask_in_writing(5))["q"] == 5 and one.you["place"] == "ended"
        await one.press("restart", way="ear")
        assert (one.you["place"], *one.numbers) == ("reading", FIRST, LAST)


async def test_by_eye_to_the_last_line_and_back(tmp_path, made_night):
    async with running(tmp_path, made_night) as server:
        one = await server.reader("eye", "kn")
        for first in (4, 7, 10, 12):
            await one.view(first, min(first + 3, LAST))
        await one.press("here")
        assert one.numbers == (12, LAST) and one.you["place"] == "text"
        await one.view(5, 8)
        assert (await one.press("ask"))["t"] == "ok" and one.numbers == (5, LAST)
        assert server.stored("SELECT line FROM asks") == [(LAST,)], "she may ask about all she has read"
        await one.press("pause")
        assert (one.you["place"], one.you["way"], *one.numbers) == ("text", "eye", 5, LAST)


async def test_every_new_page_begins_at_the_first_screen_and_a_line_that_died_changes_nothing(tmp_path, made_night):
    async with running(tmp_path, made_night) as server:
        one = await server.reader("ear")
        await one.send(t="at", line=8)
        await one.press("here")
        same = await server.alone(like=one, word=one.word)
        await same.hello(fresh=False)
        assert (same.you["place"], *same.numbers) == ("reading", 8, 8)
        newer = await server.alone(like=one)
        await newer.hello()
        assert (newer.you["place"], newer.you["way"], *newer.numbers) == ("door", "ear", 8, 8)
        assert (await same.next())["t"] == "replaced" and (await same.press("go_on", way="ear"))["t"] == "sorry"
        assert (await same.hello(fresh=False))["t"] == "sorry" and same.told[-2]["t"] == "replaced"
        assert (await newer.press("go_on", way="eye"))["t"] == "ok"
        assert (newer.you["place"], newer.you["way"], *newer.numbers) == ("text", "eye", 8, 8)


async def test_another_server_knows_her_by_her_browser(tmp_path, made_night):
    async with running(tmp_path, made_night) as server:
        one = await server.reader("eye", "kn")
        await one.view(4, 8)
        await one.press("here")
    async with running(tmp_path, made_night, club=(server.link, server.key)) as again:
        back = await again.alone(like=one)
        await back.hello()
        assert back.you == {"language": "kn", "way": "eye", "place": "door", "book": "shyamchi_aai", "line": 4, "furthest": 8, "finished": False, "ask": None}
        await back.press("language", code="en")
        assert (back.you["language"], *back.numbers) == ("en", 4, 8)


async def test_a_change_that_could_not_be_written_is_told_to_nobody(tmp_path, made_night):
    from server.app import STORE

    async with running(tmp_path, made_night) as server:
        one = await server.reader("ear")
        told = len(one.told)
        server.app[STORE].db.execute("PRAGMA query_only = ON")
        for t, what in (("pause", {}), ("ask", {}), ("typed", {"q": 1, "text": "Who?"}), ("restart", {"way": "eye"})):
            assert (await one.press(t, **what))["t"] == "sorry"
        assert [message["t"] for message in one.told[told:] if message["t"] != "reader"] == ["sorry"] * 4
        assert one.you["place"] == "reading" and server.calls.done == [] and server.written.taken == []
        server.app[STORE].db.execute("PRAGMA query_only = OFF")
        assert (await one.press("pause"))["t"] == "ok"


# New people


async def test_too_many_new_people_from_one_address_are_told_which_it_is(tmp_path, made_night):
    async with running(tmp_path, made_night, people_a_minute=2, people_a_day=50) as server:
        one = await server.reader()
        await server.reader()
        late = await server.alone()
        await late.hello()
        answer = await late.press("begin", code="en", way="ear")
        assert (answer["t"], answer["why"]) == ("sorry", "people") and late.secret is None
        assert (await one.press("pause"))["t"] == "ok", "who is somebody already may do everything"
        guest = await server.guest()
        assert guest.state["you"], "a club has its own number"
    async with running(tmp_path, made_night, club=(server.link, server.key), people_a_day=2) as again:
        late = await again.alone()
        await late.hello()
        assert (await late.press("begin", code="en", way="ear"))["why"] == "people_today", "counted in the store"


@pytest.mark.parametrize(("behind_a_proxy", "answers"), [(True, ["ok", "ok", "sorry"]), (False, ["ok", "sorry", "sorry"])])
async def test_the_header_counts_only_behind_a_proxy(tmp_path, made_night, caplog, behind_a_proxy, answers):
    async with running(tmp_path, made_night, people_a_minute=1, behind_a_proxy=behind_a_proxy) as server:
        found = []
        for address in ("198.51.100.7", "9.9.9.9, 203.0.113.5", "198.51.100.7"):
            page = await server.alone(headers={"X-Forwarded-For": address})
            await page.hello()
            found.append((await page.press("begin", code="en", way="ear"))["t"])
        assert found == answers
    assert ("--behind-a-proxy" in caplog.text) is not behind_a_proxy
    marks = server.stored("SELECT mark FROM addresses")
    assert len(marks) == (2 if behind_a_proxy else 1) and "198.51" not in str(marks) + caplog.text


async def test_when_the_day_turns_an_open_page_has_a_new_mark_and_is_told_that_it_may_talk_again(tmp_path, made_night):
    class Turned:
        by = 0

        def __call__(self):
            return time.time() + self.by

    clock, soon = Turned(), Times(look_again=0.05)
    async with running(tmp_path, made_night, times=soon, clock=clock, minutes_a_person=0) as server:
        one = await server.reader()
        assert one.state["over"] == "talk"
        (before,) = server.stored("SELECT mark FROM seen WHERE person = ?", one.number)[0]
        clock.by = 24 * 3600
        async with asyncio.timeout(2):
            while (mark := server.stored("SELECT mark FROM seen WHERE person = ?", one.number)[0][0]) in (None, before):
                await asyncio.sleep(0.02)
        assert server.stored("SELECT day FROM day_key") == [(day_of(clock()),)] and len(mark) == len(before)
        assert server.stored("SELECT at FROM seen WHERE person = ?", one.number)[0][0] > time.time() + 23 * 3600


async def test_a_store_with_thousands_of_people_starts_at_once_and_asks_for_no_room(tmp_path, made_night):
    from tests.server_web import StandInCalls

    class Asked(StandInCalls):
        rooms = None

        async def crowd(self, rooms):
            self.rooms = set(rooms)
            return {}

    store = Store(tmp_path / "club.db")
    club = store.make_club("Sunanda", "Readers", None, FIRST, 0.0)
    with store.change():
        for _ in range(2000):
            store.set_seen(store.add_reader("en", "ear", "reading", FIRST, "a-page", 0.0), 0.0)
    store.close()
    async with running(tmp_path, made_night, times=Times(look_again=0.05), calls=Asked(), club=club) as server:
        one = await server.reader()
        await one.press("ask")
        async with asyncio.timeout(2):
            while not server.calls.rooms or len(server.calls.rooms) != 3:
                await asyncio.sleep(0.01)
        assert sorted(name.rpartition("-own-")[2] for name in server.calls.rooms)[:2] == ["1", str(one.number)], "the club's two, and hers"
