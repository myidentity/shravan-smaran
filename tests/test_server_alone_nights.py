"""Somebody who reads alone, in two nights: Night Two opens when Night One is finished, neither leads on into the other, and beginning one changes nothing of the other. The lines are written out: Night One is
read from 4 to 13, Night Two from 14 to 21."""

import pytest

from server.moves import Refused
from server.nights import told
from tests.made_night import night_in
from tests.server_alone import MadeReader


@pytest.fixture
def made(tmp_path, made_night):
    return MadeReader(tmp_path / "club.db", made_night)


def finishes_one(made, way="eye"):
    if way == "eye":
        made.moves.read_far(made.id, 4, 13)
    else:
        made.moves.go_on(made.id, "ear")
        made.moves.at(made.id, 13)
        made.moves.ended(made.id)


def rows(made):
    return [(row["number"], row["stage"], row["line"], row["left"]) for row in told(made.night, made.her)]


def refused(move, *what):
    with pytest.raises(Refused):
        move(*what)


# Who may


@pytest.mark.parametrize("reached", [3, 4, 12])
def test_night_two_does_not_open_before_the_last_line_of_night_one(made, reached):
    if reached > 3:
        made.moves.read_far(made.id, 4, reached)
    before = made.her
    for way in ("ear", "eye"):
        refused(made.moves.go_on, made.id, way, None, 2)
        refused(made.moves.restart, made.id, way, 2)
    for sent in ((14, 14), (13, 14), (14, 21)):
        refused(made.moves.view, made.id, *sent)
        refused(made.moves.read_far, made.id, *sent)
    assert made.her == before and [row[0] for row in rows(made)] == [1], "and no word of it is told"


@pytest.mark.parametrize("night", [0, 3, "2", True, 2.0, [2], -1])
def test_a_night_that_is_none_opens_nothing(made, night):
    finishes_one(made)
    before = made.her
    refused(made.moves.go_on, made.id, "ear", None, night)
    refused(made.moves.restart, made.id, "eye", night)
    assert made.her == before


def test_where_night_two_is_not_here_it_opens_for_nobody(tmp_path):
    made = MadeReader(tmp_path / "club.db", night_in(tmp_path / "book", nights=1))
    finishes_one(made)
    refused(made.moves.go_on, made.id, "ear", None, 2)
    assert rows(made) == [(1, "finished", 4, None)]


# "Begin"


@pytest.mark.parametrize(("way", "place"), [("ear", "reading"), ("eye", "text")])
def test_begin_leads_to_its_first_line_and_she_has_reached_nothing_of_it(made, way, place):
    finishes_one(made)
    made.moves.go_on(made.id, way, None, 2)
    assert (made.her.place, made.numbers, made.her.in_book) == (place, (14, 13), 1)
    assert rows(made) == [(1, "finished", 4, None), (2, "not_begun", 14, None)], "she has only pressed"
    if way == "ear":
        made.moves.at(made.id, 14)
    else:
        made.moves.view(made.id, 14, 15)
    assert rows(made)[1][:3] == (2, "inside", 14)


def test_the_last_line_of_night_one_never_runs_on_into_night_two(made):
    finishes_one(made, "ear")
    made.moves.go_on(made.id, "ear")
    for line in (14, 15, 21):
        refused(made.moves.at, made.id, line)
    made.moves.go_on(made.id, "eye")
    for sent in ((13, 14), (14, 15)):
        refused(made.moves.view, made.id, *sent)
        refused(made.moves.read_far, made.id, *sent)
    assert made.numbers == (13, 13)


def test_nor_does_night_two_lead_back(made):
    finishes_one(made)
    made.moves.go_on(made.id, "eye", None, 2)
    for sent in ((4, 5), (13, 14), (13, 13)):
        refused(made.moves.view, made.id, *sent)
    assert made.numbers == (14, 13)


# Her place in each


def test_night_two_ends_at_its_own_last_line(made):
    finishes_one(made)
    made.moves.go_on(made.id, "ear", None, 2)
    made.moves.at(made.id, 20)
    refused(made.moves.ended, made.id)
    made.moves.at(made.id, 21)
    made.moves.ended(made.id)
    assert (made.her.place, made.her.in_book) == ("ended", 0) and made.moves.has_finished(made.her)
    assert rows(made) == [(1, "finished", 4, None), (2, "finished", 21, None)]


def test_by_eye_the_last_line_of_night_one_is_no_end_of_night_two(made):
    finishes_one(made)
    made.moves.go_on(made.id, "eye", None, 2)
    made.moves.view(made.id, 14, 17)
    assert not made.moves.has_finished(made.her) and made.her.in_book == 1
    made.moves.view(made.id, 17, 21)
    assert made.moves.has_finished(made.her) and made.her.in_book == 0


def test_half_way_in_two_she_hears_one_once_more_and_finds_her_place_in_two_again(made):
    """The one more row of the table: `line` in One, `in_book` set, `furthest` in Two."""
    finishes_one(made)
    made.moves.go_on(made.id, "ear", None, 2)
    made.moves.at(made.id, 17)
    made.moves.restart(made.id, "ear", 1)
    assert made.numbers == (4, 17) and made.her.in_book == 1 and not made.moves.has_finished(made.her), "she is inside One again"
    made.moves.at(made.id, 6)
    assert [row[:3] for row in rows(made)] == [(1, "finished", 6), (2, "inside", 17)] and rows(made)[1][3] == 1
    made.moves.go_on(made.id, "ear", None, 2)
    assert made.numbers == (17, 17) and made.her.place == "reading"
    made.moves.go_on(made.id, "eye")
    assert made.numbers == (17, 17), "who names no night stays in the one she has open"


def test_one_again_to_its_end_and_two_stands_where_it_stood(made):
    finishes_one(made)
    made.moves.go_on(made.id, "eye", None, 2)
    made.moves.view(made.id, 14, 16)
    made.moves.restart(made.id, "ear", 1)
    made.moves.at(made.id, 13)
    made.moves.ended(made.id)
    assert made.moves.has_finished(made.her) and [row[:3] for row in rows(made)] == [(1, "finished", 13), (2, "inside", 16)]


def test_once_more_in_two_takes_nothing_from_what_she_has_reached(made):
    finishes_one(made)
    made.moves.go_on(made.id, "eye", None, 2)
    made.moves.view(made.id, 14, 21)
    made.moves.restart(made.id, "eye")
    assert made.numbers == (14, 21) and made.her.in_book == 1, "of the night she has open"
    made.moves.go_on(made.id, "ear", None, 1)
    assert made.numbers == (4, 21), "a finished night that is not open begins at its beginning"


def test_going_on_from_the_reading_keeps_the_line_of_the_night_that_is_left(made):
    finishes_one(made)
    made.moves.go_on(made.id, "ear", None, 2)
    made.moves.at(made.id, 15)
    made.moves.go_on(made.id, "ear", 17, 1)
    assert made.numbers == (4, 17), "17 was heard in Two before she went to One"


# What a question may be told


def test_a_question_is_told_what_stands_up_to_her_furthest_line_over_both_nights(made):
    made.moves.view(made.id, 4, 6)
    made.moves.ask(made.id)
    made.moves.go_on(made.id, "eye")
    finishes_one(made)
    made.moves.ask(made.id)
    made.moves.go_on(made.id, "ear", None, 2)
    made.moves.ask(made.id)
    made.moves.go_on(made.id, "ear")
    made.moves.at(made.id, 15)
    made.moves.restart(made.id, "ear", 1)
    made.moves.ask(made.id)
    assert [line for line, *_ in made.asks()] == [6, 13, 13, 15]


def test_half_way_in_two_she_has_not_finished_it_also_when_she_comes_back_from_her_club(made):
    """Going between `/` and the club clears `in_book`: that says nothing on how far she is."""
    finishes_one(made)
    made.moves.go_on(made.id, "eye", None, 2)
    made.moves.view(made.id, 14, 16)
    made.store.set_in_book(made.id, False)
    assert not made.moves.has_finished(made.her) and [row[:2] for row in rows(made)] == [(1, "finished"), (2, "inside")]
