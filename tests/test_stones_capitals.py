"""The capitals that code sets in the English of a book written in Bengali, which has none: a letter of a line, and never a word of it."""

import pytest

from book import text
from book.books import BOOKS
from book.night import lines_in, lines_of_the_book

BOOK, FIRST, THIRD = BOOKS["hungry_stones"], BOOKS["shyamchi_aai"], BOOKS["koti_chennaya"]


def written(tmp_path, lines, book=BOOK, night=2, language="en"):
    text.write_part(language, 1, [{"lines": lines, "changed": {}}], tmp_path, night=night, book=book)
    return lines_in(language, tmp_path, night, book)


def test_a_line_that_begins_a_sentence_begins_with_a_capital(tmp_path):
    """10053 is the first of its part; 10081 comes after a danda, and 10056 after a comma."""
    lines = {10053: "thinking it a trick, I sat down.", 10056: "on this summer evening they had gone down.", 10081: "who it was i cannot say."}
    assert written(tmp_path, lines) == {
        10053: "Thinking it a trick, I sat down.", 10056: "on this summer evening they had gone down.", 10081: "Who it was I cannot say."}


def test_i_alone_is_i_and_nothing_else_is_touched(tmp_path):
    said = "if only i listened, i'd hear it; i.e. the ink in his sari, which is no i-beam."
    assert written(tmp_path, {10065: said}) == {10065: "if only I listened, I'd hear it; i.e. the ink in his sari, which is no i-beam."}


@pytest.mark.parametrize(("book", "night", "language"), [(FIRST, 1, "en"), (THIRD, 1, "en"), (BOOK, 2, "kn")])
def test_no_other_book_and_no_other_language_is_touched(tmp_path, book, night, language):
    line = {book.nights[night].lines[0]: "thinking it over, i sat down."}
    assert written(tmp_path, line, book, night, language) == line


def test_no_line_of_the_first_part_would_change_by_it():
    lines, bengali = lines_in("en", book=BOOK), lines_of_the_book("bn", book=BOOK)
    assert len(lines) == 52 and {number: text.with_its_capitals(number, line, bengali) for number, line in lines.items()} == lines
