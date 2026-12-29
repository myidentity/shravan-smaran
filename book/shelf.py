"""The shelf: the books that the app means to read, in one file (`shelf.json`), and which of them can be read here.

A book stands there only if two things are proved in its own row: that it is free (its writer died in 1965 or earlier, sixty years after which a book is free in India, or it is ancient), and
where its text lies in the language it was written in. Where that is a scan and no page of free texts, the row also says what its host says of its rights. A row that lacks a
part of its proof is refused, and with it the file. The same rule stands before a scan that the app's keeper brings (`server/keeper_desk.py`).
"""

import json
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path
from urllib.parse import urlsplit

from book.sarvam import Plain

SHELF = Path(__file__).parent / "shelf.json"
WORDS = Path(__file__).parent.parent / "page" / "words"
LAST_YEAR = 1965  # a writer who died later is not free yet
ANCIENT = "ancient"
READ_IN = ("en", "kn", "hi")
MOST_WORDS = {"says": 14, "moods": 30}  # in English
# Where every text is free, and says so itself. Whatever lies elsewhere, as a scan does, needs a word of its host.
OF_FREE_TEXTS = ("wikisource.org", "wikibooks.org", "gutenberg.org")
OF_THE_SOURCE = ("site", "page", "address", "revision", "seen", "lies_there")
IN_THE_WORDS = {"name": "book", "writer": "writer", "says": "about"}  # what the first book is called stands in the page's own words, so that nothing says it otherwise


@dataclass(frozen=True)
class Book:
    """A row. `name`, `writer`, `years`, `says` and `tongue` (the language it was written in): {language of the app: how it is said there}. `comes_from`: the same of where the app has the book
    from, {"short": one line, "says": [sentences]}, or None where nothing is said of it."""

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
    comes_from: dict | None = None


@dataclass(frozen=True)
class Shelf:
    books: tuple
    examples: tuple  # {"id": the book that it must bring, "says": {language: the request}}

    def told(self, language, here):
        """What a page is told. `here`: see `can_be_read`. An example whose book cannot be read would lead whoever presses it to "is not here yet"."""
        return {"books": [_told(book, language, here) for book in self.books], "examples": [one["says"][language] for one in self.examples if one["id"] in here]}


def _told(book, language, here):
    said = {name: getattr(book, name)[language] for name in ("name", "writer", "years", "says")}
    return {"id": book.id, **said, **where_from(book, language), "language": book.tongue[language], "nights": here.get(book.id)}


def where_from(book, language):
    """What a page is told of where a book comes from; nothing at all where its row does not say it."""
    return {"comes_from": book.comes_from[language]} if book.comes_from else {}


def can_be_read(night, language=None):
    """{the id of a book: how many of its nights are here}, of those alone of whose first part everything is here in every language that all books are in. An id is the
    book's key in the table of the books (`book/books.py`). `night`: the `book.reading.Night` that everybody holds, which knows of the others. `language`: for whoever reads this one, of
    which more may be asked (`Night.for_reader`)."""
    there = night.for_reader(language)
    return {one.book.key: len(one.nights) for one in there.books if not one.nights[0].missing(there.whole_in())}


@lru_cache
def load_shelf(path=SHELF, words=WORDS):
    """The whole shelf, or `Plain` with the first row that may not stand there."""
    content = json.loads(Path(path).read_text(encoding="utf-8"))
    books = tuple(_book(row, content["languages"], _own_words(words) if k == 0 else {}) for k, row in enumerate(content["books"]))
    ids = [book.id for book in books]
    if twice := [one for one in ids if ids.count(one) > 1]:
        raise Plain(f"The shelf has {twice[0]} twice.")
    for one in content["examples"]:
        if one["id"] not in ids or not _in_each(one["says"]):
            raise Plain(f"An example of the shelf brings {one['id']}, which is not on it, or is not said in every language.")
    return Shelf(books, tuple(content["examples"]))


def _own_words(folder):
    read = {code: json.loads((Path(folder) / f"{code}.json").read_text(encoding="utf-8"))["alone"] for code in READ_IN if (Path(folder) / f"{code}.json").exists()}
    return {name: {code: said[word] for code, said in read.items()} for name, word in IN_THE_WORDS.items()}


def _book(row, languages, own):
    row = {**row, **own}
    fault = _fault(row, languages, tuple(own["name"]) if own else READ_IN)
    if fault:
        raise Plain(f"{row.get('id')} may not stand on the shelf: {fault}.")
    return Book(
        id=row["id"], name=row["name"], also=tuple(row.get("also", ())), writer=row["writer"], years=row["years"], died=row["died"], language=row["language"],
        tongue=languages[row["language"]], says=row["says"], moods=row["moods"], free=row["free"], source=row["source"],
        comes_from=row.get("comes_from"),
    )  # fmt: skip


def rights_fault(row):
    """What is missing for a book to be free, or None: the year in which its writer died, a page that says it, where its text lies, and what the host of a scan says."""
    source, free, died = row.get("source") or {}, row.get("free") or {}, row.get("died")
    if died != ANCIENT and not (type(died) is int and died <= LAST_YEAR):
        return f"its writer did not die in {LAST_YEAR} or earlier"
    if not free.get("says") or not _is_address(free.get("address")):
        return "nothing says why it is free"
    if not _is_address(source.get("address")):
        return "its text has no source, or not all of one"
    if not _among_free_texts(source["address"]) and not (source.get("rights") and _is_address(source.get("rights_at"))):
        return "nothing says what the host of its scan says of its rights"
    return None


def _among_free_texts(address):
    host = urlsplit(address).hostname or ""
    return any(host == one or host.endswith(f".{one}") for one in OF_FREE_TEXTS)


def _fault(row, languages, said_in):
    """What is wrong with a row, or None. `said_in`: the languages in which it must say what it is; of the first book those that the page has words in."""
    if not isinstance(row.get("id"), str) or not row["id"].isascii() or not row["id"].replace("_", "").isalnum() or row["id"] != row["id"].lower():
        return "its id is not plain"
    if fault := rights_fault(row):
        return fault
    if [one for one in OF_THE_SOURCE if not row["source"].get(one)]:
        return "its text has no source, or not all of one"
    if row.get("language") not in languages:
        return "its language has no name"
    if lacking := [one for one in ("name", "writer", "years", "says") if not _in_each(row.get(one), said_in)]:
        return f"its {lacking[0]} is not said in every language"
    if row.get("comes_from") and not all(_is_told(row["comes_from"].get(code)) for code in READ_IN):
        return "where it comes from is not said in every language"
    long = [name for name, most in MOST_WORDS.items() if not 0 < len(_english(row.get(name)).split()) <= most]
    return f"its {long[0]} is empty, or too long" if long else None


def _english(value):
    return value["en"] if isinstance(value, dict) else value or ""


def _in_each(said, languages=READ_IN):
    return isinstance(said, dict) and all(isinstance(said.get(code), str) and said[code].strip() for code in languages)


def _is_told(said):
    """Whether this says where a book comes from: a short line, and sentences."""
    lines = [said.get("short"), *said["says"]] if isinstance(said, dict) and isinstance(said.get("says"), list) and said["says"] else [None]
    return all(isinstance(one, str) and one.strip() for one in lines)


def _is_address(value):
    return isinstance(value, str) and value.startswith("https://")
