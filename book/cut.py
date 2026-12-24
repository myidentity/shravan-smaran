"""Cut Night One into numbered lines, once. Free.

    python -m book.cut

The rule of the cut:

1. Line 1 is the night's title. After it comes one sentence a line, in the book's order.
2. A sentence ends at its full stop, question mark or exclamation mark (or several of them together). A quotation
   mark that touches the stop closes the speech and stays with the sentence; one that comes after a space opens
   the next.
3. So a question or a cry inside a speech is a line of its own, and so are the words after it that say who spoke.
4. The end of a paragraph ends the line, with a stop or without one (one paragraph ends in a colon).
5. A dash, a comma or a semicolon never ends a line.
6. The words, the spelling and the quotation marks stay as the page has them, also where a mark is missing or of
   the other kind. Only the wiki's markup goes, and a run of spaces becomes one.

The result is written to `night-01.mr.tsv` (the number, a tab, the sentence) and is FROZEN: everything else in the
app points at these numbers. A test cuts the page again and must get the same file byte for byte.
"""

import re
import sys
from pathlib import Path

from book.sarvam import Plain, run_plainly, tell

FOLDER = Path(__file__).parent / "shyamchi_aai"
SOURCE = FOLDER / "source" / "night-01.wikitext"
FROZEN = FOLDER / "night-01.mr.tsv"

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


def numbered(lines):
    """Lines as rows: the number, a tab, the text."""
    return "".join(f"{number}\t{line}\n" for number, line in enumerate(lines, start=1))


def read_rows(text):
    """Rows back into {number: text}."""
    rows = (row.split("\t", 1) for row in text.splitlines() if row)
    return {int(number): line for number, line in rows}


def main():
    def freeze():
        lines = cut(SOURCE.read_text(encoding="utf-8"))
        rows = numbered(lines)
        if FROZEN.exists() and FROZEN.read_text(encoding="utf-8") != rows:
            raise Plain(f"{FROZEN.name} is frozen and this cut differs from it, so nothing was written.")
        FROZEN.write_text(rows, encoding="utf-8")
        tell(f"{FROZEN.name}: {len(lines)} lines.")

    return run_plainly(freeze)


if __name__ == "__main__":
    sys.exit(main())
