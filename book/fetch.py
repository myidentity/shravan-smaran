"""Fetch a book's pages, as they are, through MediaWiki's own API: the first book's from Marathi Wikibooks, the second's from Bengali Wikisource. The third
book's come out of the reading of its scan, which lies in data/scans/ (`book/scanned.py`), and as people typed them from Kannada Wikisource. Free.

    python -m book.fetch                         (Night One)
    python -m book.fetch --night 2
    python -m book.fetch --book hungry_stones    (all pages of the printing, in one request)
    python -m book.fetch --book koti_chennaya    (the pages of the reading that its first milestone is made of; with --night 2 those of its second)

One request a page, 1.5 seconds apart: Wikimedia refuses bursts. What comes is written down untouched, with the
page's revision number and date; no hand edits it afterwards. What is kept of the other nights stays, and so does the
contents page: it is asked for only while it is not there.
"""

import argparse
import hashlib
import json
import re
import sys
import time

import httpx

from book.books import BOOKS, FIRST, name_of
from book.ledger import DATA
from book.printed import file_of
from book.sarvam import Plain, run_plainly, tell
from book.scanned import page_file

API = "https://mr.wikibooks.org/w/api.php"
CLIENT_NAME = "shravan-smaran-book-fetcher/1.0"
SECONDS_BETWEEN_PAGES = 1.5

BOOK = "श्यामची आई"  # Shyamchi Aai

# A night's page is named "<the book>/रात्र <which>", and the contents list the nights in their order.
NIGHT = "रात्र"
LISTED = re.compile(r"^\*\s*\[\[(?P<page>[^\]|]+)\|(?P<label>[^\]]+)\]\]", re.MULTILINE)


def get_page(title):
    """One page's newest revision, as MediaWiki's API gives it."""
    return get_pages(API, [title], "Wikibooks")


def get_pages(api, titles, site="Wikisource"):
    """The newest revision of up to fifty pages, in one request."""
    question = {
        "action": "query",
        "prop": "revisions",
        "rvprop": "ids|timestamp|content",
        "rvslots": "main",
        "titles": "|".join(titles),
        "format": "json",
        "formatversion": "2",
    }
    try:
        answer = httpx.get(api, params=question, headers={"User-Agent": CLIENT_NAME}, timeout=30)
        answer.raise_for_status()
    except httpx.HTTPError as problem:
        raise Plain(f"{site} did not give the page {titles[0]} ({type(problem).__name__}).") from None
    return answer.json()


def nights_in(contents):
    """The nights the contents page lists, in its order: the first listed is night 1, however its title is spelled."""
    listed = [m for m in LISTED.finditer(contents) if m["page"].split("/")[-1].startswith(NIGHT)]
    return [
        {"night": place, "page": m["page"].strip(), "title": m["label"].split(":", 1)[-1].strip()}
        for place, m in enumerate(listed, start=1)
    ]


def _read(answer, title):
    page = answer["query"]["pages"][0]
    if "revisions" not in page:
        raise Plain(f"Wikibooks has no page named {title}.")
    return _in(page)


def _in(page):
    """What a page says, and which page and revision it is."""
    revision = page["revisions"][0]
    about = {"page": page["title"], "revision": revision["revid"], "revision_date": revision["timestamp"]}
    return revision["slots"]["main"]["content"], about


def _write_json(path, content):
    path.write_text(json.dumps(content, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def fetch_book(title, nights, folder, get=get_page, sleep=time.sleep):
    """Write the pages of `nights` into `folder`, and the contents page with the list of nights if they are not there yet. Says of what it fetched
    which page and revision it is."""
    source, fetched = folder / "source", {}
    source.mkdir(parents=True, exist_ok=True)
    contents, kept = source / "contents.wikitext", source / "pages.json"
    if not contents.exists():
        text, fetched["contents"] = _read(get(title), title)
        contents.write_text(text, encoding="utf-8")
        _write_json(folder / "nights.json", nights_in(text))
    listed = nights_in(contents.read_text(encoding="utf-8"))
    if max(nights) > len(listed):
        raise Plain(f"The contents page lists {len(listed)} nights; night {max(nights)} is not among them.")
    for night in nights:
        sleep(SECONDS_BETWEEN_PAGES)
        page, name = listed[night - 1]["page"], name_of(night)
        text, fetched[name] = _read(get(page), page)
        (source / f"{name}.wikitext").write_text(text, encoding="utf-8")
    before = json.loads(kept.read_text(encoding="utf-8")) if kept.exists() else {}
    _write_json(kept, before | fetched)
    return fetched


def fetch_printing(book, get=get_pages):
    """Write every page of a printing into the book's `source/`, and the page that puts them together. All of them, or none. Says the same of each."""
    return _fetch_pages(book.printed, _titles(book.printed, book.printed.pages), book.folder / "source", get)


def _titles(printed, pages):
    """{what its file is called by: its title} of the page that puts them together, and of these pages of the printing."""
    return {"title": printed.title} | {str(number): printed.page.format(str(number).translate(str.maketrans("0123456789", printed.digits))) for number in pages}


def _fetch_pages(printed, titles, into, get):
    there = {page["title"]: page for page in get(printed.api, [*titles.values()])["query"]["pages"] if "revisions" in page}
    if missing := [title for title in titles.values() if title not in there]:
        raise Plain(f"Wikisource has no page named {missing[0]}.")
    fetched = {}
    for name, title in titles.items():
        text, fetched[name] = _in(there[title])
        into.mkdir(parents=True, exist_ok=True)
        (into / file_of(into, name).name).write_text(text, encoding="utf-8")
    _write_json(into / "pages.json", _kept(into) | fetched)
    return fetched


def _kept(source):
    """What `pages.json` says of the pages that are there already."""
    file = source / "pages.json"
    return json.loads(file.read_text(encoding="utf-8")) if file.exists() else {}


def fetch_scan(book, data=DATA, get=get_pages, nights=(1,)):
    """Write the pages of the reading that these nights are made of into its `source/`, letter for letter as Sarvam gave them, and into `source/typed/` the same
    pages as people typed them. A page that is there already is not touched, nor what is said of it. Says which file was read, and when."""
    there = data / "scans" / book.scanned.scan
    read = {number: there / "read" / f"page_{number:03d}.json" for night in nights for number in book.scanned.pages[night]}
    if missing := [number for number, file in read.items() if not file.exists()]:
        raise Plain(f"There is no reading of page {missing[0]} in {there}.")
    scan = (there / "scan.pdf").read_bytes()
    if not (sha := hashlib.sha256(scan).hexdigest()).startswith(book.scanned.scan):
        raise Plain(f"The scan in {there} is another file than the one that was read.")
    source, typed_in, printed = book.folder / "source", book.folder / "source" / "typed", book.scanned.typed
    titles = _titles(printed, [number for night in nights for number in printed.pages[night]])
    asked = {name: title for name, title in titles.items() if not (typed_in / file_of(typed_in, name).name).exists()}
    typed = _fetch_pages(printed, asked, typed_in, get) if asked else {}
    kept = {"scan": {"sha256": sha, "bytes": len(scan)}} | _kept(source)
    for number, file in read.items():
        if not page_file(book.folder, number).exists():
            page = file.read_text(encoding="utf-8")
            page_file(book.folder, number).write_text(page, encoding="utf-8")
            kept[f"page_{number:03d}"] = {"read": json.loads(page)["created_at"]}
    _write_json(source / "pages.json", kept)
    return typed


def main(argv=None):
    parser = argparse.ArgumentParser(prog="python -m book.fetch", description="Fetch a book from Wikibooks or Wikisource.")
    parser.add_argument("--book", default=FIRST.key, choices=list(BOOKS), help=f"which book; {FIRST.key} if left out")
    parser.add_argument("--night", type=int, action="append", help="which night (may be repeated); night 1 if left out")
    args = parser.parse_args(argv)

    def fetch():
        book = BOOKS[args.book]
        if book.scanned:
            got = fetch_scan(book, nights=args.night or [1])
        else:
            got = fetch_printing(book) if book.printed else fetch_book(BOOK, nights=args.night or [1], folder=book.folder)
        for name, page in got.items():
            tell(f"{name}: {page['page']}, revision {page['revision']} of {page['revision_date']}")

    return run_plainly(fetch)


if __name__ == "__main__":
    sys.exit(main())
