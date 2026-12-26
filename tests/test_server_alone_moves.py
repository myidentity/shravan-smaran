"""What somebody who reads alone can do from where, and her two numbers: her place, and her furthest line that never goes back."""

import pytest

from server.moves import Refused
from tests.made_night import FIRST, LAST
from tests.server_alone import MadeReader
from tests.server_club import MadeClub

PLACES = ("door", "reading", "paused", "text", "asking", "ended")


@pytest.fixture
def made(tmp_path, made_night):
    return MadeReader(tmp_path / "club.db", made_night)


def stand(made, place, line=8, furthest=8, way="eye"):
    sql = "UPDATE people SET place = ?, line = ?, furthest = ?, way = ? WHERE id = ?"
    made.store.db.execute(sql, (place, line, furthest, way, made.id))


@pytest.mark.parametrize(("way", "place"), [("ear", "reading"), ("eye", "text")])
def test_who_begins_stands_at_the_first_line_and_has_reached_nothing(made, way, place):
    made.id, _ = made.begin(way, "kn")
    her = made.her
    assert (her.place, her.way, her.language, her.line, her.furthest, her.name) == (place, way, "kn", FIRST, FIRST - 1, "")
    club = made.store.club(her.club)
    assert (club.alone, club.name, club.hour) == (1, "", None)
    assert [one.id for one in made.store.people(club.id)] == [made.id]


@pytest.mark.parametrize(("code", "way"), [("xx", "ear"), ("hi", "ear"), (None, "eye"), ("en", "nose"), ("en", None), ("en", ["ear"])])
def test_nobody_is_made_of_a_way_or_a_language_that_is_none(made, code, way):
    with pytest.raises(Refused):
        made.begin(way, code)
    assert made.store.db.execute("SELECT (SELECT count(*) FROM people), (SELECT count(*) FROM clubs)").fetchone()[:] == (1, 1)


def test_her_link_opens_nothing_and_her_secret_opens_her_book_only(made, made_night, tmp_path):
    link = made.store.club(made.her.club).link
    assert made.store.club_of(link) is None
    assert made.store.reader_of(made.secret).id == made.id and made.store.reader_of("another") is None
    club = made.store.club_of(made.store.make_club("Sunanda", "The well readers", None, FIRST, 0.0)[0])
    guest = made.store.add_person(club.id, "en", FIRST, "a-page", 1)
    assert made.store.reader_of(made.store.add_browser(guest)).id == guest, "somebody of a club has a book of their own too: `test_two_roads.py`"


def test_by_ear_both_numbers_go_with_the_line(made):
    stand(made, "reading", way="ear")
    made.moves.at(made.id, 10)
    assert made.numbers == (10, 10)
    for wrong in (9, LAST + 1, "11", None, True):
        with pytest.raises(Refused):
            made.moves.at(made.id, wrong)
    assert made.numbers == (10, 10)


def test_hearing_an_earlier_part_again_moves_only_her_place(made):
    stand(made, "reading", line=5, furthest=11, way="ear")
    made.moves.at(made.id, 7)
    assert made.numbers == (7, 11)


@pytest.mark.parametrize(
    ("line", "furthest", "view", "after"),
    [
        (FIRST, FIRST - 1, (4, 7), (4, 7)),  # the first screen
        (4, 7, (6, 9), (6, 9)),  # a little further
        (4, 6, (7, 9), (7, 9)),  # nothing between
        (4, 5, (8, 9), (8, 9)),  # two between, two in view: a flick of one screenful counts
        (4, 5, (9, 10), (4, 5)),  # three between, two in view: she looks ahead
        (4, 4, (13, 13), (4, 4)),  # a fling to the end
        (9, 11, (4, 6), (4, 11)),  # looking back
        (9, 11, (10, 11), (10, 11)),
        (4, 6, (7, 13), (7, 13)),
    ],
)
def test_what_counts_as_read_by_eye(made, line, furthest, view, after):
    stand(made, "text", line, furthest)
    made.moves.view(made.id, *view)
    assert made.numbers == after


@pytest.mark.parametrize("view", [(3, 6), (5, 14), (7, 6), (None, 6), ("5", 6), (5, True), (5.0, 6), (5, 10**30)])
def test_a_view_that_cannot_be_changes_nothing(made, view):
    stand(made, "text", 5, 5)
    for press in (made.moves.view, made.moves.read_far):
        with pytest.raises(Refused):
            press(made.id, *view)
    assert made.numbers == (5, 5)


@pytest.mark.parametrize(("lines", "counts"), [(60, True), (61, False)])
def test_no_screen_holds_more_than_sixty_lines(made, monkeypatch, lines, counts):
    monkeypatch.setattr(made.night.nights[0], "starts", lambda language: dict.fromkeys(range(4, 200), 0.0))
    for press in (made.moves.view, made.moves.read_far):
        stand(made, "text", 4, 4)
        if counts:
            press(made.id, 5, 4 + lines)
        else:
            with pytest.raises(Refused):
                press(made.id, 5, 4 + lines)
        assert made.numbers == ((5, 4 + lines) if counts else (4, 4))


def test_i_have_read_this_far_moves_both_and_the_furthest_never_back(made):
    stand(made, "text", 4, 5)
    made.moves.read_far(made.id, 11, 12)
    assert made.numbers == (11, 12)
    made.moves.read_far(made.id, 5, 6)
    assert made.numbers == (5, 12)


ALLOWED = {
    "go_on": PLACES, "restart": PLACES, "language": ("door",), "at": ("reading",), "view": ("text",), "read_far": ("text",),
    "pause": ("reading", "asking"), "ended": ("reading",), "ask": PLACES[1:], "leave": PLACES[1:], "typed": PLACES[2:],
}
WITH = {
    "go_on": ("eye",), "restart": ("ear",), "language": ("kn",), "at": (LAST,), "view": (LAST, LAST), "read_far": (LAST, LAST), "typed": (7,),
}


@pytest.mark.parametrize("place", PLACES)
@pytest.mark.parametrize("move", ALLOWED)
def test_each_move_from_where_it_may_be_made_and_from_nowhere_else(made, move, place):
    stand(made, place, LAST, LAST)
    before = made.her
    if place in ALLOWED[move]:
        getattr(made.moves, move)(made.id, *WITH.get(move, ()))
    else:
        with pytest.raises(Refused):
            getattr(made.moves, move)(made.id, *WITH.get(move, ()))
        assert made.her == before


@pytest.mark.parametrize(("way", "place"), [("ear", "reading"), ("eye", "text")])
def test_she_goes_on_in_the_way_she_says_and_it_is_kept(made, way, place):
    stand(made, "door", 9, 11, way="ear")
    made.moves.go_on(made.id, way)
    assert (made.her.place, made.her.way, *made.numbers) == (place, way, 9, 11)
    with pytest.raises(Refused):
        made.moves.go_on(made.id, "both")


def test_changing_from_ear_to_eye_keeps_the_line_marked_on_her_screen(made):
    stand(made, "reading", 8, 8, way="ear")
    made.moves.go_on(made.id, "eye", 10)
    assert (made.her.place, *made.numbers) == ("text", 10, 10)
    stand(made, "reading", 8, 8, way="ear")
    made.moves.go_on(made.id, "eye", 6)
    assert (made.her.place, *made.numbers) == ("text", 8, 8), "a line before hers is ignored, not the press"


@pytest.mark.parametrize("place", ["door", "paused", "text", "asking", "ended"])
def test_a_line_from_where_no_book_is_read_moves_nothing(made, place):
    stand(made, place, 6, 7)
    made.moves.go_on(made.id, "eye", 12)
    assert made.numbers == (6, 7)


def test_from_the_beginning_moves_her_place_and_not_her_furthest_line(made):
    for way in ("ear", "eye"):
        stand(made, "ended", LAST, LAST, way="ear")
        made.moves.restart(made.id, way)
        assert (*made.numbers, made.her.way) == (FIRST, LAST, way)


def test_from_the_beginning_reads_nothing_by_itself(made):
    made.moves.restart(made.id, "ear")
    assert made.numbers == (FIRST, FIRST - 1)


def test_the_end_is_at_the_last_line_only(made):
    stand(made, "reading", LAST - 1, LAST, way="ear")
    with pytest.raises(Refused):
        made.moves.ended(made.id)
    made.moves.at(made.id, LAST)
    made.moves.ended(made.id)
    assert (made.her.place, *made.numbers) == ("ended", LAST, LAST)


@pytest.mark.parametrize(("way", "back"), [("ear", "paused"), ("eye", "text")])
def test_from_a_question_she_comes_back_to_where_she_reads(made, way, back):
    stand(made, "asking", way=way)
    made.moves.pause(made.id)
    assert made.her.place == back
    stand(made, "asking", way=way)
    made.moves.typed(made.id, 7)
    assert made.her.place == back


def test_a_question_holds_the_furthest_line_as_it_was_at_the_press(made):
    stand(made, "text", 5, 11)
    made.moves.ask(made.id)
    made.moves.pause(made.id)
    made.moves.typed(made.id, 7)
    made.moves.view(made.id, 11, 13)
    assert [(line, way, typed) for line, _, way, typed in made.asks()] == [(11, "eye", None), (11, "eye", 7)]


def test_a_question_by_ear_is_asked_at_the_line_marked_on_her_screen(made):
    stand(made, "reading", 8, 8, way="ear")
    made.moves.ask(made.id, 9)
    assert (made.asks()[0][0], *made.numbers) == (9, 9, 9)
    made.moves.ask(made.id, 12)
    assert (made.asks()[1][0], *made.numbers) == (9, 9, 9), "while she asks, no line is read to her"


def test_the_same_number_of_the_page_is_the_same_question_and_only_hers(made):
    first = made.moves.typed(made.id, 482913)
    made.moves.view(made.id, 4, 9)
    assert made.moves.typed(made.id, 482913) == first and len(made.asks()) == 1
    assert made.moves.typed(made.id, 482914) != first
    other, _ = made.begin()
    assert made.moves.typed(other, 482913) != first


@pytest.mark.parametrize("wrong", [None, "7", -1, True, 7.0, 2**53])
def test_a_question_in_writing_without_a_number_is_none(made, wrong):
    with pytest.raises(Refused):
        made.moves.typed(made.id, wrong)
    assert made.asks() == []


def test_a_pause_by_eye_ends_when_she_goes_on(made):
    for number, then in enumerate([None, "pause", "go_on", "restart", None]):
        if then == "pause":
            made.moves.ask(made.id)
            made.moves.pause(made.id)
        elif then:
            getattr(made.moves, then)(made.id, "eye")
        made.moves.typed(made.id, number)
    assert [stop for _, stop, _, typed in made.asks() if typed is not None] == [0, 0, 1, 2, 2]


def test_a_pause_by_ear_is_one_stop_of_the_book(made):
    made.id, _ = made.begin("ear")
    for _ in range(2):
        made.moves.pause(made.id)
        made.moves.typed(made.id, len(made.asks()))
        made.moves.ask(made.id)
        made.moves.go_on(made.id, "ear")
    made.moves.go_on(made.id, "eye")
    made.moves.typed(made.id, 9)
    assert [stop for _, stop, _, _ in made.asks()] == [1, 1, 2, 2, 3]


def test_every_new_page_of_hers_begins_at_the_first_screen_and_the_same_page_stays(made):
    stand(made, "asking", 8, 9)
    made.moves.arrive(made.id, "a-page", False, "another-mark")
    assert made.her.place == "asking" and made.store.mark_of(made.id) == "another-mark"
    made.moves.arrive(made.id, "a-new-page", True, "another-mark")
    assert (made.her.place, made.her.page, made.her.way, *made.numbers) == ("door", "a-new-page", "eye", 8, 9)


def test_a_day_a_week_and_a_new_server_take_nothing_from_her(made):
    stand(made, "text", 8, 11)
    for days in (1, 7):
        made.clock.now += days * 24 * 60 * 60
        made.again()
        her = made.store.reader_of(made.secret)
        made.moves.arrive(her.id, "a-new-page", True, "a-mark")
        assert (her.id, *made.numbers, made.her.language, made.her.way) == (made.id, 8, 11, "en", "eye")
        made.moves.go_on(made.id, "eye")


def test_the_furthest_line_of_somebody_in_a_club_goes_along_too(tmp_path, made_night):
    club = MadeClub(tmp_path / "club.db", made_night)
    one = club.reader(line=LAST)
    assert club.person(one).furthest == LAST
    club.moves.ended(one)
    club.moves.come_in(one)
    assert (club.person(one).line, club.person(one).furthest) == (FIRST, LAST)
    club.moves.start(one)
    club.read()
    club.moves.ask(one, 6)
    assert (club.person(one).furthest, club.store.newest_ask(one).line) == (LAST, 6), "a club asks at the line, as ever"


# Whether she has finished, for the first screen and for whoever takes her row into a club


def finished(made):
    return made.moves.has_finished(made.store.person(made.id))


def test_by_ear_she_has_finished_at_the_end_and_not_while_the_last_line_is_read(made):
    stand(made, "reading", LAST - 1, LAST - 1, "ear")
    made.store.set_in_book(made.id, True)
    made.moves.at(made.id, LAST)
    assert not finished(made)
    made.moves.ended(made.id)
    assert finished(made)


@pytest.mark.parametrize("move", ["view", "read_far"])
def test_by_eye_she_has_finished_when_the_last_line_stands_before_her(made, move):
    stand(made, "text", LAST - 4, LAST - 2)
    made.store.set_in_book(made.id, True)
    getattr(made.moves, move)(made.id, LAST - 3, LAST - 1)
    assert not finished(made)
    getattr(made.moves, move)(made.id, LAST - 2, LAST)
    assert finished(made)


@pytest.mark.parametrize("way", ["ear", "eye"])
def test_from_the_beginning_she_is_in_the_middle_again_until_she_comes_to_the_end(made, way):
    stand(made, "door", LAST, LAST, way)
    made.store.set_in_book(made.id, False)
    assert finished(made)
    made.moves.restart(made.id, way)
    assert not finished(made)
    made.moves.leave(made.id)
    assert not finished(made), "also on the first screen"
