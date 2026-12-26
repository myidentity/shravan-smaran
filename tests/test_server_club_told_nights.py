"""Which night a club is in, as each of its pages is told: `night`, `you.line` and the lines of `people` in `state`. Nobody who has not finished Night One is told that anybody
stands in Night Two. Lines are written out: Night One is read from 4 to 13, Night Two from 14 to 21."""

import json
import sqlite3

import pytest

from server.state import state_for
from tests.made_night import CALLED, LINES_OF_TWO
from tests.server_club import MadeClub
from tests.server_web import running
from tests.test_server_club_nights import IN_TWO, LAST, NOBODY_YET, TWO_ENDS, at_home, came

ONE, TWO = {"number": 1, "called": None, "waits": False}, {"number": 2, "called": "The lamp on the hill", "waits": False}
WAITS = {**ONE, "waits": True}
NO_TALK = {"discussion": None, "may_discuss": False, "over": None}


@pytest.fixture
def made(tmp_path, made_night):
    return MadeClub(tmp_path / "club.db", made_night)


def told(made, who, talk=NO_TALK):
    club = made.club
    return state_for(club, made.store.people(club.id), who, set(), {}, None, None, talk, False, {}, (), False, made.clock(), made.night)


def lines(made, who):
    return {one["name"]: (one["place"], one["line"]) for one in told(made, who)["people"]}


# The night of the room


@pytest.mark.parametrize(
    ("hers", "theirs", "night", "line"),
    [
        (NOBODY_YET, NOBODY_YET, ONE, 4),
        (NOBODY_YET, IN_TWO, ONE, 4),
        (9, TWO_ENDS, ONE, 9),
        (LAST, LAST, TWO, 14),
        (LAST, NOBODY_YET, WAITS, 13),
        ((4, LAST), 9, WAITS, 4),
        ((14, LAST), 9, WAITS, 4),
        (IN_TWO, 9, WAITS, 4),
        ((6, IN_TWO), 9, WAITS, 6),
        (IN_TWO, LAST, TWO, 17),
        ((6, IN_TWO), LAST, TWO, 17),
        (TWO_ENDS, LAST, TWO, 21),
        ((6, TWO_ENDS), LAST, TWO, 14),
        ((14, TWO_ENDS), (14, TWO_ENDS), TWO, 14),
    ],
)
def test_the_room_is_in_the_first_night_that_somebody_there_has_not_finished(made, hers, theirs, night, line):
    her, _ = came(made, hers, theirs)
    state = told(made, her)
    assert (state["night"], state["you"]["line"]) == (night, line)


def test_what_the_part_is_called_is_said_in_the_readers_language(made):
    her, other = made.guest("kn"), made.guest("en")
    for who in (her, other):
        at_home(made, who, LAST, LAST)
    assert told(made, her)["night"] == {**TWO, "called": "ಗುಡ್ಡದ ದೀಪ"} and told(made, other)["night"] == TWO


def test_it_follows_whoever_comes_and_goes_also_while_the_count_runs(made):
    her, _ = came(made, LAST, LAST)
    assert told(made, her)["night"] == TWO
    made.moves.start(her)
    (new,) = came(made, NOBODY_YET)
    state = told(made, her)
    assert state["night"] == WAITS and state["count"] and told(made, new)["night"] == ONE
    made.moves.leave(new)
    assert told(made, her)["night"] == TWO


def test_whoever_is_in_the_middle_of_the_book_goes_on_in_the_night_of_her_line(made):
    """In the room, after "Stop and talk"."""
    her, new = came(made, IN_TWO, NOBODY_YET)
    with made.store.change():
        made.store.set_begun(her)
    state = told(made, her)
    assert (state["night"], state["you"]["line"], state["you"]["in_book"]) == (TWO, 17, True)
    assert told(made, new)["night"] == ONE


def test_with_the_book_it_is_the_night_of_her_line_and_at_the_door_there_is_none(made):
    her, new = came(made, IN_TWO, NOBODY_YET)
    made.read()
    assert (told(made, her)["night"], told(made, her)["you"]["line"]) == (ONE, 4), "nobody waits any more"
    made.moves.at(her, LAST)
    made.moves.ended(her)
    assert (told(made, her)["night"], told(made, her)["you"]["line"]) == (ONE, 13)
    made.moves.leave(her)
    assert (told(made, her)["night"], told(made, her)["you"]["line"]) == (None, 17), "as on the club's page: in the night she has come to"
    made.moves.leave(new)
    assert (told(made, new)["night"], told(made, new)["you"]["line"]) == (None, 4)


@pytest.mark.parametrize(("place", "line"), [(NOBODY_YET, 4), (9, 9), (LAST, 13), ((4, LAST), 4), ((14, LAST), 4), (IN_TWO, 17), ((6, IN_TWO), 17), (TWO_ENDS, 21), ((6, TWO_ENDS), 14)])
def test_her_place_at_the_door_is_in_the_night_that_she_has_come_to(made, place, line):
    (her,) = came(made, place)
    made.moves.leave(her)
    assert told(made, her)["you"]["line"] == line


@pytest.mark.parametrize("places", [(LAST, LAST), (LAST, NOBODY_YET)])
def test_where_night_two_is_not_here_nobody_waits_and_it_is_night_one(tmp_path, one_night, places):
    made = MadeClub(tmp_path / "one.db", one_night)
    her, _ = came(made, *places)
    assert told(made, her)["night"] == ONE and told(made, her)["you"]["line"] == 13


# Where the others are


def three_in_night_two_and_somebody_new(made):
    """Meera reads it, Nikhil has stopped in it, Farida is at its end. Ravi has come into the room, and has heard nothing yet."""
    there = [made.guest(name=name) for name in ("Meera", "Nikhil", "Farida")]
    for who in there:
        at_home(made, who, LAST, LAST)
    made.read()
    made.moves.at(there[0], 16)
    made.moves.pause(there[1], 15)
    made.moves.at(there[2], TWO_ENDS)
    made.moves.ended(there[2])
    return (*there, made.guest(name="Ravi"))


def test_to_who_has_not_finished_night_one_nobody_stands_behind_its_end(made):
    meera, _, _, ravi = three_in_night_two_and_somebody_new(made)
    assert lines(made, ravi) == {"Meera": ("reading", 13), "Nikhil": ("paused", 13), "Farida": ("ended", 13)}, "that they are with the book is told in the room"
    made.read()
    made.moves.at(ravi, 6)
    assert set(lines(made, ravi).values()) == {("ended", 13)}, "beside the book they are where somebody is who has reached Milestone One"
    assert lines(made, meera) == {"Nikhil": ("paused", 15), "Farida": ("ended", 21), "Ravi": ("reading", 14)}, "and he is at the first line of hers"


def test_how_far_a_talk_goes_is_told_to_nobody_further_than_they_may_open(made):
    """Those in Night Two talk, and Ravi, who reads Night One, is invited."""
    meera, nikhil, farida, ravi = three_in_night_two_and_somebody_new(made)
    made.read()
    talk = {**NO_TALK, "discussion": {"number": 7, "line": 16, "by": meera, "open_ms": 0, "invited_ms": 30_000}}
    assert told(made, ravi, talk)["discussion"] == {**talk["discussion"], "line": 13}
    assert [told(made, who, talk)["discussion"]["line"] for who in (meera, nikhil, farida)] == [16, 16, 16]
    at_home(made, ravi, LAST, LAST)
    assert told(made, ravi, talk)["discussion"]["line"] == 16


async def test_no_page_of_somebody_in_night_one_is_told_a_word_a_line_or_the_number_of_night_two(tmp_path, made_night):
    """The whole server. Meera has finished Night One at home, and reads Night Two with the club; Ravi comes, stands in the room, reads Night One and is invited to a talk."""
    async with running(tmp_path, made_night) as server:
        meera, asha = await server.guest(name="Meera"), await server.guest(name="Asha")
        with sqlite3.connect(server.db_path) as db:
            db.execute("UPDATE people SET line = 13, furthest = 13 WHERE name IN ('Meera', 'Asha')")
        await meera.press("start")
        for page in (meera, asha):
            await page.until_place("reading")
            assert page.state["night"] == TWO and page.state["you"]["line"] == 14
        await meera.send(t="at", line=16)
        ravi = await server.guest(name="Ravi", language="kn")
        assert ravi.state["night"] == ONE and [one["place"] for one in ravi.state["people"]] == ["reading", "reading"]
        await ravi.press("start")
        await ravi.until_place("reading")
        await ravi.send(t="at", line=6)
        await meera.send(t="at", line=IN_TWO)
        for page in (meera, asha):
            assert (await page.press("discuss"))["t"] == "ok"
        await ravi.until(lambda state: state["discussion"])
        for line in (14, IN_TWO, TWO_ENDS):
            await ravi.send(t="at", line=line)
        assert (await ravi.press("ended"))["t"] == "sorry"
        await ravi.heard_since(0)
        assert ravi.state["you"]["line"] == 6
        await meera.until(lambda state: state["discussion"]["line"] == 14)  # Asha has heard one line of it
        assert (await ravi.press("join"))["t"] == "ok"
        await meera.until(lambda state: state["discussion"]["line"] == 6)
        states = [message for message in ravi.told if message["t"] == "state" and message["you"]]
        everything = json.dumps(states, ensure_ascii=False)
        assert len(states) > 5 and not [word for word in (*CALLED.values(), *LINES_OF_TWO["en"].values()) if word in everything]
        assert {state["night"]["number"] for state in states if state["night"]} == {1}
        told_lines = [line for state in states for line in (state["you"]["line"], *(one["line"] for one in state["people"]), (state["discussion"] or {"line": 0})["line"])]
        assert max(told_lines) == LAST


async def test_at_an_open_evening_there_is_no_night_to_tell_and_it_reads_the_end_of_night_one(tmp_path, made_night):
    """Its visitor has finished Night One, as far as its talk goes: that opens nothing."""
    async with running(tmp_path, made_night) as server:
        page = await server.browser()
        assert (await page.press("hello", evening=True, page="evening", fresh=True))["t"] == "ok"
        assert (await page.press("join_now", code="en"))["t"] == "ok"
        begins = page.state["you"]["line"]
        await page.until_place("reading")
        assert page.state["night"] is None and page.state["you"]["line"] == begins and 4 <= begins <= LAST
        assert {one["line"] for one in page.state["people"]} == {begins}
        await page.send(t="at", line=14)
        await page.send(t="at", line=LAST)
        assert (await page.press("ended"))["t"] == "ok"
        assert page.state["discussion"]["line"] == LAST and page.state["night"] is None
