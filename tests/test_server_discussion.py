"""The moves of a discussion: who may open one, how far it goes, who is in it, how it ends, and what the store holds then."""

import pytest

from server.moves import Refused
from tests.made_night import FIRST, LAST
from tests.server_club import MadeClub


@pytest.fixture
def made(tmp_path, made_night):
    return MadeClub(tmp_path / "club.db", made_night)


def refused(move, *what):
    with pytest.raises(Refused):
        move(*what)


def rows(made, sql, *values):
    return [tuple(row) for row in made.store.db.execute(sql, values)]


def the_last(made):
    return rows(made, "SELECT asked_by, line, ended_at IS NULL, why FROM discussions ORDER BY id DESC LIMIT 1")[0]


def in_it(made):
    """Everybody who was in the last discussion: (person, came, left), the times counted from its beginning."""
    return rows(
        made,
        "SELECT person, came_at - opened_at, left_at - opened_at FROM attendances JOIN discussions ON discussions.id = discussion"
        " WHERE discussion = (SELECT max(id) FROM discussions) ORDER BY attendances.rowid",
    )


def invited(made):
    return {who: until - made.clock() for who, until in rows(made, "SELECT person, until FROM invitations") if until > made.clock()}


def wanted(made):
    return rows(made, "SELECT person, discussion, line, state FROM card_sets")


def speak(made):
    made.store.db.execute("UPDATE discussions SET spoken = 1 WHERE ended_at IS NULL")


def pair(made, one=8, other=6):
    """Two who read, at these lines."""
    return made.reader(line=one), made.reader(line=other)


def talking(made, **lines):
    one, other = pair(made, **lines)
    made.discuss(one)
    made.moves.join(other)
    return one, other


def test_a_discussion_goes_as_far_as_the_one_who_asked_has_come_and_never_moves(made):
    one, further = pair(made, 8, 11)
    behind = made.reader(line=5)
    made.discuss(one, 9)
    assert the_last(made) == (one, 9, True, None)
    assert (made.person(one).place, made.person(one).line) == ("room", 9)
    for other in (behind, further):
        made.moves.join(other)
        assert the_last(made)[1] == 9
    made.moves.leave(one)
    assert the_last(made)[1] == 9


def test_after_a_night_that_was_heard_a_discussion_goes_to_its_end(made):
    one, _ = made.reader(line=LAST), made.reader(line=6)
    made.moves.ended(one)
    made.moves.come_in(one)
    assert made.person(one).line == FIRST
    made.discuss(one)
    assert the_last(made) == (one, LAST, True, None)


def test_a_second_ask_joins_the_open_one(made):
    one, other = pair(made)
    made.discuss(one)
    made.clock.now += 5
    made.discuss(other, 7)
    assert rows(made, "SELECT count(*) FROM discussions") == [(1,)]
    assert made.person(other).line == 7 and in_it(made) == [(one, 0, None), (other, 5, None)]
    made.discuss(other)
    assert len(in_it(made)) == 2, "who is in it already is not in it twice"


def test_there_is_none_without_somebody_else_who_has_a_page_open(made):
    one, other = pair(made)
    refused(made.moves.discuss, one, None, {one})
    refused(made.moves.discuss, one, None, set())
    only_a_language, _ = made.moves.new_person(made.club, "en", "a-page")
    refused(made.moves.discuss, one, None, {one, only_a_language})
    assert rows(made, "SELECT count(*) FROM discussions") == [(0,)] and made.person(one).place == "reading"
    made.moves.discuss(one, None, {one, other})
    assert made.person(one).place == "room"


def test_in_the_room_somebody_must_have_begun_the_book(made):
    new, newer = made.guest(), made.guest()
    refused(made.discuss, new)
    reader = made.reader(line=8)
    assert made.person(new).place == "reading"  # the count took everybody
    for one in (new, newer, reader):
        made.moves.leave(one)
    late, later = made.guest(), made.guest()
    refused(made.discuss, late)
    made.moves.come_in(reader)
    made.discuss(late)
    assert the_last(made) == (late, FIRST - 1, True, None), "who has not begun stands before the first line"
    assert {who for who, _, _ in in_it(made)} == {late, later, reader}


def test_a_line_from_the_room_is_nobodys(made):
    one, _ = pair(made)
    made.moves.join(one)
    made.discuss(one, LAST)
    assert the_last(made)[1] == 8 and made.person(one).furthest == 8


@pytest.mark.parametrize("place", ["door", "ended", "asking"])
def test_from_elsewhere_nobody_opens_or_joins_one(made, place):
    one, _ = pair(made)
    with made.store.change():
        made.store.set_place(one, place)
    for move in (made.discuss, made.moves.join, made.moves.not_now, made.moves.call_svaram):
        refused(move, one)
    assert made.person(one).place == place


def test_whoever_reads_or_is_paused_is_invited_for_thirty_seconds_and_nobody_else(made):
    one, reads = pair(made)
    paused, asks, ended, gone = (made.reader(line=LAST) for _ in range(4))
    made.moves.pause(paused)
    made.moves.ask(asks)
    made.moves.ended(ended)
    made.moves.leave(gone)
    here = made.guest()
    made.discuss(one)
    assert invited(made) == {reads: 30, paused: 30}
    made.moves.not_now(reads)
    assert invited(made) == {paused: 30} and made.person(reads).place == "reading"
    made.clock.now += 30
    assert invited(made) == {}
    made.moves.not_now(paused)  # late, or twice: nothing is there to put away
    refused(made.moves.not_now, here)


def test_whoever_has_come_is_invited_no_more(made):
    one, other = pair(made)
    third = made.reader()
    made.discuss(one)
    made.moves.join(other)
    made.moves.go_on(other)
    assert set(invited(made)) == {third}


def test_joining_leads_to_the_room_also_without_a_discussion(made):
    one, other = pair(made)
    made.moves.join(one, 9)
    assert (made.person(one).place, made.person(one).line, made.person(one).stop) == ("room", 9, 1)
    made.moves.pause(other)
    made.moves.join(other, True)
    assert (made.person(other).place, made.person(other).line) == ("room", 6)
    assert rows(made, "SELECT count(*) FROM discussions") == [(0,)]


def test_nobody_starts_the_story_while_one_is_open(made):
    one, other = pair(made)
    waits, last = made.guest(), made.guest()
    made.moves.start(waits)
    made.discuss(one)
    assert made.club.count_ends is None, "a count that ran would take everybody out of it"
    refused(made.moves.start, waits)
    for who in (waits, last):
        made.moves.leave(who)
    made.moves.come_in(waits)
    assert the_last(made)[3] == "one_left"
    made.moves.start(waits)
    assert made.club.count_by == waits and made.person(other).place == "reading"


def test_whoever_comes_into_the_room_is_in_it_and_whoever_comes_back_is_in_it_twice(made):
    one, other = talking(made)
    made.clock.now += 10
    third = made.guest()
    made.clock.now += 10
    made.moves.leave(third)
    made.clock.now += 10
    made.moves.come_in(third)
    assert in_it(made) == [(one, 0, None), (other, 0, None), (third, 10, 20), (third, 30, None)]


WAYS_OUT = ["go_on", "leave", "go_away"]


@pytest.mark.parametrize("way", WAYS_OUT)
def test_it_ends_when_one_is_left(made, way):
    one, other = talking(made)
    third = made.guest()
    made.clock.now += 60
    getattr(made.moves, way)(one)
    assert the_last(made)[2:] == (True, None), "two are left"
    made.clock.now += 40
    getattr(made.moves, "leave")(third)
    assert the_last(made) == (one, 8, False, "one_left")
    assert in_it(made) == [(one, 0, 60), (other, 0, 100), (third, 0, 100)]
    assert made.person(other).place == "room"


@pytest.mark.parametrize("way", WAYS_OUT)
def test_who_asked_and_goes_before_anybody_came_ends_it(made, way):
    one, _ = pair(made)
    made.discuss(one)
    getattr(made.moves, way)(one)
    assert the_last(made)[2:] == (False, "nobody_came")


def test_two_minutes_after_the_ask_it_ends_if_nobody_came(made):
    one, _ = pair(made)
    made.discuss(one)
    made.clock.now += 119.5
    made.moves.nobody_came(made.club.id, 120)
    assert the_last(made)[2:] == (True, None)
    made.clock.now += 0.5
    made.moves.nobody_came(made.club.id, 120)
    assert the_last(made)[2:] == (False, "nobody_came") and in_it(made) == [(one, 0, 120)]
    made.discuss(one)
    assert the_last(made)[2:] == (True, None) and rows(made, "SELECT count(*) FROM discussions") == [(2,)]


def test_if_somebody_came_two_minutes_end_nothing(made):
    talking(made)
    made.clock.now += 500
    made.moves.nobody_came(made.club.id, 120)
    assert the_last(made)[2:] == (True, None)


@pytest.mark.parametrize("why", ["quiet", "too_long"])
def test_it_ends_when_its_call_comes_to_rest(made, why):
    one, other = talking(made)
    made.clock.now += 360
    made.moves.end_discussion(made.club.id, why)
    assert the_last(made)[2:] == (False, why)
    assert in_it(made) == [(one, 0, 360), (other, 0, 360)]
    assert {made.person(who).place for who in (one, other)} == {"room"}
    made.moves.end_discussion(made.club.id, "one_left")  # there is none any more
    assert the_last(made)[3] == why


ENDS = {
    "one_left": lambda made, one: made.moves.leave(one),
    "quiet": lambda made, one: made.moves.end_discussion(made.club.id, "quiet"),
    "too_long": lambda made, one: made.moves.end_discussion(made.club.id, "too_long"),
}


@pytest.mark.parametrize("why", ENDS)
@pytest.mark.parametrize("spoken", [True, False])
def test_its_end_wants_cards_if_something_was_said(made, why, spoken):
    one, _ = talking(made)
    if spoken:
        speak(made)
    ENDS[why](made, one)
    assert the_last(made)[3] == why
    assert wanted(made) == ([(None, 1, 8, "wanted")] if spoken else [])


@pytest.mark.parametrize("way", ["time", "leave"])
def test_who_talked_with_svaram_alone_gets_no_cards(made, way):
    one, _ = pair(made)
    made.discuss(one)
    speak(made)
    made.clock.now += 120
    made.moves.nobody_came(made.club.id, 120) if way == "time" else made.moves.leave(one)
    assert the_last(made)[3] == "nobody_came" and wanted(made) == []


def test_an_end_that_cannot_be_written_whole_is_not_written_at_all(made):
    import sqlite3

    one, _ = talking(made)
    speak(made)
    made.store.db.execute("CREATE TRIGGER full BEFORE INSERT ON card_sets BEGIN SELECT RAISE(ABORT, 'full'); END")
    with pytest.raises(sqlite3.Error):
        made.moves.leave(one)
    assert the_last(made)[2:] == (True, None) and made.person(one).place == "room"
    assert [left for _, _, left in in_it(made)] == [None, None]


def test_another_club_has_its_own(made):
    one, other = talking(made)
    link, _ = made.store.make_club("Other", "Other", None, FIRST, made.clock())
    elsewhere = made.store.club_of(link)
    stranger, _ = made.moves.new_person(elsewhere, "en", "a-page")
    made.moves.come_in(stranger)
    assert {who for who, _, _ in in_it(made)} == {one, other}
    made.moves.start(stranger)
    refused(made.moves.call_svaram, stranger)


def test_svaram_is_called_only_where_a_discussion_is_open(made):
    one, _ = pair(made)
    made.moves.join(one)
    refused(made.moves.call_svaram, one)
    made.discuss(one)
    made.moves.call_svaram(one)


def test_after_a_restart_it_is_still_open_with_the_same_people(made):
    one, other = talking(made)
    made.again()
    assert the_last(made)[2:] == (True, None)
    made.moves.leave(other)
    assert the_last(made)[3] == "one_left" and in_it(made) == [(one, 0, 0), (other, 0, 0)]
