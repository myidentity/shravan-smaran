"""The pictures of the third book's second milestone: the printed paragraphs again, out of pages 6 to 9. What stands in none of them: that the mother dies and what some said of it, and what
comes after the last line that is here."""

import json

import pytest
from PIL import Image

from book.books import BOOKS
from book.cut import frozen_file, read_rows
from book.pictures import load_pictures, pictures_file
from book.scan_pictures import FOOT, INK, PALE, SIZE, rows_of, without
from book.scanned import blocks_in, page_file, read_table, where_lines_begin

BOOK = BOOKS["koti_chennaya"]
PAGES = [json.loads(page_file(BOOK.folder, number).read_text(encoding="utf-8")) for number in range(6, 10)]
BLOCKS, TABLE = blocks_in(PAGES), read_table(BOOK, 2)
LINES = read_rows(frozen_file(2, BOOK).read_text(encoding="utf-8"))
PICTURES = load_pictures(pictures_file(1, BOOK.folder, 2), 20089, 20152)
THERE = BOOK.folder / "pictures" / "night-02"


def share_of(name, colour, rows):
    part = Image.open(THERE / f"{name}.webp").convert("RGB").crop((0, rows[0], 780, rows[1]))
    seen = part.getcolors(part.width * part.height)
    return sum(many for many, one in seen if all(abs(a - b) <= 40 for a, b in zip(one, colour))) / (part.width * part.height)


def test_one_comes_with_the_first_line_of_each_paragraph_and_none_opens_the_story_a_second_time():
    begins = [20089, 20095, 20104, 20105, 20107, 20111, 20119, 20121, 20123, 20134, 20139, 20142, 20144, 20149]
    rows = rows_of(where_lines_begin(PAGES, TABLE, LINES), TABLE, opens=False)
    assert rows == [(line, f"{place:02d}", name, False) for place, (line, name) in enumerate(zip(begins, TABLE["blocks"]), start=1)]
    assert PICTURES.folder == "night-02" and PICTURES.by_ear == {line: f"{place:02d}" for place, line in enumerate(begins, start=1)} and PICTURES.plates == {20089: "01"}


def test_each_is_there_in_the_size_of_the_others():
    files = sorted(THERE.glob("*.webp"))
    assert [file.stem for file in files] == [f"{number:02d}" for number in range(1, 15)] and {Image.open(file).size for file in files} == {(780, 960)} == {SIZE}


@pytest.mark.parametrize("name", ["01", "02", "06", "09", "14"])
def test_the_paragraph_ends_at_the_foot_in_full_ink(name):
    assert share_of(name, INK, (FOOT - 60, FOOT)) > 0.03


def test_the_mothers_death_and_the_rumour_stand_in_no_picture():
    """The first four printed lines of page 6: they are read as the book has them, and they are not shown, not even palely."""
    row, _ = TABLE["not_pictured"]
    assert (row["block"], row["from"], row["to"]) == ("p6-b2", 1, 4) and row["why"]
    printed = BLOCKS["p6-b2"]["text"].split("\n")
    assert "ಮಾಟದಿಂದ ಸತ್ತು" in printed[3] and "ಆದರೆ ಆ ಪಡುಮಲೆ ಬಲ್ಲಾಳನು" in printed[4]
    page, _ = without(Image.new("L", (1759, 2720), 0), blocks_in([PAGES[0]]), TABLE["not_pictured"])
    box = BLOCKS["p6-b2"]["coordinates"]
    fifth = round(box["y1"] + (box["y2"] - box["y1"]) * 4 / 13)
    assert page.crop((0, box["y1"], 1759, fifth)).getextrema() == (255, 255) and page.getpixel((9, fifth + 2)) == 0
    for name, rows in (("01", (420, 550)), ("02", (0, 60))):
        assert share_of(name, PALE, rows) == 0 == share_of(name, INK, rows), "a gap where they stood"


def test_what_comes_after_the_last_line_stands_in_no_picture():
    row = TABLE["not_pictured"][1]
    assert (row["block"], row["from"], row["to"]) == ("p9-b6", 1, BLOCKS["p9-b6"]["text"].count("\n") + 1) and "p9-b6" not in TABLE["blocks"]
    assert share_of("14", PALE, (FOOT + 20, 960)) == 0 == share_of("14", INK, (FOOT + 20, 960))
