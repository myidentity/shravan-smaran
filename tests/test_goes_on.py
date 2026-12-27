"""Whether a book goes on after its last milestone that is here: one fact in the one table of books (`Book.goes_on`), told to a page with `reader`, of the book that is open alone, and to Svaram on its
sheet. No real book is finished yet; a made-up one here is."""

from dataclasses import replace

import pytest

from book.about import HAS, SHEET, about_at
from book.books import BOOKS
from book.reading import Night
from tests.made_night import night_in
from tests.made_second import second_in, two_books_in
from tests.server_web import running

FIRST, SECOND = "shyamchi_aai", "hungry_stones"


def with_a_whole_sheet(made):
    """The second made-up book's own is of one line, and says nothing of what is here."""
    sheet = made.folder / SHEET
    sheet.write_text(sheet.read_text(encoding="utf-8") + "{has}\n", encoding="utf-8")
    return made


def finished(made):
    """The same made-up book, all of which is here."""
    return Night(folder=made.folder, sounds=made.sounds, part=made.part, book=replace(made.book, goes_on=False), beside=made.beside)


@pytest.fixture
def one_goes_on_and_one_is_finished(tmp_path):
    first = night_in(tmp_path / "first", 2)
    return Night(folder=first.folder, sounds=first.sounds, part=first.part, beside=(finished(with_a_whole_sheet(second_in(tmp_path))),))


def test_every_book_of_the_table_goes_on():
    assert {key: book.goes_on for key, book in BOOKS.items()} == dict.fromkeys(("shyamchi_aai", "hungry_stones", "koti_chennaya"), True)


async def test_a_page_is_told_it_of_the_book_that_is_open_alone(tmp_path, one_goes_on_and_one_is_finished):
    async with running(tmp_path, one_goes_on_and_one_is_finished) as server:
        page = await server.alone()
        await page.hello()
        assert page.state["you"] is None and page.state["goes_on"] is None
        await page.press("begin", code="en", way="ear")
        assert page.state["you"]["book"] == FIRST and page.state["goes_on"] is True
        await page.press("leave")
        await page.press("open_book", book=SECOND)
        assert page.state["you"]["book"] == SECOND and page.state["goes_on"] is False, "of a book she has not begun too"


@pytest.mark.parametrize("nights", [1, 2])
def test_svarams_sheet_says_the_same(tmp_path, nights):
    book = night_in(tmp_path, nights)
    goes_on, whole = about_at(book, 13).text(), about_at(finished(book), 13).text()
    assert HAS[nights] in goes_on and "is not here yet" in goes_on
    assert HAS[nights] not in whole and "the whole book" in whole and "not here yet" not in whole.split("\nThis app has a shelf of ")[0]


def test_the_other_book_keeps_its_own(tmp_path, one_goes_on_and_one_is_finished):
    both = one_goes_on_and_one_is_finished
    assert "the whole book" in about_at(both, 10003).text() and "the whole book" not in about_at(both, 13).text()
    again = two_books_in(tmp_path / "again")
    with_a_whole_sheet(again.beside[0])
    assert HAS[1] in about_at(Night(folder=again.folder, sounds=again.sounds, part=again.part, beside=again.beside), 10003).text()
