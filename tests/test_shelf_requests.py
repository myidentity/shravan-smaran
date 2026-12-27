"""The requests by which the asking of the shelf is measured (`tests/shelf.py`), held against the shelf itself."""

from book.shelf import load_shelf
from tests.shelf_requests import NOTHING, ONE, REQUESTS, SOME


def test_there_are_twenty_one_in_each_language_eleven_six_and_four():
    assert [[row[0] for row in REQUESTS].count(kind) for kind in (ONE, SOME, NOTHING)] == [11, 6, 4]
    assert len({row[2] for row in REQUESTS}) == len({row[3] for row in REQUESTS}) == 21
    assert all(0 < len(text) <= 300 for row in REQUESTS for text in row[2:])


def test_each_names_books_that_stand_on_the_shelf():
    there = {book.id for book in load_shelf().books}
    for kind, ids, english, _ in REQUESTS:
        found = there & set(ids)
        assert (kind == ONE and len(ids) == 1 and found) or (kind == SOME and len(found) >= 2) or (kind == NOTHING and ids == ()), english


def test_the_three_examples_under_the_field_are_the_first_three_of_them():
    shelf = load_shelf()
    assert [(one["id"], one["says"]["en"], one["says"]["kn"]) for one in shelf.examples] == [(ids[0], english, kannada) for _, ids, english, kannada in REQUESTS[:3]]
