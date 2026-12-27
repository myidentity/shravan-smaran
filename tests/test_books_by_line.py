"""Two books at hand: a line, and a card, says by its number which of them it is of, and nothing of the one is given for a line of the other."""

import shutil

import pytest

from book.books import BOOKS, FIRST
from book.reading import Night
from tests.made_night import LAST, LINES, TWO_LAST, WHO, WHO_IN_TWO, night_in
from tests.made_second import KEY, SECOND_CALLED, SECOND_FIRST, SECOND_LAST, SECOND_LINES, SECOND_WHO, second_in, two_books_in


@pytest.fixture(scope="module")
def two_books(tmp_path_factory):
    return two_books_in(tmp_path_factory.mktemp("books"))


def test_the_second_books_first_line_is_10001_and_its_number_is_2():
    assert (BOOKS[KEY].line, BOOKS[KEY].number, FIRST.number) == (10001, 2, 1) and SECOND_FIRST == 10001


def test_a_line_says_its_book_and_its_night(two_books):
    first, second = two_books.books
    assert first is two_books and second.book.key == KEY
    for line, night, book in ((0, 1, first), (LAST, 1, first), (LAST + 1, 2, first), (TWO_LAST, 2, first), (9999, 2, first), (10000, 1, second), (10001, 1, second), (10006, 1, second)):
        assert two_books.book_at(line) is book and two_books.of(line) is book.nights[night - 1], line


def test_the_lines_up_to_one_begin_with_its_own_book_and_no_line_of_the_other_is_among_them(two_books):
    assert two_books.up_to(10002, "en") == {n: SECOND_LINES["en"][n] for n in (10001, 10002)}
    assert two_books.up_to(10006, "kn") == SECOND_LINES["kn"] and two_books.up_to(10000, "en") == {}
    assert max(two_books.up_to(TWO_LAST, "en")) == TWO_LAST and min(two_books.up_to(TWO_LAST, "en")) == 1
    assert two_books.up_to(10001, "hi") == {10001: SECOND_LINES["en"][10001]}, "where a language has no text it stands in English"


def test_a_line_that_no_translation_has_stands_as_it_was_written_in_its_own_books_language(tmp_path):
    book = two_books_in(tmp_path)
    second = book.beside[0]
    path = second.folder / "night-01.en.tsv"
    path.write_text("\n".join(path.read_text(encoding="utf-8").splitlines()[:1]) + "\n", encoding="utf-8")
    assert second.up_to(10002, "en")[10002] == SECOND_LINES["bn"][10002] and book.lines("mr")[3] == LINES["mr"][3]


def test_who_is_who_and_who_lives_there_is_of_the_lines_book(two_books):
    assert two_books.who_up_to(10003) == SECOND_WHO and two_books.who_up_to(TWO_LAST) == f"{WHO} {WHO_IN_TWO}"
    assert [name.spelled["en"] for name in two_books.people_up_to(10003)] == ["Karim Khan"], "a name of two words is one name"
    assert "Karim Khan" not in [name.spelled["en"] for name in two_books.people_up_to(TWO_LAST)]
    assert two_books.names_somebody("Karim Khan said so.", "en", 10003) and not two_books.names_somebody("Karim Khan said so.", "en", 5)
    assert two_books.names_somebody("Shyam hid it.", "en", 5) and not two_books.names_somebody("Shyam hid it.", "en", 10003)
    assert two_books.key_terms("kn", 10003) == ["ಕರೀಮ್ ಖಾನ್"] and "ಕರೀಮ್ ಖಾನ್" not in two_books.key_terms("kn", 5)


def test_a_card_says_its_book_by_its_number(two_books):
    assert [card.number for card in two_books.books[1].cards()] == [10001, 10002, 10003]
    assert two_books.card(10002).line == 10003 and two_books.card(1).line == 5 and two_books.card(10009) is None
    sound = two_books.card_sound("en", 10002, "front")
    assert sound.is_file() and "second" in str(sound) and "second" not in str(two_books.card_sound("en", 1, "front"))


def test_its_part_is_called_by_its_own_folder_and_has_its_own_minutes_and_languages(two_books):
    one = two_books.of(10001)
    assert one.called == SECOND_CALLED and (one.first, one.last) == (SECOND_FIRST, SECOND_LAST)
    assert one.seconds("kn") == 9.5 != one.seconds("en") == 6.0


def test_without_one_file_of_it_everything_is_as_with_the_first_book_alone(tmp_path):
    first, whole = night_in(tmp_path / "first"), second_in(tmp_path)
    files = [path for path in (*whole.folder.rglob("*"), *whole.sounds.rglob("*")) if path.is_file()]
    needed = [path for path in files if ".hi." not in path.name and "/hi/" not in str(path)]
    assert len(needed) > 25
    for path in needed:
        kept = path.with_name(path.name + ".away")
        shutil.move(path, kept)
        fresh = Night(folder=whole.folder, sounds=whole.sounds, part=whole.part, book=whole.book)
        book = Night(folder=first.folder, sounds=first.sounds, part=first.part, beside=(fresh,))
        assert book.books == (book,), path.name
        assert book.book_at(10003) is book and book.of(10003) is book.nights[-1] and book.card(10001) is None
        shutil.move(kept, path)


def test_the_app_itself_looks_for_the_real_ones_and_a_made_up_book_does_not():
    assert [one.book.key for one in Night().beside] == [KEY, "koti_chennaya"] and Night().beside[1].folder == BOOKS["koti_chennaya"].folder
    assert Night().beside[0].folder == BOOKS[KEY].folder and Night().beside[0].sounds.parts[-3:] == ("sound", "hungry_stones", "night-01")
