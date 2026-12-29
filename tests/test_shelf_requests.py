"""The requests by which the asking of the shelf is measured (`tests/shelf.py`), held against the shelf itself."""

from book.shelf import load_shelf
from book.languages import LANGUAGES, foreign_letter
from tests.shelf_requests import IN_HINDI, NOTHING, ONE, REQUESTS, SOME, requests_in


def test_there_are_twenty_one_in_each_language_eleven_six_and_four():
    assert [[row[0] for row in REQUESTS].count(kind) for kind in (ONE, SOME, NOTHING)] == [11, 6, 4]
    assert len({row[2] for row in REQUESTS}) == len({row[3] for row in REQUESTS}) == 21
    assert all(0 < len(text) <= 300 for row in REQUESTS for text in row[2:])


def test_each_names_books_that_stand_on_the_shelf():
    there = {book.id for book in load_shelf().books}
    for kind, ids, english, _ in REQUESTS:
        found = there & set(ids)
        assert (kind == ONE and len(ids) == 1 and found) or (kind == SOME and len(found) >= 2) or (kind == NOTHING and ids == ()), english


def test_there_are_ten_in_hindi_of_which_two_are_typed_in_latin_letters():
    assert [[row[0] for row in IN_HINDI].count(kind) for kind in (ONE, SOME, NOTHING)] == [7, 1, 2]
    latin = [text for _, _, text in IN_HINDI if text.isascii()]
    assert len(latin) == 2 and all(foreign_letter(text, LANGUAGES["hi"]) is None for _, _, text in IN_HINDI)
    there = {book.id for book in load_shelf().books}
    assert all(set(ids) <= there and bool(ids) == (kind != NOTHING) for kind, ids, _ in IN_HINDI)


def test_the_three_examples_under_the_field_are_the_first_three_of_them():
    shelf = load_shelf()
    assert [(one["id"], one["says"]["en"], one["says"]["kn"]) for one in shelf.examples] == [(ids[0], english, kannada) for _, ids, english, kannada in REQUESTS[:3]]
    assert [(one["id"], one["says"]["hi"]) for one in shelf.examples] == [(ids[0], text) for _, ids, text in requests_in("hi")[:3]]
