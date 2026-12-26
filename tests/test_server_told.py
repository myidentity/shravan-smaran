"""What each page is told of the others, and what it is never told."""

import time

import pytest

from server.settings import club_room
from tests.made_night import FIRST
from tests.server_club import CLUB, INVITER
from tests.made_written import MadeWritten
from tests.server_web import running
from worker.spending import Whose

SHOWN = {"id", "name", "language", "colour", "inviter", "place", "line"}


async def test_a_stranger_learns_only_whose_club_it_is(tmp_path, made_night):
    async with running(tmp_path, made_night) as server:
        await server.inviter()
        await server.guest(name="Asha")
        stranger = await server.browser()
        await stranger.hello()
        state = stranger.state
        assert state["club"]["name"] == CLUB and state["club"]["inviter"]["name"] == INVITER
        assert set(state["club"]["inviter"]) == {"id", "name", "colour"}
        assert (state["you"], state["people"], state["count"], state["inside"]) == (None, [], None, True)
        assert "Asha" not in str(stranger.told) and "line" not in str(stranger.told)


async def test_the_door_shows_nobody_but_says_whether_somebody_is_inside(tmp_path, made_night):
    async with running(tmp_path, made_night) as server:
        one = await server.guest(name="Asha")
        assert one.state["inside"] is False
        two = await server.guest(name="Ravi")
        await two.press("leave")
        assert (two.state["people"], two.state["inside"]) == ([], True)
        await one.press("start")
        assert await two.heard_since(len(two.told)) == []
        await one.until_place("reading")
        await two.until(lambda state: not state["inside"])
        assert two.state["people"] == []


async def test_a_question_shows_to_the_others_as_a_pause_and_as_nothing_else(tmp_path, made_night):
    async with running(tmp_path, made_night) as server:
        one, two = await server.guest(name="Asha"), await server.guest(name="Ravi")
        await one.press("start")
        await two.until_place("reading")
        told = len(two.told)
        await one.press("ask", line=6)
        assert one.state["you"]["place"] == "asking"
        assert one.state["you"]["ask"] == server.stored("SELECT number FROM asks ORDER BY id DESC LIMIT 1")[0][0]
        heard = await two.heard_since(told)
        assert [message["people"][0]["place"] for message in heard] == ["paused"]
        assert set(heard[0]["people"][0]) == SHOWN
        await one.press("pause")
        await one.press("ask")
        assert await two.heard_since(told + 2) == []  # not even that something happened
        assert one.state["you"]["ask"] == server.stored("SELECT number FROM asks ORDER BY id DESC LIMIT 1")[0][0]
        await one.press("go_on")
        assert one.state["you"]["ask"] is None
        assert "asking" not in str(two.told)


async def test_everybody_is_told_in_which_language_the_others_read(tmp_path, made_night):
    async with running(tmp_path, made_night) as server:
        one = await server.inviter("kn")
        two = await server.guest(name="Ravi")
        assert [person["language"] for person in two.state["people"]] == ["kn"]
        await one.until(lambda state: [person["language"] for person in state["people"]] == ["en"])


async def test_you_are_told_everything_about_yourself(tmp_path, made_night):
    async with running(tmp_path, made_night) as server:
        inviter = await server.inviter("kn")
        assert inviter.state["you"] == {
            "id": 1, "name": INVITER, "language": "kn", "colour": 0, "inviter": True, "place": "room", "line": FIRST, "ask": None,
            "in_book": False,
        }
        assert inviter.state["languages"] == {"ready": ["en", "kn"], "not_yet": ["mr", "hi", "ta", "te", "bn", "gu"]}


async def test_no_club_hears_of_another(tmp_path, made_night):
    from server.store import Store

    async with running(tmp_path, made_night) as server:
        store = Store(server.db_path)
        other_link, _ = store.make_club("Farida", "The other club", None, made_night.first, 0.0)
        store.close()
        here = await server.guest(name="Asha")
        there = await server.browser()
        there.link = other_link
        told = len(here.told)
        await there.come(name="Ravi")
        await there.press("start")
        assert await here.heard_since(told) == []
        assert there.state["people"] == [] and there.state["inside"] is False
        assert "Asha" not in str(there.told)
        there.link, there.secret = server.link, there.secret
        told = len(there.told)
        await there.hello()
        assert [message["t"] for message in there.told[told:]] == ["left", "sorry"], "somebody, but not of this club: no page that was never in it sends such a secret"


async def test_as_the_hour_comes_they_meet_and_after_three_hours_no_day_is_set(tmp_path, made_night):
    now = [time.time()]
    async with running(tmp_path, made_night, hour=now[0] + 60, clock=lambda: now[0]) as server:
        one = await server.guest()
        hour = one.state["club"]["hour"]
        assert hour["left_ms"] == 60_000 and hour["meeting"] is False and one.state["club"]["kind"] == "together"
        now[0] += 60
        await one.press("leave")
        assert one.state["club"]["hour"]["meeting"] is True and one.state["club"]["hour"]["left_ms"] == 3 * 60 * 60 * 1000
        now[0] += 3 * 60 * 60
        await one.press("come_in")
        assert one.state["club"]["hour"] is None


async def test_a_guest_without_a_name_is_told_without_one(tmp_path, made_night):
    async with running(tmp_path, made_night) as server:
        one = await server.guest(name="\u200d")
        two = await server.guest()
        assert two.state["people"] == [
            {"id": one.id, "name": "", "language": "en", "colour": 1, "inviter": False, "place": "room", "line": FIRST}
        ]


async def test_the_inviters_address_makes_any_browser_the_inviter(tmp_path, made_night):
    async with running(tmp_path, made_night) as server:
        inviter = await server.inviter()
        assert inviter.state["you"]["inviter"] is True
        again = await server.browser(like=inviter)
        await again.hello()  # the plain address, with the secret the browser was given
        assert again.state["you"]["inviter"] is True
        guest = await server.guest()
        turned = await server.browser(like=guest)
        await turned.hello(inviter=server.key)
        assert turned.state["you"]["inviter"] is True and turned.secret != guest.secret
        assert server.stored("SELECT count(*) FROM browsers WHERE person = 1") == [(2,)]


async def test_a_living_key_brings_a_secret_before_anything_else_and_a_dead_one_none(tmp_path, made_night):
    """By this a page knows, before anybody has a language, whether its key still opens something (`page/js/club.js`, `isInviter`)."""
    async with running(tmp_path, made_night) as server:
        for key, kinds in ((server.key, ["who", "state", "ok"]), ("a-key-that-opens-nothing", ["state", "ok"])):
            browser = await server.browser()
            await browser.hello(inviter=key)
            assert [message["t"] for message in browser.told] == kinds and browser.state["you"] is None


async def test_the_numbers_of_her_presses_tell_nothing_of_what_others_asked(tmp_path, made_night):
    async with running(tmp_path, made_night) as server:
        one, two = await server.guest(), await server.guest()
        await one.press("start")
        for page in (one, two):
            await page.until_place("reading")
        await two.press("ask")
        first = two.state["you"]["ask"]
        for _ in range(3):
            await one.press("ask")
        await two.press("ask")
        second = two.state["you"]["ask"]
        rows = [number for (number,) in server.stored("SELECT id FROM asks WHERE person = ? ORDER BY id", two.id)]
        assert rows == [1, 5], "the store counts them, and tells nobody"
        assert first not in range(1000) and second not in range(1000) and abs(second - first) > 1000
        assert max(first, second) < 2**48, "a page can hold it"


async def test_all_is_said_only_when_everybody_who_has_a_place_is_in_the_room(tmp_path, made_night):
    async with running(tmp_path, made_night) as server:
        one, two = await server.guest(name="Asha"), await server.guest(name="Ravi")
        assert not one.state["all_here"], "who asked them has not come"
        rajesh = await server.inviter()
        await rajesh.press("come_in")
        await one.until(lambda state: state["all_here"])
        await two.press("leave")
        await one.until(lambda state: not state["all_here"])
        assert not two.state["all_here"], "nobody is told at the door"


async def test_a_page_promises_that_svaram_speaks_up_only_where_it_does(tmp_path, made_night):
    async with running(tmp_path, made_night, only_when_asked_in="kn") as server:
        english, kannada = await server.guest(name="Asha"), await server.guest(name="Ravi", language="kn")
        stranger = await server.browser()
        await stranger.hello()
        assert (english.state["speaks_up"], kannada.state["speaks_up"], stranger.state["speaks_up"]) == (True, False, False)


@pytest.mark.parametrize("over", ["talk", "all"])
async def test_a_page_is_told_when_svarams_rupees_for_the_club_or_the_day_are_used_up(tmp_path, made_night, over):
    asked = []

    class Asked(MadeWritten):
        def over(self, whose):
            asked.append(whose)
            return self.used_up

    async with running(tmp_path, made_night, written=Asked()) as server:
        guest = await server.guest(name="Asha")
        assert guest.state["svaram_spent"] is False
        room = asked[-1].room
        assert asked[-1] == Whose(room, None, room) and room == club_room(server.link), "the sum of the club's talk, as the worker counts it there"
        server.written.used_up = over
        await guest.press("leave")
        assert guest.state["svaram_spent"] is True
