"""The real shelf, `book/shelf.json`: which books stand on it, by the numbers that were agreed. What a single row must have is held in `test_shelf.py`; the file cannot be read without it."""

import re
from collections import Counter
from pathlib import Path

import pytest

from book.books import BOOKS, FIRST
from book.languages import LANGUAGES, foreign_letter
from book.shelf import load_shelf
from tests.never_told import told_of_another, told_too_early

ROOT = Path(__file__).parent.parent
OUTSIDE = "en"
SHELF = load_shelf()


def test_twelve_to_twenty_one_books_stand_there_and_shyams_mother_is_the_first():
    """Twenty was the most that was agreed on; the third book that can be read here is one more."""
    assert 12 <= len(SHELF.books) <= 21
    assert SHELF.books[0].id == "shyamchi_aai" and SHELF.told("en", {})["books"][0]["name"] == "Shyam’s Mother"


def test_two_thirds_were_written_in_a_language_of_india_eight_languages_at_least_and_none_more_than_three_times():
    written = Counter(book.language for book in SHELF.books)
    of_india = {code: many for code, many in written.items() if code != OUTSIDE}
    assert sum(of_india.values()) * 3 >= len(SHELF.books) * 2
    assert len(of_india) >= 8 and "kn" in of_india and max(of_india.values()) <= 3
    assert written[OUTSIDE] <= 4


@pytest.mark.parametrize("book", SHELF.books, ids=lambda book: book.id)
def test_its_text_stands_where_books_are_free_in_the_language_it_was_written_in(book):
    """The one book whose text was read from a scan lies in the Internet Archive, which says nothing of the language: `test_shelf_rights.py` holds it to what its host says."""
    if book.id == "koti_chennaya":
        assert book.source["address"] == "https://archive.org/details/dli.osmania.3186" and book.language == "kn" and book.source["rights"]
        return
    site = r"https://www\.gutenberg\.org/ebooks/\d+$" if book.language == OUTSIDE else rf"https://{book.language}\.(wikisource|wikibooks)\.org/wiki/|https://wikisource\.org/wiki/"
    assert re.match(site, book.source["address"]), book.source["address"]
    assert re.fullmatch(r"2026-12-2\d", book.source["seen"])


@pytest.mark.parametrize("book", SHELF.books, ids=lambda book: book.id)
def test_its_words_are_few_in_each_language_in_its_own_letters_and_tell_no_end(book):
    assert len(book.says["en"].split()) <= 14 and len(book.moods.split()) <= 30
    for said in (book.name, book.writer, book.years, book.says):
        assert foreign_letter(said["en"], LANGUAGES["en"]) is None and foreign_letter(said["kn"], LANGUAGES["kn"]) is None and not re.search("[A-Za-z]", said["kn"]), said
    if book.id != "shyamchi_aai":  # what the first is called stands in the page's words
        assert len(book.says["hi"].split()) <= 14 and book.says["hi"].endswith("।")
        for said in (book.name, book.writer, book.says):
            assert foreign_letter(said["hi"], LANGUAGES["hi"]) is None and not re.search("[A-Za-z०-९]", said["hi"]) and re.search("[\u0900-\u097f]", said["hi"]), said
    assert not re.search("[A-Za-z०-९]", book.years["hi"] + book.tongue["hi"])
    assert re.findall(r"\d+", book.years["hi"]) in (re.findall(r"\d+", book.years["en"]), []), "the same years"
    assert told_too_early(book.says["en"]) == [] == told_too_early(book.moods)
    shown = BOOKS[book.id].line - 1 if book.id in BOOKS else 0  # to whoever has not begun it: by the lists of the book itself. What a model makes of the moods: `test_worker_shelf_second.py`
    assert told_too_early(book.says["en"], shown) == [] == told_of_another(book.says["en"], shown)
    never = r"\b(library|royalty|copyright|soon|locked|AI|search|recommend|results?|in the end|at the end|dies|death)\b"
    assert not re.search("लाइब्रेरी|पुस्तकालय|जल्द|खोज|आख़?िर में|मर जा|मौत|मृत्यु", book.says.get("hi", ""))
    assert not re.search(never, f"{book.says['en']} {book.name['en']}", re.IGNORECASE)


def test_the_readme_and_the_credits_name_as_many_books_as_stand_there():
    readme, credits = ((ROOT / name).read_text(encoding="utf-8") for name in ("README.md", "CREDITS.md"))
    assert f"a shelf of {len(SHELF.books)} books" in readme
    assert not [book.id for book in SHELF.books[1:] if book.source["address"] not in credits]


def test_every_book_of_which_anything_is_here_stands_on_the_shelf_under_the_same_name():
    """There is one table of what is here, `book/books.py`: its keys are ids of the shelf, and the first is the first."""
    ids = [book.id for book in SHELF.books]
    assert set(BOOKS) <= set(ids) and FIRST.key == ids[0] == "shyamchi_aai"


def test_each_example_was_written_for_a_book_that_is_read_here_and_each_for_another_one():
    """Whether everything of it is here is asked anew by every server (`can_be_read`); of a book outside the table nothing can be."""
    brings = [one["id"] for one in SHELF.examples]
    assert len(brings) == len(set(brings)) == 3 and set(brings) <= set(BOOKS)
