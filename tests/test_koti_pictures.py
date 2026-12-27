"""The pictures of the third book: the printed page itself, a piece of its scan for each paragraph. At which lines they come, that each shows its own paragraph, and what stands in none."""

import json
from dataclasses import replace

import pytest
from PIL import Image

from book import scan_pictures
from book.books import BOOKS
from book.cut import frozen_file, read_rows
from book.pictures import load_pictures, pictures_file
from book.scan_pictures import FOOT, INK, PALE, PAPER, SIZE, picture_of, rows_of, without
from book.scanned import blocks_in, page_file, read_table, where_lines_begin

BOOK = BOOKS["koti_chennaya"]
PAGES = [json.loads(page_file(BOOK.folder, number).read_text(encoding="utf-8")) for number in range(1, 6)]
BLOCKS, TABLE = blocks_in(PAGES), read_table(BOOK, 1)
LINES = read_rows(frozen_file(1, BOOK).read_text(encoding="utf-8"))
BEGINS = where_lines_begin(PAGES, TABLE, LINES)
PICTURES = load_pictures(pictures_file(1, BOOK.folder), 20001, 20088)


def near(colour, other, most=40):
    return all(abs(a - b) <= most for a, b in zip(colour, other))


def share_of(image, colour, rows):
    """How much of these rows of a picture has this colour."""
    part = image.crop((0, rows[0], image.width, rows[1]))
    seen = part.getcolors(part.width * part.height)
    return sum(many for many, one in seen if near(one, colour)) / (part.width * part.height)


def test_every_line_is_known_by_the_paragraph_in_which_it_begins():
    assert [BEGINS[line] for line in (20001, 20006, 20007, 20047, 20048, 20049, 20076, 20088)] == ["p1-b4", "p1-b4", "p1-b5", "p3-b7", "p3-b7", "p4-b2", "p5-b4", "p5-b5"]
    assert set(BEGINS.values()) == set(TABLE["blocks"]) and list(BEGINS) == list(LINES)


def test_a_picture_comes_with_the_first_line_of_each_paragraph_and_one_more_opens_the_story():
    rows = rows_of(BEGINS, TABLE)
    assert len(rows) == 22 and rows[:3] == [(20001, "01", "p1-b4", True), (20004, "02", "p1-b4", False), (20007, "03", "p1-b5", False)] and rows[-1] == (20083, "22", "p5-b5", False)
    assert PICTURES.by_ear == {line: name for line, name, _, _ in rows} and PICTURES.plates == {20001: "01"}, "by eye the story's first page alone"


def test_each_is_there_in_the_size_of_the_others():
    files = sorted((BOOK.folder / "pictures" / "night-01").glob("*.webp"))
    assert [file.stem for file in files] == [f"{number:02d}" for number in range(1, 23)] and {Image.open(file).size for file in files} == {(780, 960)} == {SIZE}


@pytest.mark.parametrize("name", ["04", "13", "18", "21", "22"])
def test_the_paragraph_ends_at_the_foot_in_full_ink_and_what_is_around_it_is_pale(name):
    """What is lower than the foot lies behind the panel of the sheet."""
    image = Image.open(BOOK.folder / "pictures" / "night-01" / f"{name}.webp").convert("RGB")
    assert share_of(image, INK, (FOOT - 60, FOOT)) > 0.03 and share_of(image, INK, (FOOT + 10, 960)) == 0
    assert near(image.getpixel((8, 700)), PAPER, 12)


def test_the_insult_stands_in_no_picture():
    """The seven printed lines around what the minister shouts: they are read, and they are not shown, not even palely."""
    [row] = TABLE["not_pictured"]
    assert (row["block"], row["from"], row["to"]) == ("p5-b4", 7, 13) and "ಬಿಲ್ಲರ ಹೆಣ್ಣೊ" in BLOCKS["p5-b4"]["text"].split("\n")[8]
    page, boxes = without(Image.new("L", (1759, 2720), 0), blocks_in([PAGES[4]]), [row])
    box = BLOCKS["p5-b4"]["coordinates"]
    seventh = round(box["y1"] + (box["y2"] - box["y1"]) * 6 / 13)
    assert page.crop((0, seventh, 1759, box["y2"])).getextrema() == (255, 255) and page.getpixel((9, seventh - 2)) == 0
    assert boxes["p5-b4"]["y2"] == seventh and boxes["p5-b5"] == BLOCKS["p5-b5"]["coordinates"]
    after = Image.open(BOOK.folder / "pictures" / "night-01" / "22.webp").convert("RGB")
    assert share_of(after, PALE, (330, 560)) == 0 == share_of(after, INK, (330, 560)), "a gap where they stood, above the last paragraph"


def test_a_page_drawn_otherwise_shows_its_box_at_the_foot():
    page = Image.new("L", (1560, 2400), 0)
    picture = picture_of(page, {"y1": 1000, "y2": 1200})
    assert picture.size == SIZE and near(picture.getpixel((400, FOOT - 50)), INK, 3) and near(picture.getpixel((400, FOOT - 200)), PALE, 3) and near(picture.getpixel((400, FOOT + 20)), PALE, 3)


@pytest.mark.parametrize(("night", "opens"), [(1, True), (2, False)])
def test_the_command_opens_the_story_with_the_first_milestone_alone(tmp_path, monkeypatch, night, opens):
    """What it makes, out of pages that are all ink: the table that lies in the repo, to the byte. A milestone that does not open the story has no picture more, and none that hangs at the page's title.
    And whatever stands in no picture is gone from its page before a picture is cut from it."""
    book, drawn = replace(BOOK, folder=tmp_path / "book"), []
    (book.folder / "source").mkdir(parents=True)
    for name in (*(f"source/page_{number:03d}.json" for number in BOOK.scanned.pages[night]), f"night-0{night}.scan.json", f"night-0{night}.kn.tsv"):
        (book.folder / name).write_bytes((BOOK.folder / name).read_bytes())
    scan = tmp_path / "data" / "scans" / BOOK.scanned.scan / "scan.pdf"
    scan.parent.mkdir(parents=True)
    scan.touch()
    monkeypatch.setattr(scan_pictures, "chosen", lambda args: (book, night))
    monkeypatch.setattr(scan_pictures, "drawn", lambda *_: Image.new("L", (1759, 2720), 0))
    monkeypatch.setattr(scan_pictures, "picture_of", lambda page, box, begins=None: drawn.append((begins, page.getextrema()[1] == 255)) or Image.new("RGB", (8, 8)))
    assert scan_pictures.main(["--book", BOOK.key, "--night", str(night)], data=tmp_path / "data") == 0
    made, there = (pictures_file(1, folder, night) for folder in (book.folder, BOOK.folder))
    assert made.read_bytes() == there.read_bytes()
    begins, has_a_gap = zip(*drawn)
    assert len(drawn) == {1: 22, 2: 14}[night] and (begins[0] is not None) == opens and begins[1:] == (None,) * (len(drawn) - 1)
    of_a_page = [name[:2] for name in json.loads((book.folder / f"night-0{night}.scan.json").read_text(encoding="utf-8"))["blocks"]]
    assert list(has_a_gap)[opens:] == [page in {1: ("p5",), 2: ("p6", "p9")}[night] for page in of_a_page]


def test_the_command_says_plainly_what_is_missing(tmp_path, capsys):
    assert scan_pictures.main(["--book", "hungry_stones"], data=tmp_path) == 1 and "was not read from a scan" in capsys.readouterr().err
    assert scan_pictures.main(["--book", "koti_chennaya"], data=tmp_path) == 1 and "scan.pdf" in capsys.readouterr().err
