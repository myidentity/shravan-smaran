"""Fetch a book's pages from Marathi Wikibooks, as they are, through MediaWiki's own API. Free.

    python -m book.fetch               (Night One)
    python -m book.fetch --night 2

One request a page, 1.5 seconds apart: Wikimedia refuses bursts. What comes is written down untouched, with the
page's revision number and date; no hand edits it afterwards. What is kept of the other nights stays, and so does the
contents page: it is asked for only while it is not there.
"""

import argparse
import json
import re
import sys
import time

import httpx

from book.cut import FOLDER, name_of
from book.sarvam import Plain, run_plainly, tell

API = "https://mr.wikibooks.org/w/api.php"
CLIENT_NAME = "shravan-smaran-book-fetcher/1.0"
SECONDS_BETWEEN_PAGES = 1.5

BOOK = "श्यामची आई"  # Shyamchi Aai

# A night's page is named "<the book>/रात्र <which>", and the contents list the nights in their order.
NIGHT = "रात्र"
LISTED = re.compile(r"^\*\s*\[\[(?P<page>[^\]|]+)\|(?P<label>[^\]]+)\]\]", re.MULTILINE)


def get_page(title):
    """One page's newest revision, as MediaWiki's API gives it."""
    question = {
        "action": "query",
        "prop": "revisions",
        "rvprop": "ids|timestamp|content",
        "rvslots": "main",
        "titles": title,
        "format": "json",
        "formatversion": "2",
    }
    try:
        answer = httpx.get(API, params=question, headers={"User-Agent": CLIENT_NAME}, timeout=30)
        answer.raise_for_status()
    except httpx.HTTPError as problem:
        raise Plain(f"Wikibooks did not give the page {title} ({type(problem).__name__}).") from None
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


def main(argv=None):
    parser = argparse.ArgumentParser(prog="python -m book.fetch", description="Fetch Shyamchi Aai from Wikibooks.")
    parser.add_argument("--night", type=int, action="append", help="which night (may be repeated); night 1 if left out")
    args = parser.parse_args(argv)

    def fetch():
        for name, page in fetch_book(BOOK, nights=args.night or [1], folder=FOLDER).items():
            tell(f"{name}: {page['page']}, revision {page['revision']} of {page['revision_date']}")

    return run_plainly(fetch)


if __name__ == "__main__":
    sys.exit(main())
