"""A club and the two nights: whoever stands in Night Two at home comes into a club that stands in Night One. No line of Night Two is read there, told there or taken there, whoever
is in it. Lines are written out: Night One is read from 4 to 13, Night Two from 14 to 21."""

import json

import pytest

from server.moves import Refused
from tests.server_club import MadeClub
from tests.server_web import running

LAST, IN_TWO, TWO_ENDS = 13, 17, 21


@pytest.fixture
def made(tmp_path, made_night):
    return MadeClub(tmp_path / "club.db", made_night)


def at_home(made, who, line, furthest):
    """She has read so far in her own book, and comes back to the club's room."""
    with made.store.change():
        made.store.set_numbers(who, line, furthest)


def refused(move, *what):
    with pytest.raises(Refused):
        move(*what)


@pytest.mark.parametrize(("line", "furthest"), [(IN_TWO, IN_TWO), (TWO_ENDS, TWO_ENDS), (14, LAST), (6, IN_TWO)])
@pytest.mark.parametrize("somebody_new", [True, False])
def test_the_club_begins_at_night_ones_first_line_whoever_is_there(made, line, furthest, somebody_new):
    her = made.guest(name="Meera")
    other = made.guest(name="Ravi")
    at_home(made, her, line, furthest)
    if not somebody_new:
        at_home(made, other, line, furthest)
    assert set(made.read()) == {her, other}
    assert made.person(her).line == made.person(other).line == 4 and made.person(her).furthest == furthest, "what she has read at home stays hers"


def test_with_somebody_in_the_middle_of_night_one_it_begins_there_and_nowhere_in_night_two(made):
    her, other = made.guest(name="Meera"), made.guest(name="Ravi")
    at_home(made, her, IN_TWO, IN_TWO)
    at_home(made, other, 9, 9)
    made.read()
    assert made.person(her).line == made.person(other).line == 9


def test_no_line_of_night_two_is_taken_in_the_clubs_reading_and_the_end_is_night_ones(made):
    her = made.guest(name="Meera")
    at_home(made, her, IN_TWO, IN_TWO)
    made.read()
    for line in (14, IN_TWO, TWO_ENDS):
        refused(made.moves.at, her, line)
    made.moves.pause(her, IN_TWO)
    assert made.person(her).line == 4
    made.moves.go_on(her)
    made.moves.at(her, LAST)
    made.moves.ended(her)
    assert made.person(her).place == "ended"
    made.moves.leave(her)
    assert (made.person(her).line, made.person(her).furthest) == (4, IN_TWO)


@pytest.mark.parametrize(("hers", "theirs", "goes_to"), [(IN_TWO, TWO_ENDS, LAST), (IN_TWO, 9, 9), (TWO_ENDS, LAST, LAST)])
def test_a_talk_goes_to_night_ones_last_line_at_most(made, hers, theirs, goes_to):
    her, other = made.guest(name="Meera"), made.guest(name="Ravi")
    at_home(made, her, 4, hers)
    at_home(made, other, 4, theirs)
    made.discuss(her)
    assert made.moves.discussions.open_of(made.club.id).line == goes_to


def test_whoever_begins_a_talk_alone_goes_to_night_ones_last_line_too(made):
    """Before anybody else is there it goes as far as she has come."""
    her = made.guest(name="Meera")
    at_home(made, her, 4, IN_TWO)
    with made.store.change():
        made.moves.discussions.begin(made.person(her))
    assert made.moves.discussions.open_of(made.club.id).line == LAST


async def test_no_page_of_the_club_is_told_a_line_of_night_two(tmp_path, made_night):
    """She has read at home to line 17: her own row and hers on the others' pages, at the door, in the room, while it is read and in the talk."""
    async with running(tmp_path, made_night) as server:
        her, other = await server.guest(name="Meera"), await server.guest(name="Ravi")
        own = await server.alone()
        await own.hello(secret=her.secret)
        assert (await own.press("go_on", way="eye"))["t"] == "ok"
        assert (await own.press("read_far", first=4, last=LAST))["t"] == "ok"
        assert (await own.press("go_on", way="eye", night=2))["t"] == "ok"
        assert (await own.press("read_far", first=14, last=IN_TWO))["t"] == "ok"
        back = await server.browser()
        await back.hello(secret=her.secret)
        assert back.state["you"]["line"] <= LAST and back.state["page"]["mine"] == "finished"
        await back.press("come_in")
        await other.until(lambda state: [one["name"] for one in state["people"]] == ["Meera"])
        assert other.state["people"][0]["line"] <= LAST and back.state["you"]["line"] <= LAST
        assert (await back.press("discuss"))["t"] == "ok"
        assert back.state["discussion"]["line"] <= LAST
        await back.send(t="at", line=IN_TWO)
        assert (await back.press("ask", line=IN_TWO))["t"] == "sorry"
        await other.heard_since(0)  # all that was on its way to that page too
        assert other.state["people"][0]["name"] == "Meera" and other.state["people"][0]["place"] == "room"
        states = [message for page in (back, other) for message in page.told if message["t"] == "state" and message["you"]]
        assert len(states) > 4 and "The lamp on the hill" not in json.dumps(states)
        assert max(line for state in states for line in (state["you"]["line"], *(one["line"] for one in state["people"]))) <= LAST


async def test_what_she_asks_in_the_clubs_reading_is_told_no_further_than_her_line_there(tmp_path, made_night):
    """Her furthest line is in Night Two; in the club she hears Night One once more, among those who have not."""
    made = MadeClub(tmp_path / "ask.db", made_night)
    her = made.guest(name="Meera")
    at_home(made, her, IN_TWO, IN_TWO)
    made.read()
    made.moves.ask(her, 8)
    assert made.store.newest_ask(her).line == 8


@pytest.mark.parametrize(("ended_at", "goes_back_to"), [(LAST, 4), (TWO_ENDS, 14)])
def test_from_a_nights_end_they_go_back_to_the_first_line_of_that_very_night(made, ended_at, goes_back_to):
    her = made.guest(name="Meera")
    with made.store.change():
        made.store.set_numbers(her, ended_at, TWO_ENDS)
        made.store.set_place(her, "ended")
    made.moves.leave(her)
    assert made.person(her).line == goes_back_to
