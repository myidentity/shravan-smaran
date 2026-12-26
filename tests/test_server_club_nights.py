"""A club and the two nights: it reads the first night that somebody in its room has not finished, and no line of a night is read, told or taken there by whoever has not finished
the one before it. Lines are written out: Night One is read from 4 to 13, Night Two from 14 to 21."""

import pytest

from server.moves import Refused
from tests.server_club import COUNT, MadeClub

LAST, TWO_BEGINS, IN_TWO, TWO_ENDS, NOBODY_YET = 13, 14, 17, 21, 3


@pytest.fixture
def made(tmp_path, made_night):
    return MadeClub(tmp_path / "club.db", made_night)


def at_home(made, who, line, furthest):
    """She has read so far in her own book, and comes back to the club's room."""
    with made.store.change():
        made.store.set_numbers(who, line, furthest)


def came(made, *places):
    """So many come into the room; each of `places` is a furthest line, or (line, furthest)."""
    guests = []
    for k, place in enumerate(places):
        guests.append(made.guest(name=f"Friend {k}"))
        if place != NOBODY_YET:
            at_home(made, guests[-1], *(place if isinstance(place, tuple) else (place, place)))
    return guests


def refused(move, *what):
    with pytest.raises(Refused):
        move(*what)


# At which line a club begins


@pytest.mark.parametrize(
    ("places", "begins"),
    [
        ((NOBODY_YET, NOBODY_YET), 4),
        ((IN_TWO, NOBODY_YET), 4),  # one of them is new: Night One for all
        ((TWO_ENDS, NOBODY_YET), 4),
        ((TWO_ENDS, 9), 9),  # and from where she stopped
        ((IN_TWO, 9), 9),
        (((6, IN_TWO), NOBODY_YET), 4),  # her line in Night One is of a second hearing, which is over
        ((LAST, 12), 12),
        ((LAST, LAST), 14),  # they have finished Night One together
        (((4, LAST), (4, LAST)), 14),
        (((14, LAST), (4, LAST)), 14),  # one of them has pressed "Begin" at home, and heard nothing yet
        ((IN_TWO, LAST), 17),  # who has not begun Night Two comes in where the other stands, as in Night One
        ((IN_TWO, 19), 17),
        (((6, IN_TWO), 19), 17),  # her place in Night Two is her furthest line, wherever she heard Night One once more
        ((IN_TWO, TWO_ENDS), 17),
        ((LAST, TWO_ENDS), 14),
        ((TWO_ENDS, TWO_ENDS), 14),  # all have finished all: the newest
        (((6, TWO_ENDS), (4, TWO_ENDS)), 14),
        ((TWO_ENDS,), 14),
        ((IN_TWO,), 17),
    ],
)
def test_it_reads_the_first_night_that_somebody_there_has_not_finished_from_who_is_least_far_in_it(made, places, begins):
    there = came(made, *places)
    before = [made.person(who).furthest for who in there]
    assert set(made.read()) == set(there)
    assert [made.person(who).line for who in there] == [begins] * len(there)
    assert [made.person(who).furthest for who in there] == [max(begins, furthest) for furthest in before], "what each has read at home stays theirs"


@pytest.mark.parametrize("places", [(LAST, LAST), (LAST,)])
def test_where_night_two_is_not_here_it_is_night_one_once_more(tmp_path, one_night, places):
    made = MadeClub(tmp_path / "one.db", one_night)
    there = came(made, *places)
    made.read()
    assert {made.person(who).line for who in there} == {4}


def test_whoever_comes_while_the_count_runs_and_has_not_finished_night_one_hears_it_with_all(made):
    her, other = came(made, LAST, LAST)
    made.moves.start(her)
    made.clock.now += COUNT - 1
    (new,) = came(made, NOBODY_YET)
    made.clock.now += 1
    assert set(made.moves.end_count(made.club.id)) == {her, other, new}
    assert [made.person(who).line for who in (her, other, new)] == [4, 4, 4]


def test_when_the_only_one_who_had_not_finished_it_goes_while_the_count_runs_it_is_night_two(made):
    her, other, new = came(made, LAST, LAST, NOBODY_YET)
    made.moves.start(new)
    made.clock.now += COUNT - 1
    made.moves.leave(new)
    made.clock.now += 1
    made.moves.end_count(made.club.id)
    assert [made.person(who).line for who in (her, other, new)] == [14, 14, 4] and made.person(new).furthest == NOBODY_YET


def test_who_stopped_in_the_middle_is_taken_along_into_the_night_of_the_room(made):
    """She talks after having stopped in Night Two; somebody new starts the book. And the other way round, out of a second hearing of Night One."""
    her, new = came(made, IN_TWO, NOBODY_YET)
    with made.store.change():
        made.store.set_begun(her)
    made.read()
    assert (made.person(her).line, made.person(her).furthest, made.person(new).line) == (4, IN_TWO, 4)
    for who in (her, new):
        made.moves.at(who, 12)
        made.moves.at(who, LAST)
        made.moves.ended(who)
        made.moves.come_in(who)
    made.read()
    assert (made.person(her).line, made.person(new).line) == (IN_TWO, IN_TWO)


def test_who_hears_a_night_once_more_counts_as_in_the_middle_of_it_when_they_begin_again(made):
    """They have heard all, and stop to talk in the newest: with nobody who is inside it for the first time."""
    there = came(made, TWO_ENDS, TWO_ENDS)
    made.read()
    for who, line in zip(there, (16, IN_TWO)):
        made.moves.at(who, line)
        made.moves.join(who)
    made.read()
    assert [made.person(who).line for who in there] == [16, 16]


# No line leads from one night into the other


def test_no_line_of_night_two_is_taken_in_a_reading_of_night_one_and_its_end_is_line_13(made):
    her, new = came(made, IN_TWO, NOBODY_YET)
    made.read()
    for who in (her, new):
        for line in (TWO_BEGINS, IN_TWO, TWO_ENDS):
            refused(made.moves.at, who, line)
        made.moves.pause(who, IN_TWO)
        assert made.person(who).line == 4
        made.moves.go_on(who)
        refused(made.moves.ended, who)
        made.moves.ask(who, TWO_BEGINS)
        assert made.store.newest_ask(who).line == 4
        made.moves.go_on(who)
        made.moves.at(who, LAST)
        refused(made.moves.at, who, TWO_BEGINS)
        made.moves.ended(who)
        assert made.person(who).place == "ended"
        made.moves.leave(who)
    assert (made.person(her).line, made.person(her).furthest) == (4, IN_TWO)
    assert (made.person(new).line, made.person(new).furthest) == (4, LAST)


def test_a_reading_of_night_two_goes_from_line_14_to_line_21_and_ends_there(made):
    her, other = came(made, LAST, LAST)
    made.read()
    refused(made.moves.at, her, LAST)
    refused(made.moves.ended, her)
    made.moves.at(her, 20)
    refused(made.moves.ended, her)
    refused(made.moves.at, her, 22)
    made.moves.at(her, TWO_ENDS)
    made.moves.ended(her)
    assert (made.person(her).place, made.person(her).line, made.person(her).furthest) == ("ended", TWO_ENDS, TWO_ENDS)
    made.moves.leave(her)
    assert (made.person(her).line, made.person(other).line) == (TWO_BEGINS, TWO_BEGINS)


@pytest.mark.parametrize("languages", [("en", "en"), ("en", "kn")])
def test_two_readings_of_two_nights_in_one_club_at_one_time(made, languages):
    her, new = made.guest(languages[0], "Meera"), None
    at_home(made, her, LAST, LAST)
    made.read()
    made.moves.at(her, 15)
    new = made.guest(languages[1], "Ravi")
    assert made.read() == [new], "whoever has the book is not taken out of it"
    for theirs, hers in ((5, 16), (12, IN_TWO), (LAST, 18)):
        made.moves.at(new, theirs)
        made.moves.at(her, hers)
        assert (made.person(new).line, made.person(her).line) == (theirs, hers)
    refused(made.moves.at, new, TWO_BEGINS)
    made.moves.ended(new)
    made.moves.pause(her)
    made.moves.go_on(her)
    assert (made.person(her).place, made.person(her).line, made.person(new).furthest) == ("reading", 18, LAST)


async def test_what_she_asks_in_the_clubs_reading_is_told_no_further_than_her_line_there(made):
    """Her furthest line is in Night Two; in the club she hears Night One once more, among those who have not."""
    her, _ = came(made, IN_TWO, NOBODY_YET)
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


# A talk goes over both nights by itself


@pytest.mark.parametrize(
    ("hers", "theirs", "goes_to"),
    [(IN_TWO, TWO_ENDS, 17), (IN_TWO, 9, 9), (TWO_ENDS, LAST, 13), (TWO_ENDS, TWO_ENDS, 21), (TWO_ENDS, NOBODY_YET, 3), (14, LAST, 13)],
)
def test_a_talk_goes_as_far_as_the_least_far_of_those_there(made, hers, theirs, goes_to):
    her, other = made.guest(name="Meera"), made.guest(name="Ravi")
    at_home(made, her, 4, hers)
    if theirs != NOBODY_YET:
        at_home(made, other, 4, theirs)
    made.discuss(her)
    assert made.moves.discussions.open_of(made.club.id).line == goes_to


def test_it_goes_back_when_somebody_comes_with_less_and_on_when_they_go(made):
    her, other, third = came(made, TWO_ENDS, IN_TWO, 9)
    made.moves.leave(third)
    made.discuss(her)

    def line():
        return made.moves.discussions.open_of(made.club.id).line

    assert line() == 17
    made.moves.come_in(third)
    assert line() == 9
    made.moves.leave(third)
    assert line() == 17
    made.moves.leave(other)
    assert made.moves.discussions.open_of(made.club.id) is None


def test_whoever_begins_a_talk_alone_goes_as_far_as_she_has_come(made):
    """Before anybody else is there."""
    (her,) = came(made, (4, IN_TWO))
    with made.store.change():
        made.moves.discussions.begin(made.person(her))
    assert made.moves.discussions.open_of(made.club.id).line == 17


def test_who_hears_night_one_again_may_talk_as_far_as_the_least_far_of_those_there(made):
    """Both have finished Night Two at home, and stop in the middle of Night One, which somebody new has made it."""
    her, other, new = came(made, TWO_ENDS, TWO_ENDS, NOBODY_YET)
    made.read()
    for who in (her, other, new):
        made.moves.at(who, 6)
    made.discuss(her, 6)
    made.moves.join(other)
    assert made.moves.discussions.open_of(made.club.id).line == 21
    made.moves.join(new, 7)
    assert made.moves.discussions.open_of(made.club.id).line == 7
