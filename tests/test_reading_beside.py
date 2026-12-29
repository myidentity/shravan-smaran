"""A language that is offered beside English and Kannada (`book/languages.py`, `BESIDE`): it is there only for whoever reads it, only where it is whole, and what lacks it is as it was for all others.
Without the option no file of it is looked at."""

import json

import pytest

from book.cards import cards_file, load_cards, sound_file, write_cards
from book.evening import evening_file
from book.night import text_file, times_file
from book.shelf import can_be_read
from tests.made_hindi import opened, with_hindi
from tests.made_night import LAST, LINES_OF_TWO, PART, TWO_FIRST
from tests.made_second import two_books_in

FIRST, SECOND = "shyamchi_aai", "hungry_stones"


@pytest.fixture
def made(tmp_path):
    """Two books, the first of two nights, whole in all three languages, whose files a test takes away."""
    book = two_books_in(tmp_path)
    return book, with_hindi(tmp_path, book)


def without_a_card(night, language="hi"):
    """One of the three cards of this night has no title in this language."""
    file = cards_file(night.part, night.folder, night.number)
    first, *others = load_cards(file)
    del first.title[language]
    write_cards(file, [first, *others])


def of_english_and_kannada(book):
    """All that a reader of these two is given."""
    cards = {night.number: [card.number for card in night.cards()] for night in book.nights}
    return [one.book.key for one in book.books], [night.number for night in book.nights], cards, book.evening() is not None, can_be_read(book), can_be_read(book, "kn")


def test_without_the_option_no_file_of_it_is_looked_at(made):
    book, words = made
    today = opened(book, words, offered=("en", "kn"))
    assert today.ready() == ["en", "kn"] and today.for_reader("hi") is today and "hi" in today.not_yet()
    assert opened(book, words).ready() == ["en", "hi", "kn"], "and with it, it is there: the files are the same"


def test_whoever_reads_english_or_kannada_has_the_very_same_book(made):
    book = opened(*made)
    assert book.for_reader("en") is book.for_reader("kn") is book.for_reader(None) is book


def test_where_all_is_whole_a_reader_of_it_finds_what_the_others_find(made):
    book = opened(*made)
    theirs = book.for_reader("hi")
    assert theirs is book.for_reader("hi") and theirs is not book, "one object, whoever asks"
    assert [one.book.key for one in theirs.books] == [FIRST, SECOND] and [night.number for night in theirs.nights] == [1, 2] and can_be_read(book, "hi") == {FIRST: 2, SECOND: 1}
    assert [card.number for card in theirs.cards()] == [card.number for card in book.cards()] and theirs.evening() is not None
    assert (theirs.ready(), theirs.first, theirs.of(TWO_FIRST).number, theirs.line("hi", TWO_FIRST)) == (["hi"], book.first, 2, LINES_OF_TWO["hi"][TWO_FIRST])


GONE = {
    "a book": (lambda book: text_file("hi", book.beside[0].folder, 1).unlink(), [FIRST], [1, 2], True),
    "the sound of a book": (lambda book: (book.beside[0].sounds / "hi" / "part-1.m4a").unlink(), [FIRST], [1, 2], True),
    "a milestone": (lambda book: times_file("hi", 1, book.folder, 2).unlink(), [FIRST, SECOND], [1], True),
    "what a milestone is called": (lambda book: _called_without_it(book), [FIRST, SECOND], [1], True),
    "a card of a milestone": (lambda book: without_a_card(book.nights[1]), [FIRST, SECOND], [1], True),
    "the sound of a card": (lambda book: sound_file(book.nights[1].sounds, "hi", 12, "back").unlink(), [FIRST, SECOND], [1], True),
    "the open evening": (lambda book: _evening_without_it(book), [FIRST, SECOND], [1, 2], False),
}


def _called_without_it(book):
    file = book.folder / "night-02.called.json"
    file.write_text(json.dumps({code: said for code, said in json.loads(file.read_text(encoding="utf-8")).items() if code != "hi"}), encoding="utf-8")


def _evening_without_it(book):
    file = evening_file(PART, book.folder)
    told = json.loads(file.read_text(encoding="utf-8"))
    del told["turns"][1]["said"]["hi"]
    file.write_text(json.dumps(told), encoding="utf-8")


@pytest.mark.parametrize("what", GONE)
def test_what_lacks_it_is_not_there_for_its_readers_and_as_it_was_for_all_others(made, what):
    book, words = made
    before = of_english_and_kannada(opened(book, words, offered=("en", "kn")))
    takes_away, books, nights, has_evening = GONE[what]
    takes_away(book)
    now = opened(book, words)
    assert of_english_and_kannada(now) == before and now.ready() == ["en", "hi", "kn"]
    theirs = now.for_reader("hi")
    assert ([one.book.key for one in theirs.books], [night.number for night in theirs.nights], theirs.evening() is not None) == (books, nights, has_evening)


@pytest.mark.parametrize("gone", ["a line", "a card", "the sound"])
def test_where_the_first_night_of_all_lacks_it_nobody_can_choose_it(made, gone):
    book, words = made
    if gone == "a line":
        file = text_file("hi", book.folder, 1)
        file.write_text("\n".join(row for row in file.read_text(encoding="utf-8").splitlines() if not row.startswith(f"{LAST}\t")) + "\n", encoding="utf-8")
    elif gone == "a card":
        without_a_card(book.nights[0])
    else:
        (book.sounds / "hi" / f"part-{PART}.m4a").unlink()
    now = opened(book, words)
    assert now.ready() == ["en", "kn"] and now.for_reader("hi") is now and [night.number for night in now.nights] == [1, 2] and len(now.cards()) == 3


def test_and_what_lacks_kannada_is_here_for_nobody_as_ever(made):
    book, words = made
    without_a_card(book.nights[1], "kn")
    now = opened(book, words)
    assert [card.number for card in now.in_the_making(2).cards()] == [12, 13] and [night.number for night in now.nights] == [1]
