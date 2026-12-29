"""What a model is told for one language alone (`Told.in_language`) stands in the tasks of that language and in no other."""

import hashlib
from dataclasses import replace

import pytest

from book import prompts
from book.books import BOOKS
from book.night import lines_in
from book.rows import as_rows

ONLY = " This is told for Hindi alone."
BEFORE_IT = "a09336b048e80929fc898061c801ed2eae36a677aa3d79ffc34d35b22c396f6c"  # of the tasks of the three books in English and Kannada, before there was such a thing


def tasks(book, language):
    """The two tasks of each night of a book, with all its lines, so that every word that is explained is in them."""
    for night in book.nights:
        rows = as_rows(lines_in(book.original, night=night, book=book))
        yield prompts.translate_task(language, [1, 2], [], rows, language != "en", night, book)
        yield prompts.second_read_task(language, [], rows, False, night, book)


@pytest.mark.parametrize("key", list(BOOKS))
def test_it_stands_in_the_tasks_of_its_language_alone(monkeypatch, key):
    monkeypatch.setitem(prompts.TOLD, key, replace(prompts.TOLD[key], in_language={"hi": ONLY}))
    assert all(task.count(ONLY) == 1 for task in tasks(BOOKS[key], "hi"))
    assert not any(ONLY in task for language in ("en", "kn", "ta") for task in tasks(BOOKS[key], language))


def test_the_tasks_of_english_and_kannada_are_letter_for_letter_what_they_were():
    told = "\n".join(task for book in BOOKS.values() for language in ("en", "kn") for task in tasks(book, language))
    assert hashlib.sha256(told.encode("utf-8")).hexdigest() == BEFORE_IT
