"""Somebody who reads two books: her place in each is kept for itself, whatever she opens, reads or finishes in the other. The numbers are written out: the first book's Night One is read from 4 to 13 and
its Night Two from 14 to 21, the second book from 10001 to 10006."""

import pytest

from book.reading import Night
from server.alone import AloneMoves
from server.moves import Refused
from tests.server_alone import MadeReader

FIRST, SECOND = "shyamchi_aai", "hungry_stones"


@pytest.fixture
def made(tmp_path, two_books):
    return MadeReader(tmp_path / "club.db", two_books, way="ear")


@pytest.fixture
def nobody(tmp_path, two_books):
    """A store in which the one person began with the second book."""
    made = MadeReader(tmp_path / "club.db", two_books)
    made.id, made.secret = made.moves.begin("kn", "ear", "a-page", "2027-01-15", "a-mark", SECOND)
    return made


def first(made):
    """(line, furthest, in_book) in the first book, as a club reads them."""
    row = made.store.person(made.id)
    return row.line, row.furthest, row.in_book


def second(made):
    """The same in the second one, out of its own table; None where she has no row."""
    rows = made.store.all("SELECT * FROM places WHERE person = ?", made.id)
    assert len(rows) <= 1 and all(row.book == 2 for row in rows)
    return next(((row.line, row.furthest, row.in_book) for row in rows), None)


def her(made):
    row = made.moves.her(made.id)
    return row.line, row.furthest, row.in_book


def refused(move, *what):
    with pytest.raises(Refused):
        move(*what)


def reads_to(made, line):
    made.moves.at(made.id, line)


# Opening


def test_opening_the_other_book_begins_nothing_and_moves_no_line(made):
    reads_to(made, 8)
    made.moves.leave(made.id)
    made.moves.open_book(made.id, SECOND)
    assert first(made) == (8, 8, 1) and second(made) is None, "the row comes with her first Begin"
    assert her(made) == (10001, 10000, 0) and made.moves.her(made.id).book == 2 and made.her.place == "door"
    made.moves.open_book(made.id, FIRST)
    assert her(made) == (8, 8, 1) and second(made) is None


def test_a_book_is_opened_from_the_first_screen_alone(made):
    for place in ("reading", "paused", "text", "asking", "ended"):
        made.store.set_place(made.id, place)
        refused(made.moves.open_book, made.id, SECOND)
    assert made.moves.her(made.id).book == 1


@pytest.mark.parametrize("book", ["godaan", "", None, 2, True, ["hungry_stones"], "HUNGRY_STONES"])
def test_a_book_that_is_not_here_opens_nothing(made, book):
    made.moves.leave(made.id)
    refused(made.moves.open_book, made.id, book)
    if book is not None:
        refused(made.moves.go_on, made.id, "ear", None, None, book)
        refused(made.moves.restart, made.id, "ear", None, book)
        refused(made.moves.begin, "en", "ear", "a-page", "2027-01-15", "a-mark", book)
    assert made.moves.her(made.id).book == 1 and second(made) is None


def test_opening_another_ends_the_pause_and_opening_the_same_does_not(made):
    made.moves.leave(made.id)
    stop = made.her.stop
    made.moves.open_book(made.id, FIRST)
    assert made.her.stop == stop
    made.moves.open_book(made.id, SECOND)
    assert made.her.stop == stop + 1
    made.moves.go_on(made.id, "ear", None, None, FIRST)
    assert made.her.stop == stop + 2


# Reading


def test_begin_in_the_second_book_leads_to_10001_and_its_line_is_reached_when_it_is_heard(made):
    reads_to(made, 8)
    made.moves.leave(made.id)
    made.moves.go_on(made.id, "ear", None, None, SECOND)
    assert (made.her.place, second(made)) == ("reading", (10001, 10000, 1))
    reads_to(made, 10001)
    assert second(made) == (10001, 10001, 1) and first(made) == (8, 8, 1)


def test_what_is_read_in_one_book_never_moves_the_other(made):
    reads_to(made, 8)
    made.moves.go_on(made.id, "eye", None, None, SECOND)
    made.moves.view(made.id, 10001, 10003)
    made.moves.go_on(made.id, "ear", None, None, FIRST)
    assert her(made) == (8, 8, 1) and second(made) == (10001, 10003, 1)
    reads_to(made, 11)
    made.moves.go_on(made.id, "eye", None, None, SECOND)
    made.moves.read_far(made.id, 10004, 10005)
    assert first(made) == (11, 11, 1) and second(made) == (10004, 10005, 1)


def test_by_ear_and_by_eye_the_second_book_is_finished_at_its_last_line_alone(made):
    made.moves.go_on(made.id, "ear", None, None, SECOND)
    reads_to(made, 10005)
    refused(made.moves.ended, made.id)
    reads_to(made, 10006)
    assert not made.moves.has_finished(made.moves.her(made.id))
    made.moves.ended(made.id)
    assert second(made) == (10006, 10006, 0) and made.moves.has_finished(made.moves.her(made.id)) and first(made) == (4, 3, 1)
    made.moves.restart(made.id, "eye")
    assert second(made) == (10001, 10006, 1), "once more, of the book she has open"
    made.moves.view(made.id, 10004, 10006)
    assert second(made) == (10004, 10006, 0)


def test_no_line_of_one_book_can_be_sent_in_the_other(made):
    reads_to(made, 13)
    for sent in (10000, 10001, 10006):
        refused(made.moves.at, made.id, sent)
    made.moves.ended(made.id)
    made.moves.go_on(made.id, "ear", None, 2)
    reads_to(made, 21)
    refused(made.moves.at, made.id, 10001)
    assert first(made) == (21, 21, 1) and second(made) is None, "10001 does not come after the last line by itself"
    made.moves.go_on(made.id, "eye", 10003, None, SECOND)
    for sent in ((4, 4), (21, 21), (13, 10001), (21, 10001), (10006, 10007)):
        refused(made.moves.view, made.id, *sent)
        refused(made.moves.read_far, made.id, *sent)
    assert first(made) == (21, 21, 1) and second(made) == (10001, 10000, 1), "a line of the other book beside the press is no line of hers"


def test_a_line_that_is_marked_at_the_press_into_the_other_book_counts_for_the_one_it_is_of(made):
    made.moves.go_on(made.id, "ear", 9, None, SECOND)
    assert first(made) == (9, 9, 1) and second(made) == (10001, 10000, 1)


def test_the_night_beside_a_book_is_one_of_that_book(made):
    refused(made.moves.go_on, made.id, "ear", None, 2, SECOND)
    assert second(made) is None and made.moves.her(made.id).book == 1, "nothing of a press that fails is kept"
    made.moves.go_on(made.id, "ear", None, 1, SECOND)
    assert her(made) == (10001, 10000, 1)
    made.moves.restart(made.id, "ear", 1, FIRST)
    assert her(made) == (4, 3, 1) and made.moves.her(made.id).book == 1


# Asking


def test_a_question_goes_with_the_furthest_line_of_the_book_she_has_open(made):
    reads_to(made, 8)
    made.moves.ask(made.id)
    made.moves.go_on(made.id, "eye", None, None, SECOND)
    made.moves.view(made.id, 10001, 10003)
    made.moves.typed(made.id, 71)
    made.moves.go_on(made.id, "eye", None, None, FIRST)
    made.moves.typed(made.id, 72)
    asks = made.asks()
    assert [ask[0] for ask in asks] == [8, 10003, 8] and len({ask[1] for ask in asks}) == 3, "and never in one pause with one about the other"


def test_a_question_aloud_in_the_second_book_goes_with_her_line_there(made):
    reads_to(made, 8)
    made.moves.go_on(made.id, "eye", None, None, SECOND)
    made.moves.view(made.id, 10001, 10003)
    made.moves.ask(made.id)
    assert made.asks()[-1][0] == 10003, "not with line 8, where she stands in the first book"


# Who is nobody yet


def test_whoever_begins_with_the_second_book_has_not_begun_the_first(nobody):
    assert (nobody.her.place, first(nobody), second(nobody)) == ("reading", (4, 3, 0), (10001, 10000, 1))
    assert nobody.moves.her(nobody.id).book == 2 and nobody.her.language == "kn"
    nobody.moves.at(nobody.id, 10002)
    nobody.moves.leave(nobody.id)
    nobody.moves.open_book(nobody.id, FIRST)
    assert her(nobody) == (4, 3, 0) and not nobody.moves.has_finished(nobody.moves.her(nobody.id))


# Coming back


def test_she_finds_the_book_open_that_she_had_open_last(made):
    made.moves.go_on(made.id, "ear", None, None, SECOND)
    reads_to(made, 10004)
    made.moves.arrive(made.id, "another-page", True, "a-mark")
    assert made.her.place == "door" and made.moves.her(made.id).book == 2 and her(made) == (10004, 10004, 1)
    made.again()
    assert her(made) == (10004, 10004, 1)


def test_a_press_in_a_club_opens_the_first_one(made):
    made.moves.go_on(made.id, "ear", None, None, SECOND)
    reads_to(made, 10004)
    made.moves.arrive(made.id, "another-page", True, "a-mark", from_club=True)
    assert made.moves.her(made.id).book == 1 and her(made) == (4, 3, 1) and second(made) == (10004, 10004, 1)


def test_going_into_a_club_and_back_leaves_her_place_in_the_second_book_as_it_is(made):
    made.moves.go_on(made.id, "ear", None, None, SECOND)
    reads_to(made, 10004)
    club = made.store.club_of(made.store.make_club("Sunanda", "The well readers", None, 4, 0.0)[0])
    with made.store.change():
        made.store.move_to_club(made.id, club.id, "Asha", 3)
    assert first(made) == (4, 3, 0) and second(made) == (10004, 10004, 1), "being in the middle of the first book is of one road; a club never touches the other"
    made.moves.arrive(made.id, "another-page", True, "a-mark")
    assert her(made) == (10004, 10004, 1)
    made.store.set_own_road(made.id, False)
    assert second(made) == (10004, 10004, 1)


def test_a_name_that_is_freed_takes_no_place_in_the_second_book_with_it(made):
    made.moves.go_on(made.id, "ear", None, None, SECOND)
    reads_to(made, 10004)
    with made.store.change():
        made.store.free_name(made.id)
    assert second(made) is None and made.moves.her(made.id).book == 1 and first(made) == (4, 3, 0)


def test_where_the_second_book_is_gone_the_first_is_open_and_her_place_is_kept(made, two_books):
    made.moves.go_on(made.id, "ear", None, None, SECOND)
    reads_to(made, 10004)
    made.moves.leave(made.id)
    without = Night(folder=two_books.folder, sounds=two_books.sounds, part=two_books.part)
    moves = AloneMoves(made.store, without, made.clock)
    assert (moves.her(made.id).book, moves.her(made.id).line) == (1, 4)
    moves.go_on(made.id, "ear")
    moves.at(made.id, 7)
    assert first(made) == (7, 7, 1) and second(made) == (10004, 10004, 1)
