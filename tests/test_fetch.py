import json

import pytest

from book.fetch import CLIENT_NAME, fetch_book, nights_in
from book.sarvam import Plain

CONTENTS = """{{header}}
* [[A Book/Beginning|Beginning]]
* [[A Book/रात्र पहिली|रात्र पहिली : one title]]
* [[A Book/रात्र दुसरी|रात्र दुसरी : another-title]] 
== See also ==
*[[Another Book]]
"""


def answer(title, text, revision=7):
    page = {
        "title": title,
        "revisions": [{"revid": revision, "timestamp": "2026-09-06T17:07:47Z", "slots": {"main": {"content": text}}}],
    }
    return {"query": {"pages": [page]}}


class Wiki:
    def __init__(self, pages):
        self.pages = pages
        self.log = []

    def get(self, title):
        self.log.append(title)
        return answer(title, self.pages[title])

    def sleep(self, seconds):
        self.log.append(seconds)


def test_the_nights_are_found_by_their_place_not_by_their_title():
    nights = nights_in(CONTENTS)
    assert [(n["night"], n["page"], n["title"]) for n in nights] == [
        (1, "A Book/रात्र पहिली", "one title"),
        (2, "A Book/रात्र दुसरी", "another-title"),
    ]


def test_a_page_is_kept_as_it_came_with_its_revision(tmp_path):
    raw = "'''first''' line\n\n[[x|y]]  \n"
    wiki = Wiki({"A Book": CONTENTS, "A Book/रात्र पहिली": raw})
    fetch_book("A Book", nights=[1], folder=tmp_path, get=wiki.get, sleep=wiki.sleep)
    assert (tmp_path / "source" / "contents.wikitext").read_text(encoding="utf-8") == CONTENTS
    assert (tmp_path / "source" / "night-01.wikitext").read_text(encoding="utf-8") == raw
    kept = json.loads((tmp_path / "source" / "pages.json").read_text(encoding="utf-8"))
    assert kept["night-01"]["revision"] == 7
    assert kept["night-01"]["revision_date"] == "2026-09-06T17:07:47Z"
    titles = json.loads((tmp_path / "nights.json").read_text(encoding="utf-8"))
    assert [t["title"] for t in titles] == ["one title", "another-title"]


def test_one_request_a_page_and_a_pause_between_them(tmp_path):
    wiki = Wiki({"A Book": CONTENTS, "A Book/रात्र पहिली": "x"})
    fetch_book("A Book", nights=[1], folder=tmp_path, get=wiki.get, sleep=wiki.sleep)
    assert wiki.log == ["A Book", 1.5, "A Book/रात्र पहिली"]


def test_a_page_that_is_not_there_is_said_plainly(tmp_path):
    missing = {"query": {"pages": [{"title": "A Book", "missing": True}]}}
    with pytest.raises(Plain, match="A Book"):
        fetch_book("A Book", nights=[1], folder=tmp_path, get=lambda title: missing, sleep=lambda s: None)


def test_the_client_names_no_person():
    assert "@" not in CLIENT_NAME and "http" not in CLIENT_NAME
