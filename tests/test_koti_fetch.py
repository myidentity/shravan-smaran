"""How the reading of a scan comes into its book: from `data/scans/`, as Sarvam gave it, with the pages that people typed beside it. Nobody is paid and no page is asked for."""

import hashlib
import json
from dataclasses import replace

import pytest

from book.books import BOOKS
from book.fetch import fetch_scan
from book.sarvam import Plain
from book.scanned import page_file

BOOK = BOOKS["koti_chennaya"]


def wiki(asked):
    def get(api, titles):
        asked.append((api, titles))
        return {"query": {"pages": [{"title": title, "revisions": [{"revid": 5, "timestamp": "then", "slots": {"main": {"content": f"typed {title}"}}}]} for title in titles]}}

    return get


def a_scan(folder, scan=b"the scan", pages=6):
    """A folder of data/scans, as the reading of a file is kept, and the book that is made of its first five pages."""
    name = hashlib.sha256(scan).hexdigest()[:12]
    there = folder / "data" / "scans" / name
    (there / "read").mkdir(parents=True)
    (there / "scan.pdf").write_bytes(scan)
    for number in range(1, pages + 1):
        (there / "read" / f"page_{number:03d}.json").write_text(f'{{"page_num":{number},"created_at":"a day","blocks":[]}}', encoding="utf-8")
    return replace(BOOK, folder=folder / "book", scanned=replace(BOOK.scanned, scan=name))


def test_the_pages_that_the_book_is_made_of_are_brought_as_they_came_and_no_other(tmp_path):
    book, asked = a_scan(tmp_path), []
    fetch_scan(book, tmp_path / "data", get=wiki(asked))
    assert sorted(path.name for path in (book.folder / "source").glob("page_*")) == [f"page_{number:03d}.json" for number in range(1, 6)]
    assert page_file(book.folder, 5).read_text(encoding="utf-8") == '{"page_num":5,"created_at":"a day","blocks":[]}'


def test_what_is_kept_says_which_file_was_read_and_when(tmp_path):
    book = a_scan(tmp_path)
    fetch_scan(book, tmp_path / "data", get=wiki([]))
    kept = json.loads((book.folder / "source" / "pages.json").read_text(encoding="utf-8"))
    assert kept["scan"] == {"sha256": hashlib.sha256(b"the scan").hexdigest(), "bytes": 8} and kept["page_001"] == {"read": "a day"}


def test_the_typed_pages_come_in_one_request_and_lie_apart(tmp_path):
    book, asked = a_scan(tmp_path), []
    fetch_scan(book, tmp_path / "data", get=wiki(asked))
    assert len(asked) == 1 and asked[0][0] == "https://kn.wikisource.org/w/api.php"
    assert asked[0][1] == ["ಕೋಟಿ ಚೆನ್ನಯ", *(f"ಪುಟ:ಕೋಟಿ ಚೆನ್ನಯ-ಪಂಜೆ ಮಂಗೇಶರಾವ್.pdf/{number}" for number in ("೧೦", "೧೧", "೧೨", "೧೩", "೧೪"))]
    assert (book.folder / "source" / "typed" / "14.wikitext").read_text(encoding="utf-8") == f"typed {asked[0][1][-1]}"
    assert json.loads((book.folder / "source" / "typed" / "pages.json").read_text(encoding="utf-8"))["10"]["revision"] == 5


def test_a_scan_that_is_not_here_or_is_another_file_is_said_plainly(tmp_path):
    book = a_scan(tmp_path)
    with pytest.raises(Plain, match="no reading of page 1"):
        fetch_scan(book, tmp_path / "elsewhere", get=wiki([]))
    (tmp_path / "data" / "scans" / book.scanned.scan / "scan.pdf").write_bytes(b"another file")
    with pytest.raises(Plain, match="another file"):
        fetch_scan(book, tmp_path / "data", get=wiki([]))
    assert not (book.folder / "source").exists()


def test_the_real_reading_is_of_the_file_that_the_table_names():
    kept = json.loads((BOOK.folder / "source" / "pages.json").read_text(encoding="utf-8"))
    assert kept["scan"] == {"sha256": "50d8abf351c0b91b8a33277091d6bcbeecbfd63a1a78c2f9c58954ea7fd863d9", "bytes": 1742794} and BOOK.scanned.scan == "50d8abf351c0"
    assert list(kept) == ["scan", *(f"page_{number:03d}" for number in range(1, 10))] and {kept[page]["read"][:10] for page in list(kept)[1:]} == {"2026-12-27"}
    typed = json.loads((BOOK.folder / "source" / "typed" / "pages.json").read_text(encoding="utf-8"))
    assert list(typed) == ["title", "10", "11", "12", "13", "14", "15", "16", "17", "18"] and all(page["revision"] for page in typed.values())
