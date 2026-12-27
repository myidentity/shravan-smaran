"""Cut a night's page into numbered lines, once. Free.

    python -m book.cut               (Night One)
    python -m book.cut --night 2
    python -m book.cut --book hungry_stones
    python -m book.cut --book koti_chennaya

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
7. The table of the books says which sentences of a page are in the app. Only they get numbers, and those go on from one night to the
   next: one row of numbers for the whole book. The other sentences of the page are in no file of lines.

The result is written to `night-01.mr.tsv` or `night-02.mr.tsv` (the number, a tab, the sentence) and is FROZEN:
everything else in the app points at these numbers. A test cuts the page again and must get the same file byte for byte.

This is the rule of the first book. One that stands on the pages of a printing has its own (`book/printed.py`), and so has one that was read from a scan
(`book/scanned.py`). What of each night is taken stands in the table of the books (`book/books.py`).
"""

import argparse
import json
import re
import sys

from book.books import FIRST, add_book_arguments, chosen, name_of
from book.printed import file_of, lines_of_a_printing
from book.sarvam import Plain, run_plainly, tell
from book.scanned import lines_of_a_scan, page_file, read_table

FOLDER = FIRST.folder
TAKEN = {number: night.taken for number, night in FIRST.nights.items()}


def source_file(night=1):
    return FOLDER / "source" / f"{name_of(night)}.wikitext"


def frozen_file(night=1, book=FIRST):
    return book.folder / f"{name_of(night)}.{book.original}.tsv"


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


def _rows_of_its_page(night, taken):
    source = source_file(night)
    if not source.exists():
        raise Plain(f"There is no {source.name} yet: run book.fetch --night {night} first.")
    return rows_of(source.read_text(encoding="utf-8"), taken)


def _fetched(files, book, night=1):
    """What stands in them, or a plain refusal where one is not here."""
    if missing := [file for file in files if not file.exists()]:
        raise Plain(f"There is no {missing[0].name} yet: run book.fetch --book {book.key}{f' --night {night}' if night > 1 else ''} first.")
    return [file.read_text(encoding="utf-8") for file in files]


def _rows_of_its_pages(book, taken):
    return numbered(lines_of_a_printing(_fetched([file_of(book.folder, number) for number in book.printed.pages], book), taken), taken.line)


def _rows_of_its_scan(book, night, taken):
    pages = [json.loads(page) for page in _fetched([page_file(book.folder, number) for number in book.scanned.pages[night]], book, night)]
    return numbered(lines_of_a_scan(pages, read_table(book, night), taken), taken.line)


def _rows_again(book, night):
    """The rows of a night, cut from what was fetched."""
    taken = book.nights[night].taken
    if book.scanned:
        return _rows_of_its_scan(book, night, taken)
    return _rows_of_its_pages(book, taken) if book.printed else _rows_of_its_page(night, taken)


def main(argv=None):
    parser = argparse.ArgumentParser(prog="python -m book.cut", description="Cut a night into numbered lines.")
    add_book_arguments(parser)
    args = parser.parse_args(argv)

    def freeze():
        book, night = chosen(args)
        frozen, taken, rows = frozen_file(night, book), book.nights[night].taken, _rows_again(book, night)
        if frozen.exists() and frozen.read_text(encoding="utf-8") != rows:
            raise Plain(f"{frozen.name} is frozen and this cut differs from it, so nothing was written.")
        frozen.write_text(rows, encoding="utf-8")
        tell(f"{frozen.name}: {len(taken.lines)} lines, {taken.lines[0]} to {taken.lines[-1]}.")

    return run_plainly(freeze)


if __name__ == "__main__":
    sys.exit(main())
