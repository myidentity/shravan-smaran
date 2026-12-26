"""The club's page as the server tells it: who belongs to the club, who is here, how far each has come, and the next day, which only she sets who started it."""

import pytest

from tests.made_night import FIRST, LAST
from tests.server_cards import moment
from tests.server_club import Clock
from tests.server_club_page import INVITER, at_the_door
from tests.server_web import QUICK

A_FRIDAY = moment("2027-01-15T20:30")


async def test_everybody_of_the_club_with_how_far_they_have_come(tmp_path, made_night):
    async with at_the_door(tmp_path, made_night) as club:
        her = await club.somebody("Meera", furthest=8)
        for name, furthest in (("Ravi", LAST), ("Asha", 10), ("Nikhil", 5), ("Leela", 9), ("Dev", None)):
            await club.somebody(name, furthest=furthest)
        others = await club.others(her)
        assert {name: one["far"] for name, one in others.items()} == {
            INVITER: "not_begun", "Ravi": "finished", "Asha": "ahead", "Nikhil": "behind", "Leela": "beside", "Dev": "not_begun",
        }  # fmt: skip
        assert {name for name, one in others.items() if one["in"]} == {"Ravi", "Asha", "Nikhil", "Leela", "Dev"}, "Sunanda has not opened it yet"
        assert [one["line"] for one in others.values()] == [FIRST, LAST, 10, 5, 9, FIRST]
        assert set(others["Ravi"]) == {"id", "name", "colour", "inviter", "in", "here", "far", "night", "line"}


@pytest.mark.parametrize(("furthest", "mine"), [(None, "not_begun"), (FIRST, "begun"), (LAST - 1, "begun"), (LAST, "finished")])
async def test_and_the_reader_herself(tmp_path, made_night, furthest, mine):
    async with at_the_door(tmp_path, made_night) as club:
        assert (await club.told(await club.somebody("Meera", furthest=furthest)))["mine"] == mine


async def test_who_has_not_begun_is_behind_whoever_has(tmp_path, made_night):
    async with at_the_door(tmp_path, made_night) as club:
        her, _ = await club.somebody("Meera"), await club.somebody("Ravi", furthest=FIRST)
        assert (await club.others(her))["Ravi"]["far"] == "ahead", "one line is no distance, but a beginning is"


async def test_it_is_told_at_the_door_only_and_to_nobody_who_is_nobody_here(tmp_path, made_night):
    async with at_the_door(tmp_path, made_night) as club:
        her, stranger = await club.somebody("Meera"), await club.server.browser()
        await stranger.hello()
        assert stranger.state["page"] is None and stranger.state["you"] is None
        await her.press("come_in")
        assert her.state["page"] is None


async def test_who_has_only_looked_at_the_door_is_nobody_of_the_club(tmp_path, made_night):
    async with at_the_door(tmp_path, made_night) as club:
        her, looks = await club.somebody("Meera"), await club.server.browser()
        await looks.hello()
        await looks.press("language", code="en")
        assert set(await club.others(her)) == {INVITER}


async def test_a_name_that_waits_is_there_and_nobody_has_it_yet(tmp_path, made_night):
    async with at_the_door(tmp_path, made_night) as club:
        her = await club.somebody("Meera")
        club.store.write("INSERT INTO people (club, name, colour, line, furthest, named) VALUES (1, 'Anu', 5, ?, ?, 1)", FIRST, FIRST - 1)
        waits = (await club.others(her))["Anu"]
        assert (waits["in"], waits["here"], waits["far"], waits["colour"]) == (False, False, "not_begun", 5)


async def test_who_is_here_is_in_the_room_or_with_the_book_of_the_club(tmp_path, made_night):
    async with at_the_door(tmp_path, made_night) as club:
        her, at_the_door_too, in_the_room = await club.somebody("Meera"), await club.somebody("Asha"), await club.somebody("Ravi", "room")
        others = await club.others(her)
        assert [others[name]["here"] for name in ("Ravi", "Asha", INVITER)] == [True, False, False]
        await in_the_room.press("start")
        await in_the_room.until_place("reading")
        assert (await club.others(her))["Ravi"]["here"]
        await in_the_room.press("leave")
        assert not (await club.others(her))["Ravi"]["here"] and at_the_door_too.state["you"]["place"] == "door"


async def test_who_is_gone_is_not_here_though_their_book_waits(tmp_path, made_night):
    async with at_the_door(tmp_path, made_night, times=QUICK) as club:
        her, other = await club.somebody("Meera"), await club.somebody("Ravi", "room")
        await other.press("start")
        await other.until_place("reading")
        await other.socket.close()
        assert (await club.others(her))["Ravi"]["here"]
        await her.until(lambda state: not _of(state, "Ravi")["here"])
        assert club.store.person(other.id).place == "reading"


async def test_how_far_is_true_also_of_somebody_who_reads_at_her_own_address_right_now(tmp_path, made_night):
    """And it is told at once, by the furthest line, not by the one she reads again."""
    async with at_the_door(tmp_path, made_night) as club:
        her, other = await club.somebody("Meera", furthest=7), await club.somebody("Ravi", furthest=5)
        assert (await club.others(her))["Ravi"]["far"] == "behind"
        own = await club.server.alone()
        await own.hello(secret=other.secret)
        await own.press("go_on", way="eye")
        await own.view(5, 11)
        await own.press("here")
        ravi = _of(await her.until(lambda state: _of(state, "Ravi")["far"] == "ahead"), "Ravi")
        assert ravi["line"] == 11 and not ravi["here"], "with her own book she is not here"
        await own.press("leave")
        await own.press("restart", way="ear")
        ravi = (await club.others(her))["Ravi"]
        assert ravi["far"] == "ahead" and not ravi["here"], "nor when it is read to him there"
        back = await club.server.browser(like=other)
        await back.hello()
        assert (await club.others(her))["Ravi"]["far"] == "ahead", "nor does it go back when she comes to the club again"


async def test_who_goes_from_the_clubs_page_to_her_own_book_is_not_here_even_if_she_is_taken_for_somebody_with_a_page(tmp_path, made_night):
    """The way of "And then?" where they read apart. That her page is on the other road is held by the server's list of pages and by her row, each by itself."""
    async with at_the_door(tmp_path, made_night) as club:
        her, other = await club.somebody("Meera", furthest=7), await club.somebody("Ravi", furthest=5)
        await other.socket.close()
        own = await club.server.alone()
        await own.hello(secret=other.secret)
        assert (await own.press("go_on", way="ear"))["t"] == "ok" and club.store.person(other.id).place == "reading"
        assert not (await club.others(her))["Ravi"]["here"] and other.id not in club.live.have_a_page()
        people = club.store.people(1)
        told = club.live.club_page.shown(club.store.club(1), people, club.store.person(her.id), {one.id for one in people})
        assert not next(one for one in told["people"] if one["name"] == "Ravi")["here"]


def _of(state, name):
    """What the page is told of this one."""
    return next(one for one in state["page"]["people"] if one["name"] == name)


# The next day


async def test_who_started_the_club_sets_the_next_day_and_everybody_is_told(tmp_path, made_night):
    async with at_the_door(tmp_path, made_night, clock=Clock(A_FRIDAY)) as club:
        her, guest, inside = await club.who_started_it(), await club.somebody("Meera"), await club.somebody("Ravi", "room")
        assert (await her.press("set_hour", days=2, half_hour=40))["t"] == "ok"
        for page in (her, guest, inside):
            await page.heard_since(0)
            assert {"days": 2, "weekday": 6, "of_day": 20, "minute": 0, "meeting": False}.items() <= page.state["club"]["hour"].items()
        assert (await her.press("set_hour"))["t"] == "ok"
        await guest.until(lambda state: state["club"]["hour"] is None)


@pytest.mark.parametrize("what", [{"days": 0, "half_hour": 41}, {"days": 7, "half_hour": 40}, {"days": 1}, {"half_hour": 40}, {"days": 1, "half_hour": "40"}])
async def test_an_hour_that_is_over_or_none_changes_nothing(tmp_path, made_night, what):
    async with at_the_door(tmp_path, made_night, clock=Clock(A_FRIDAY)) as club:
        her = await club.who_started_it()
        await her.press("set_hour", days=1, half_hour=40)
        assert (await her.press("set_hour", **what))["t"] == "sorry"
        assert her.state["club"]["hour"]["days"] == 1


async def test_nobody_else_sets_it_and_not_from_the_room(tmp_path, made_night):
    async with at_the_door(tmp_path, made_night) as club:
        her, guest, stranger = await club.who_started_it(), await club.somebody("Meera"), await club.server.browser()
        await stranger.hello()
        await her.press("come_in")
        for page in (her, guest, stranger):
            assert (await page.press("set_hour", days=1, half_hour=40))["t"] == "sorry"
        assert club.store.club(1).hour is None


async def test_at_midnight_tomorrow_becomes_today_on_a_page_that_stays_open_and_after_three_hours_there_is_no_day(tmp_path, made_night):
    clock = Clock(moment("2027-01-15T23:59"))
    async with at_the_door(tmp_path, made_night, clock=clock) as club:
        guest = await club.somebody("Meera")
        club.store.set_hour(1, moment("2027-01-16T20:00"))
        told = await _hour_at(club, guest, clock, "2027-01-15T23:59:50")
        assert (told["days"], told["meeting"]) == (1, False)
        assert (await _hour_at(club, guest, clock, "2027-01-16T00:00:10"))["days"] == 0
        assert (await _hour_at(club, guest, clock, "2027-01-16T20:00:01"))["meeting"]
        assert await _hour_at(club, guest, clock, "2027-01-16T23:00:01") is None


async def _hour_at(club, page, clock, when):
    """What the page has been told once the server has looked, as it does about once a minute, at this moment. Nobody presses anything."""
    clock.now = moment(when)
    club.live._calls_were_looked_at()
    await page.heard_since(0)
    return page.state["club"]["hour"]
