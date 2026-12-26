"""What Svaram is given of a club's talk where one has read less than another, from the club's own moves to the words for the models, on the book's own two nights. The numbers are
written out: Night One ends at 354, Night Two goes from 355 to 463."""

import pytest

from tests.both_nights import NEW_IN_TWO, the_book_of
from tests.never_told import told_too_early
from tests.server_club import MadeClub
from worker.discussion.told import told_here
from worker.handover import read_talk

BOTH = ("en", "kn")


@pytest.fixture(scope="module")
def book(tmp_path_factory):
    return the_book_of(2, tmp_path_factory.mktemp("both"))


@pytest.fixture
def made(tmp_path, book):
    return MadeClub(tmp_path / "club.db", book)


def reader(made, name, furthest):
    """Somebody in the room who has read so far, and stands at the beginning of Night One."""
    guest = made.guest(name=name)
    with made.store.change():
        made.store.set_numbers(guest, 252, furthest)
    return guest


def given(made):
    """(how far the talk goes, everything that the models get of it, but the lines by which a remark is checked, these lines)"""
    found = made.moves.discussions.open_of(made.club.id)
    here = told_here(read_talk(made.store.db, found.id), {}, made.night)
    asked = (here.into_english("ಅವನು ಬಂದ.", "kn"), here.claim("He came.", "yes or no"), here.lines_read("He came."), here.answer("Who?", BOTH), here.question("Who?"))
    return found.line, repr((*asked, here.proof_of_answer("Who?", "He."))), here.whole


def last_number(lines):
    return int(lines.splitlines()[-1].split("\t")[0])


def names_of_two(text):
    return [name for name in NEW_IN_TWO if name in text]


@pytest.mark.parametrize("least", [300, 354])
def test_with_somebody_in_night_one_svaram_is_given_nothing_of_night_two(made, book, least):
    asha, ravi = reader(made, "Asha", 463), reader(made, "Ravi", least)
    made.discuss(asha)
    line, asked, whole = given(made)
    assert line == least and last_number(whole) == 354
    for text in (asked, whole):
        assert names_of_two(text) == [] and told_too_early(text, 354) == []
    assert not [n for n in range(355, 464) if book.lines("en")[n] in asked + whole and len(book.lines("en")[n]) > 25]
    assert book.numbered(2).who not in asked
    made.moves.leave(ravi)


def test_it_goes_back_with_whoever_comes_with_less_and_on_to_463_where_all_have_finished_night_two(made):
    asha, meera, ravi = reader(made, "Asha", 463), reader(made, "Meera", 463), reader(made, "Ravi", 300)
    made.moves.leave(ravi)
    made.discuss(asha)
    line, asked, whole = given(made)
    assert (line, last_number(whole)) == (463, 463) and names_of_two(asked)
    made.moves.come_in(ravi)
    line, asked, whole = given(made)
    assert (line, last_number(whole)) == (300, 354) and names_of_two(asked) == names_of_two(whole) == []
    made.moves.leave(ravi)
    assert given(made)[0] == 463
    made.moves.leave(meera)


def test_inside_night_two_it_goes_as_far_as_the_least_far_in_it(made):
    asha, _ = reader(made, "Asha", 463), reader(made, "Meera", 400)
    made.discuss(asha)
    line, _, whole = given(made)
    assert (line, last_number(whole)) == (400, 463), "a remark is checked by the whole of the night in which the talk stands"
