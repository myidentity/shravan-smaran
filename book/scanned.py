"""A book that was read from the scan of its printing: the blocks that Sarvam found on its pages joined to one text, and that text cut into lines. Free.

`python -m book.fetch --book koti_chennaya` brings the reading, `python -m book.cut --book koti_chennaya` cuts it. What no code can know stands in a table that
is written with the scan beside it: `night-01.scan.json` in the book's folder, and one of its own for each milestone after it. The rule:

1. Only the blocks that the table names are in the text, in the order in which they are read. One that Sarvam tagged as the head or the foot of a page or as its
   number is refused even if it is named, and so is a table that passes over any other block without saying why it is left out.
2. The printing breaks a word at the end of a line and puts no hyphen. So the end of a line is a space, but where the table says that the word goes on: over the
   end of a page too, where a row names the last line of a block that runs on.
3. A block ends its paragraph, but where the table says that the sentence runs on into the next one.
4. A sentence is one line, and one of more than 160 letters is cut, both as `book/printed.py` does it.
5. What is put right is a row of the table: the block, the words as they were read, the words as they stand, whose slip it was, and why. Words that do not stand
   in the block exactly once are refused. Nothing else changes: an old spelling is no slip.
"""

import json

from book.books import name_of
from book.printed import lines_taken, sentences_in
from book.sarvam import Plain

NOT_THE_TEXT = ("header", "footer", "page-number")


def table_file(folder, night):
    return folder / f"{name_of(night)}.scan.json"


def read_table(book, night):
    return json.loads(table_file(book.folder, night).read_text(encoding="utf-8"))


def page_file(folder, number):
    """Where the reading of one page of the scan is kept as it came."""
    return folder / "source" / f"page_{number:03d}.json"


def blocks_in(pages):
    """{its name: the block} of these pages, in the order in which they are read."""
    return {block["block_id"]: block for page in pages for block in sorted(page["blocks"], key=lambda block: block["reading_order"])}


def _must_be_whole(blocks, table):
    """Refuses a table that names what is no text of the book, or that loses a block without a word."""
    named, order = table["blocks"], list(blocks)
    for name in named:
        if name not in blocks:
            raise Plain(f"The reading has no block {name}.")
        if blocks[name]["layout_tag"] in NOT_THE_TEXT:
            raise Plain(f"Block {name} is a {blocks[name]['layout_tag']} of its page and no text of the book.")
    if [name for name in order if name in named] != named:
        raise Plain("The table does not name its blocks once each and in the order in which they are read.")
    for name in order[: order.index(named[-1])]:
        if name not in named and name not in table["left_out"] and blocks[name]["layout_tag"] not in NOT_THE_TEXT:
            raise Plain(f"The table passes over block {name}: it is to be taken, or left out with a reason.")
    for row in (*table["goes_on"], *table["put_right"]):
        if row["block"] not in named:
            raise Plain(f"A row of the table is about block {row['block']}, which is not taken.")
    for one, then in table["runs_on"]:
        if one not in named or named.index(one) + 1 >= len(named) or named[named.index(one) + 1] != then:
            raise Plain(f"The table lets block {one} run on into {then}, which does not follow it.")


def _rows(table, what, name):
    """The rows of the table that are about this block."""
    return [row for row in table[what] if row["block"] == name]


def _joined(name, blocks, table):
    """The printed lines of a block as one text. A space stands at its end where it runs on into the next one, but where the table says that its last word goes on there."""
    first, *others = (" ".join(line.split()) for line in blocks[name]["text"].splitlines())
    goes_on, text = {row["line"]: row["word"] for row in _rows(table, "goes_on", name)}, first
    then = next((then for one, then in table["runs_on"] if one == name), None)
    after = [" ".join(blocks[then]["text"].split())] if then else []
    for number, line in enumerate([*others, *after], start=1):
        word = goes_on.pop(number, None)
        if word is not None and text.split()[-1] + line.split()[0] != word:
            raise Plain(f"At the end of line {number} of block {name} the two halves do not give {word}.")
        text += "" if word is not None else " "
        text += line if number <= len(others) else ""
    if goes_on:
        raise Plain(f"Block {name} has no word that goes on after line {next(iter(goes_on))}.")
    return text


def _put_right(name, text, rows):
    for row in rows:
        if text.count(row["read"]) != 1:
            raise Plain(f"{row['read']} does not stand in block {name} exactly once.")
        text = text.replace(row["read"], row["stands"])
    return text


def paragraphs_of(pages, table):
    """{the names of its blocks: the text} of each paragraph."""
    blocks = blocks_in(pages)
    _must_be_whole(blocks, table)
    paragraphs, runs_on = {}, {one for one, _ in table["runs_on"]}
    before, text = (), ""
    for name in table["blocks"]:
        before, text = (*before, name), text + _put_right(name, _joined(name, blocks, table), _rows(table, "put_right", name))
        if name not in runs_on:
            paragraphs[before] = text
            before, text = (), ""
    return paragraphs


def _without_spaces(text):
    return "".join(text.split())


def where_lines_begin(pages, table, lines):
    """{the number of a line: the block in which it begins}. `lines`: {number: line} as the table cuts them out of these pages."""
    blocks, ends, so_far = blocks_in(pages), [], 0
    for name in table["blocks"]:
        so_far += len(_without_spaces(_put_right(name, _joined(name, blocks, table), _rows(table, "put_right", name))))
        ends.append((so_far, name))
    found, letters = {}, 0
    for number, line in lines.items():
        found[number] = next(name for end, name in ends if letters < end)
        letters += len(_without_spaces(line))
    return found


def lines_of_a_scan(pages, table, taken):
    """The lines of what is taken of it."""
    return lines_taken(sentences_in("\n".join(paragraphs_of(pages, table).values())), taken)
