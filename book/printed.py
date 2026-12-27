"""A book that stands on Wikisource as the pages of a printing: its pages joined to one text again, and that text cut into lines. Free.

`python -m book.fetch --book hungry_stones` brings the pages, `python -m book.cut --book hungry_stones` cuts them. The rule:

1. Of the markup only this goes: whatever a printed page has at its head and foot (`<noinclude>`), `{{gap}}` and `{{nop}}`, the frame round the title, and
   the byte-order mark.
2. The pages are joined as somebody reads them: a sentence runs on from one page to the next. A word that the end of a page broke at a hyphen is one word
   again and the hyphen goes; it stays where the book writes that very word with a hyphen on another page too.
3. One sentence is one line. It ends at its danda, full stop, question mark or exclamation mark, with the quotation mark that touches it; so does the end
   of a paragraph.
4. A sentence of more than 160 letters is cut in two: after a semicolon, a dash or a comma, whichever stands nearest its middle; where it has none, before
   one of the words of `CUT_BEFORE`. A piece that is still longer is cut again in the same way. One without any such place stays whole.
5. The words, the spelling and every mark stay as the page has them, also where a stop is missing. Nothing is put right.
"""

import re

from book.sarvam import Plain

HEAD_AND_FOOT = re.compile(r"<noinclude>.*?</noinclude>", re.DOTALL)
INDENT = re.compile(r"\{\{(?:gap|nop)\}\}")
FRAME = re.compile(r"\{\{(?:কেন্দ্র|x-larger)\|([^{}]*)\}\}")
BYTE_ORDER_MARK = "\ufeff"
BROKEN_WORD = re.compile(r"\S+-$")
AS_FAR = 4  # letters of its second half by which a broken word is known again on another page: an ending may differ

SENTENCE = re.compile(r".+?(?:[।.?!]+['\"’”]*(?=\s|$)|$)")
MOST_LETTERS = 160
MARK = re.compile(r"[;,]?—|[;,](?!—)")
# "and", "then"; and "as much as I": there the printing has lost its stop, and two sentences stand in one
CUT_BEFORE = re.compile(r"(?<= )(?:এবং|তখন|আমি যতটা)(?= )")


def file_of(folder, page):
    """Where a page of the printing is kept as it came."""
    return folder / "source" / f"{page}.wikitext"


def without_markup(page):
    text = INDENT.sub("", HEAD_AND_FOOT.sub("", page)).replace(BYTE_ORDER_MARK, "")
    while (inside := FRAME.sub(r"\1", text)) != text:
        text = inside
    return text


def joined(pages):
    """The pages as one text."""
    pages = [without_markup(page) for page in pages]
    text = pages[0]
    for page in pages[1:]:
        broken = BROKEN_WORD.search(text)
        if broken:
            stays = any(broken[0] + page[:AS_FAR] in other for other in pages)
            text = (text if stays else text[:-1]) + page
        else:
            text += ("" if text.endswith("\n") else " ") + page
    return text


def sentences_of(pages):
    """The sentences of the pages, the title first."""
    return sentences_in(joined(pages))


def sentences_in(text):
    """The sentences of a text that has each paragraph on a line of its own."""
    paragraphs = (" ".join(paragraph.split()) for paragraph in text.splitlines())
    return [sentence.strip() for paragraph in paragraphs if paragraph for sentence in SENTENCE.findall(paragraph)]


def pieces_of(sentence):
    """The lines of one sentence: itself, or what it is cut into where it is too long to be read at one glance."""
    if len(sentence) <= MOST_LETTERS:
        return [sentence]
    places = [mark.end() for mark in MARK.finditer(sentence) if mark.end() < len(sentence)] or [word.start() for word in CUT_BEFORE.finditer(sentence)]
    if not places:
        return [sentence]
    middle = min(places, key=lambda place: abs(place - len(sentence) / 2))
    return [*pieces_of(sentence[:middle].strip()), *pieces_of(sentence[middle:].strip())]


def lines_of_a_printing(pages, taken):
    """The lines of what is taken of it."""
    return lines_taken(sentences_of(pages), taken)


def lines_taken(sentences, taken):
    """The lines of those sentences that are taken."""
    if len(sentences) < taken.last:
        raise Plain(f"The pages have {len(sentences)} sentences, and sentence {taken.last} is to be the last one taken.")
    lines = [piece for sentence in sentences[taken.first - 1 : taken.last] for piece in pieces_of(sentence)]
    if len(lines) != len(taken.lines):
        raise Plain(f"The cut gives {len(lines)} lines, and the table of the books has {len(taken.lines)}.")
    return lines
