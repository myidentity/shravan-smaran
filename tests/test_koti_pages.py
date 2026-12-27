"""The third book has more than one milestone out of one scan: each says which pages it was read from, what was brought for the first stays as it lies, and a word that the printing
breaks over the end of a page is one word where the table says so. And whoever keeps the app is told of the first milestone what she was told before there was a second."""

import hashlib
import json

import pytest

from book.books import BOOKS, Taken
from book.fetch import fetch_scan
from book.sarvam import Plain
from book.scanned import lines_of_a_scan, where_lines_begin
from server.keeper_tells import _cut_of
from tests.test_koti_fetch import a_scan, wiki

BOOK = BOOKS["koti_chennaya"]
TOLD_BEFORE = "5f3897438b6adf0e3db7f4213a523894e3f25e3e1eafa324dcb620c080465a44"  # of everything below, as it was told while the book had one milestone


def test_each_milestone_says_its_own_pages():
    assert {night: list(pages) for night, pages in BOOK.scanned.pages.items()} == {1: [1, 2, 3, 4, 5], 2: [6, 7, 8, 9]}
    assert {night: list(pages) for night, pages in BOOK.scanned.typed.pages.items()} == {1: [10, 11, 12, 13, 14], 2: [15, 16, 17, 18]}


def test_the_keeper_is_told_of_the_first_milestone_what_she_was_told_before():
    said = _cut_of(BOOK)
    assert (said["called"], said["pages"], len(said["lines"]), len(said["put_right"]), len(said["joined"])) == ("Deyi’s medicine", 5, 88, 9, 16)
    whole = json.dumps(said, ensure_ascii=False, sort_keys=True, indent=1)
    assert hashlib.sha256(whole.encode("utf-8")).hexdigest() == TOLD_BEFORE


# What is brought


def test_the_pages_of_a_later_milestone_come_beside_those_that_are_there(tmp_path):
    book, asked = a_scan(tmp_path, pages=9), []
    fetch_scan(book, tmp_path / "data", get=wiki(asked))
    source = book.folder / "source"
    (source / "page_002.json").write_text("what lay there", encoding="utf-8")
    (source / "typed" / "11.wikitext").write_text("and what was typed", encoding="utf-8")
    before = {path: path.read_bytes() for path in source.rglob("*") if path.is_file()}
    got = fetch_scan(book, tmp_path / "data", get=wiki(asked), nights=[2])
    assert asked[1][1] == [f"ಪುಟ:ಕೋಟಿ ಚೆನ್ನಯ-ಪಂಜೆ ಮಂಗೇಶರಾವ್.pdf/{number}" for number in ("೧೫", "೧೬", "೧೭", "೧೮")] and list(got) == ["15", "16", "17", "18"]
    for path, was in before.items():
        assert path.name == "pages.json" or path.read_bytes() == was, path.name
    for lists in (source / "pages.json", source / "typed" / "pages.json"):
        was, now = json.loads(before[lists]), json.loads(lists.read_text(encoding="utf-8"))
        assert len(now) == len(was) + 4 and list(now.items())[: len(was)] == list(was.items())
        assert lists.read_text(encoding="utf-8").startswith(before[lists].decode("utf-8").rstrip("\n}").rstrip()), "its rows of before stay letter for letter"
    assert sorted(path.name for path in source.glob("page_*")) == [f"page_{number:03d}.json" for number in range(1, 10)]


def test_pages_that_are_all_there_are_not_asked_for_again(tmp_path):
    book, asked = a_scan(tmp_path), []
    fetch_scan(book, tmp_path / "data", get=wiki(asked))
    (book.folder / "source" / "page_003.json").write_text("what lay there", encoding="utf-8")
    before = {path: path.read_bytes() for path in (book.folder / "source").rglob("*") if path.is_file()}
    assert fetch_scan(book, tmp_path / "data", get=wiki(asked)) == {} and len(asked) == 1
    assert {path: path.read_bytes() for path in (book.folder / "source").rglob("*") if path.is_file()} == before


# A word over the end of a page


def page(number, *texts):
    return {"page_num": number, "blocks": [{"block_id": f"p{number}-b{place}", "layout_tag": "paragraph", "reading_order": place, "text": text} for place, text in enumerate(texts, start=1)]}


PAGES = [page(1, "One day the wo\nman went to ask for the med"), page(2, "icine. She came back.")]
TAKEN = Taken(first=1, last=2, line=1)


def table(*goes_on, runs_on=(("p1-b1", "p2-b1"),)):
    rows = [{"block": block, "line": line, "word": word} for block, line, word in goes_on]
    return {"blocks": ["p1-b1", "p2-b1"], "left_out": {}, "goes_on": rows, "runs_on": [list(pair) for pair in runs_on], "put_right": []}


IN_IT, OVER_IT = ("p1-b1", 1, "woman"), ("p1-b1", 2, "medicine.")


def test_a_word_goes_on_over_the_end_of_a_page_where_the_table_says_so():
    assert lines_of_a_scan(PAGES, table(IN_IT, OVER_IT), TAKEN) == ["One day the woman went to ask for the medicine.", "She came back."]
    assert where_lines_begin(PAGES, table(IN_IT, OVER_IT), {1: "One day the woman went to ask for the medicine.", 2: "She came back."}) == {1: "p1-b1", 2: "p2-b1"}


def test_without_its_row_it_stays_a_space():
    assert lines_of_a_scan(PAGES, table(IN_IT), TAKEN)[0] == "One day the woman went to ask for the med icine."


def test_its_two_halves_must_give_the_word_and_its_block_must_run_on():
    with pytest.raises(Plain, match="line 2 of block p1-b1 the two halves do not give medicines"):
        lines_of_a_scan(PAGES, table(IN_IT, ("p1-b1", 2, "medicines")), TAKEN)
    with pytest.raises(Plain, match="p1-b1 has no word that goes on after line 2"):
        lines_of_a_scan(PAGES, table(IN_IT, OVER_IT, runs_on=()), TAKEN)
    with pytest.raises(Plain, match="p2-b1 has no word that goes on after line 1"):
        lines_of_a_scan(PAGES, table(IN_IT, ("p2-b1", 1, "back.")), TAKEN)
