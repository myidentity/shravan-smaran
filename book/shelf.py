"""The shelf: the books that the app means to read, in one file (`shelf.json`), and which of them can be read here.

A book stands there only if two things are proved in its own row: that it is free (its writer died in 1965 or earlier, sixty years after which a book is free in India, or it is ancient), and
where its text lies in the language it was written in. A row that lacks a part of its proof is refused, and with it the file.
"""

import json
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

from book.books import FIRST
from book.sarvam import Plain

SHELF = Path(__file__).parent / "shelf.json"
WORDS = Path(__file__).parent.parent / "page" / "words"
LAST_YEAR = 1965  # a writer who died later is not free yet
ANCIENT = "ancient"
READ_IN = ("en", "kn")
MOST_WORDS = {"says": 14, "moods": 30}  # in English
OF_THE_SOURCE = ("site", "page", "address", "revision", "seen", "lies_there")
IN_THE_WORDS = {"name": "book", "writer": "writer", "says": "about"}  # what the first book is called stands in the page's own words, so that nothing says it otherwise


@dataclass(frozen=True)
class Book:
    """A row. `name`, `writer`, `years`, `says` and `tongue` (the language it was written in): {language of the app: how it is said there}."""

    id: str
    name: dict
    also: tuple
    writer: dict
    years: dict
    died: object
    language: str
    tongue: dict
    says: dict
    moods: str
    free: dict
    source: dict


@dataclass(frozen=True)
class Shelf:
    books: tuple
    examples: tuple  # {"id": the book that it must bring, "says": {language: the request}}

    def told(self, language, here):
        """What a page is told. `here`: see `can_be_read`."""
        return {"books": [_told(book, language, here) for book in self.books], "examples": [one["says"][language] for one in self.examples]}


def _told(book, language, here):
    said = {name: getattr(book, name)[language] for name in ("name", "writer", "years", "says")}
    return {"id": book.id, **said, "language": book.tongue[language], "nights": here.get(book.id)}


def can_be_read(night):
    """{the id of a book: how many of its nights are here}, of those alone of whose first part everything is here in every language that can be chosen. An id is the
    book's key in the table of the books (`book/books.py`). `night`: a `book.reading.Night`, which is the first book's."""
    first = night.nights[0]
    return {} if first.missing(night.ready()) else {FIRST.key: len(night.nights)}


@lru_cache
def load_shelf(path=SHELF, words=WORDS):
    """The whole shelf, or `Plain` with the first row that may not stand there."""
    content = json.loads(Path(path).read_text(encoding="utf-8"))
    books = tuple(_book(row, content["languages"], _own_words(words) if k == 0 else {}) for k, row in enumerate(content["books"]))
    ids = [book.id for book in books]
    if twice := [one for one in ids if ids.count(one) > 1]:
        raise Plain(f"The shelf has {twice[0]} twice.")
    for one in content["examples"]:
        if one["id"] not in ids or not _in_both(one["says"]):
            raise Plain(f"An example of the shelf brings {one['id']}, which is not on it, or is not said in every language.")
    return Shelf(books, tuple(content["examples"]))


def _own_words(folder):
    read = {code: json.loads((Path(folder) / f"{code}.json").read_text(encoding="utf-8"))["alone"] for code in READ_IN}
    return {name: {code: read[code][word] for code in READ_IN} for name, word in IN_THE_WORDS.items()}


def _book(row, languages, own):
    row = {**row, **own}
    fault = _fault(row, languages)
    if fault:
        raise Plain(f"{row.get('id')} may not stand on the shelf: {fault}.")
    return Book(
        id=row["id"], name=row["name"], also=tuple(row.get("also", ())), writer=row["writer"], years=row["years"], died=row["died"], language=row["language"],
        tongue=languages[row["language"]], says=row["says"], moods=row["moods"], free=row["free"], source=row["source"],
    )  # fmt: skip


def _fault(row, languages):
    """What is wrong with a row, or None."""
    source, free, died = row.get("source") or {}, row.get("free") or {}, row.get("died")
    if not isinstance(row.get("id"), str) or not row["id"].isascii() or not row["id"].replace("_", "").isalnum() or row["id"] != row["id"].lower():
        return "its id is not plain"
    if died != ANCIENT and not (type(died) is int and died <= LAST_YEAR):
        return f"its writer did not die in {LAST_YEAR} or earlier"
    if not free.get("says") or not _is_address(free.get("address")):
        return "nothing says why it is free"
    if [one for one in OF_THE_SOURCE if not source.get(one)] or not _is_address(source["address"]):
        return "its text has no source, or not all of one"
    if row.get("language") not in languages:
        return "its language has no name"
    if lacking := [one for one in ("name", "writer", "years", "says") if not _in_both(row.get(one))]:
        return f"its {lacking[0]} is not said in every language"
    long = [name for name, most in MOST_WORDS.items() if not 0 < len(_english(row.get(name)).split()) <= most]
    return f"its {long[0]} is empty, or too long" if long else None


def _english(value):
    return value["en"] if isinstance(value, dict) else value or ""


def _in_both(said):
    return isinstance(said, dict) and all(isinstance(said.get(code), str) and said[code].strip() for code in READ_IN)


def _is_address(value):
    return isinstance(value, str) and value.startswith("https://")
