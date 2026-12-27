"""What a book needs to be free, held by ONE function for the shelf and for whoever has a scan read: the writer's year, a page that says it, where the text lies, and, where that is
a scan and no page of free texts, what its host says of its rights. On rows that are made up, but for the third book's own."""

import copy
import json

import pytest

from book.sarvam import Plain
from book.shelf import SHELF, load_shelf, rights_fault
from tests.test_shelf import FIRST, SECOND, shelf_of  # noqa: F401 (a fixture)

COMMONS = "https://commons.wikimedia.org/wiki/File:x.pdf"
FROM_A_SCAN = {
    **SECOND, "id": "the_thorn", "died": 1937,
    "source": {**SECOND["source"], "site": "Internet Archive", "address": "https://archive.org/details/x", "rights": "Public domain, says Commons.", "rights_at": COMMONS},
}  # fmt: skip


def with_source(**changes):
    row = copy.deepcopy(FROM_A_SCAN)
    row["source"] |= changes
    return row


def test_a_book_from_a_scan_stands_there_with_what_its_host_says(shelf_of):  # noqa: F811
    assert rights_fault(FROM_A_SCAN) is None and shelf_of(FIRST, SECOND, FROM_A_SCAN).books[2].source["rights"] == "Public domain, says Commons."


@pytest.mark.parametrize("changes", [{"rights": ""}, {"rights": None}, {"rights_at": ""}, {"rights_at": "http://archive.org/x"}, {"rights_at": None}])
def test_without_what_its_host_says_it_is_refused(shelf_of, changes):  # noqa: F811
    assert "rights" in rights_fault(with_source(**changes))
    with pytest.raises(Plain, match="the_thorn.*rights"):
        shelf_of(FIRST, SECOND, with_source(**changes))


@pytest.mark.parametrize("address", ["https://archive.org/details/x", "https://example.org/a.pdf", "https://notwikisource.org/wiki/x", "https://archive.org/?of=wikisource.org"])
def test_every_address_but_those_of_free_texts_needs_it(address):
    """Nobody has to say that a text is a scan: what does not lie among free texts is held to it."""
    row = with_source(address=address)
    del row["source"]["rights"]
    assert "rights" in rights_fault(row)


@pytest.mark.parametrize("address", ["https://kn.wikisource.org/wiki/x", "https://wikisource.org/wiki/x", "https://mr.wikibooks.org/wiki/x", "https://www.gutenberg.org/ebooks/11"])
def test_a_text_that_lies_among_free_texts_needs_none(address):
    row = with_source(address=address)
    del row["source"]["rights"], row["source"]["rights_at"]
    assert rights_fault(row) is None


@pytest.mark.parametrize(
    ("way", "to", "says"),
    [(("died",), 1966, "1965 or earlier"), (("died",), "1937", "1965 or earlier"), (("died",), None, "1965 or earlier"), (("free",), {}, "why it is free"), (("free", "address"), "x", "why it is free"),
     (("source", "address"), "", "no source"), (("source",), None, "no source")],
)  # fmt: skip
def test_the_rest_of_its_proof_is_held_by_the_same_function(way, to, says):
    row = copy.deepcopy(FROM_A_SCAN)
    place = row
    for one in way[:-1]:
        place = place[one]
    place[way[-1]] = to
    assert says in rights_fault(row)


def test_the_third_book_says_what_was_seen_on_the_pages_of_its_hosts():
    row = next(one for one in json.loads(SHELF.read_text(encoding="utf-8"))["books"] if one["id"] == "koti_chennaya")
    source = row["source"]
    assert row["died"] == 1937 and source["site"] == "Internet Archive" and source["page"] == "dli.osmania.3186" and source["revision"] == "50d8abf351c0"
    assert "Public domain" in source["rights"] and "names none" in source["rights"] and source["rights_at"].startswith("https://commons.wikimedia.org/wiki/File:")
    assert "77" in source["lies_there"] and "twenty" in source["lies_there"] and load_shelf().books[2].id == "koti_chennaya"
