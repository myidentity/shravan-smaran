"""Cut a night's page into numbered lines, once. Free.

    python -m book.cut               (Night One)
    python -m book.cut --night 2

The rule of the cut:

1. The page's first sentence is the night's title. After it comes one sentence a line, in the book's order.
2. A sentence ends at its full stop, question mark or exclamation mark (or several of them together). A quotation
   mark that touches the stop closes the speech and stays with the sentence; one that comes after a space opens
   the next.
3. So a question or a cry inside a speech is a line of its own, and so are the words after it that say who spoke.
4. The end of a paragraph ends the line, with a stop or without one (one paragraph ends in a colon).
5. A dash, a comma or a semicolon never ends a line.
6. The words, the spelling and the quotation marks stay as the page has them, also where a mark is missing or of
   the other kind. Only the wiki's markup goes, and a run of spaces becomes one.
7. `TAKEN` says which sentences of a page are in the app. Only they get numbers, and those go on from one night to the
   next: one row of numbers for the whole book. The other sentences of the page are in no file of lines.

The result is written to `night-01.mr.tsv` or `night-02.mr.tsv` (the number, a tab, the sentence) and is FROZEN:
everything else in the app points at these numbers. A test cuts the page again and must get the same file byte for byte.
"""

import argparse
import re
import sys
from dataclasses import dataclass
from pathlib import Path

from book.sarvam import Plain, run_plainly, tell

FOLDER = Path(__file__).parent / "shyamchi_aai"


@dataclass(frozen=True)
class Taken:
    """What of a night's page is in the app."""

    first: int  # the sentence of the page it begins with, the title being the first
    last: int  # and the one that ends it
    line: int  # the number that `first` has as a line of the book

    @property
    def lines(self):
        return range(self.line, self.line + self.last - self.first + 1)


# Night One is taken whole. Of Night Two only the way to the wedding, by boat: from "what happened about Akka's wedding?" to the end of the page.
TAKEN = {1: Taken(first=1, last=354, line=1), 2: Taken(first=112, last=220, line=355)}


def name_of(night):
    """How the names of a night's files begin."""
    return f"night-{night:02d}"


def source_file(night=1):
    return FOLDER / "source" / f"{name_of(night)}.wikitext"


def frozen_file(night=1):
    return FOLDER / f"{name_of(night)}.mr.tsv"


SOURCE, FROZEN = source_file(), frozen_file()

TEMPLATE = re.compile(r"\{\{.*?\}\}", re.DOTALL)
CATEGORY = re.compile(r"\[\[वर्ग:[^\]]*\]\]")
LINK = re.compile(r"\[\[(?:[^\]|]*\|)?([^\]]*)\]\]")
BOLD_OR_ITALIC = re.compile(r"'{2,}")

SENTENCE = re.compile(r".+?(?:[.?!]+['\"]*(?=\s|$)|$)")


def plain_text(page):
    """The page without the wiki's markup."""
    text = LINK.sub(r"\1", CATEGORY.sub("", TEMPLATE.sub("", page)))
    return BOLD_OR_ITALIC.sub("", text)


def cut(page):
    """The page's sentences, the title first."""
    paragraphs = (" ".join(paragraph.split()) for paragraph in plain_text(page).splitlines())
    return [sentence.strip() for paragraph in paragraphs if paragraph for sentence in SENTENCE.findall(paragraph)]


def numbered(lines, first=1):
    """Lines as rows: the number, a tab, the text."""
    return "".join(f"{number}\t{line}\n" for number, line in enumerate(lines, start=first))


def rows_of(page, taken):
    """The rows of what is taken of a page."""
    sentences = cut(page)
    if len(sentences) < taken.last:
        raise Plain(f"The page has {len(sentences)} sentences, and sentence {taken.last} is to be the last one taken.")
    return numbered(sentences[taken.first - 1 : taken.last], taken.line)


def read_rows(text):
    """Rows back into {number: text}."""
    rows = (row.split("\t", 1) for row in text.splitlines() if row)
    return {int(number): line for number, line in rows}


def main(argv=None):
    parser = argparse.ArgumentParser(prog="python -m book.cut", description="Cut a night into numbered lines.")
    parser.add_argument("--night", type=int, default=1, choices=list(TAKEN), help="which night; 1 if left out")
    night = parser.parse_args(argv).night
    source, frozen, taken = source_file(night), frozen_file(night), TAKEN[night]

    def freeze():
        if not source.exists():
            raise Plain(f"There is no {source.name} yet: run book.fetch --night {night} first.")
        rows = rows_of(source.read_text(encoding="utf-8"), taken)
        if frozen.exists() and frozen.read_text(encoding="utf-8") != rows:
            raise Plain(f"{frozen.name} is frozen and this cut differs from it, so nothing was written.")
        frozen.write_text(rows, encoding="utf-8")
        tell(f"{frozen.name}: {len(taken.lines)} lines, {taken.lines[0]} to {taken.lines[-1]}.")

    return run_plainly(freeze)


if __name__ == "__main__":
    sys.exit(main())
