"""The pictures of the second book: each is what its program paints, none comes before its line has told of it, and nobody is on them who is not said to
be there."""

import io
import sys
import xml.etree.ElementTree as tree
from contextlib import nullcontext

import pytest
from PIL import Image, ImageChops

from book.night import BOOKS, lines_in
from book.pictures import load_pictures, pictures_file
from book.wash.__main__ import main
from book.wash.bathers import FAIR
from book.wash.make import OF_EVERY_BOOK, a_browser, as_webp, file_of, made, painted, where
from book.wash.travellers import CLERK, SERVANTS, TALKER, YOUNG
from tests.test_wash import AS_GOOD_AS_THE_SAME, apart, opened

BOOK = BOOKS["hungry_stones"]
PICTURES = OF_EVERY_BOOK["hungry_stones"][1]
# Where each stands: nine scenes. The stair before the palace is one of them, though three pictures are on it, and the bath another with two.
SCENES = {"01": "the plain", "02": "the compartment", "03": "the waiting room", "04": "the river in the wood", "05": "the palace over its stair",
    "06": "the bath", "07": "the bath", "08": "the office", "09": "the palace over its stair", "10": "the rooms by night", "11": "the lowest step",
    "12": "the palace over its stair"}
# The line that has told the last thing a picture shows, and words of that line in the book. Before it nobody may see the picture.
TOLD_AT = {
    "01": (10001, "রেলগাড়িতে"),  # the train; how the stranger is dressed comes with the next line, so he is not on it
    "02": (10003, "কথাবার্তা শুনিয়া"),  # the talk; his clothes in the line before
    "03": (10016, "সাড়ে দশটা"),  # the hour on the clock; the waiting room in the line before
    "04": (10023, "শুস্তা নদীটি"),
    "05": (10024, "দেড়শত সোপানময়"),
    "06": (10028, "সেতার কোলে"),  # the fountain alone is told in the line before
    "07": (10029, "ফোয়ারা খেলে না"),
    "08": (10031, "বৃদ্ধকেরাণী"),
    "09": (10034, "ভৃত্যেরা"),
    "10": (10038, "রাত্রে ঘরে ফিরিয়া"),  # that he comes home by night, and so his lamp
    "11": (10046, "মুড়িগুলি"),  # the pebbles under the water; the chair in 10044, the sand in 10045
    "12": (10052, "কেহ নাই"),
}
NOBODY = ("01", "04", "05", "07", "10", "12")  # in the train nobody can be made out; on the others there is nobody
KINSMEN = ("#a87048", "#9a6440")


@pytest.fixture(scope="module")
def browser():
    with a_browser() as one:
        yield one


@pytest.fixture(scope="module")
def table():
    return load_pictures(pictures_file(1, BOOK.folder), 10001, 10052)


def bytes_of(name):
    return file_of(name, 1, BOOK).read_bytes()


# ---- the files
@pytest.mark.browser
@pytest.mark.parametrize("name", PICTURES)
def test_a_picture_made_again_is_its_file(browser, name):
    again = opened(made(browser, name, 1, BOOK))
    assert again.size == (780, 960)
    assert apart(again, opened(bytes_of(name))) <= AS_GOOD_AS_THE_SAME


@pytest.mark.browser
def test_another_picture_or_one_other_colour_is_told_apart(browser):
    file = opened(bytes_of("12"))
    assert apart(opened(bytes_of("09")), file) > AS_GOOD_AS_THE_SAME
    drawing = PICTURES["12"][1]()
    assert drawing.count("#8f8cc0") == 1  # the light at the head of the stair
    other = painted(browser, drawing.replace("#8f8cc0", "#8f9cc0"))
    assert apart(opened(as_webp(other.convert("RGB"))), file) > AS_GOOD_AS_THE_SAME


@pytest.mark.browser
def test_the_command_paints_a_picture_of_the_book_it_is_given(browser, monkeypatch, tmp_path):
    monkeypatch.setattr("book.wash.__main__.a_browser", lambda: nullcontext(browser))  # one is open already
    monkeypatch.setattr(sys, "argv", ["book.wash", "12", "--book", "hungry_stones", "--into", str(tmp_path)])
    assert not main()
    assert apart(opened((tmp_path / "12.webp").read_bytes()), opened(bytes_of("12"))) <= AS_GOOD_AS_THE_SAME


@pytest.mark.parametrize("asked", [["--night", "2"], ["13"]])
def test_the_command_refuses_plainly_what_the_book_has_not(monkeypatch, capsys, tmp_path, asked):
    monkeypatch.setattr(sys, "argv", ["book.wash", *asked, "--book", "hungry_stones", "--into", str(tmp_path)])
    assert main()
    said = capsys.readouterr()
    assert "hungry_stones" in said.out + said.err and "Traceback" not in said.err
    assert not list(tmp_path.iterdir())


def test_there_is_a_file_for_every_picture_and_no_other():
    assert [file.name for file in sorted(where(1, BOOK).iterdir())] == [f"{name}.webp" for name in PICTURES]


def test_there_are_ten_to_twelve_in_eight_scenes_or_more():
    assert 10 <= len(PICTURES) <= 12
    assert list(SCENES) == list(PICTURES) and len(set(SCENES.values())) >= 8


@pytest.mark.parametrize("name", PICTURES)
def test_a_file_is_of_the_size_the_page_expects_and_not_too_heavy(name):
    data = bytes_of(name)
    assert Image.open(io.BytesIO(data)).size == (780, 960)
    assert len(data) <= 150_000


def test_no_two_are_the_same_picture():
    small = {name: opened(bytes_of(name)).resize((39, 48), Image.Resampling.BOX) for name in PICTURES}
    names = list(PICTURES)
    for i, one in enumerate(names):
        for other in names[i + 1:]:
            most = max(highest for _, highest in ImageChops.difference(small[one], small[other]).getextrema())
            assert most > 60, f"{one} and {other}"  # the two most alike, 08 and 11, are 127 apart


@pytest.mark.parametrize("name", PICTURES)
def test_a_drawing_is_the_same_each_time_and_well_formed(name):
    draw = PICTURES[name][1]
    assert draw() == draw()
    assert tree.fromstring(draw()).tag.endswith("svg")
    assert "nan" not in draw() and "url(#None)" not in draw()


# ---- the lines
def test_the_table_begins_with_the_part_and_uses_every_picture(table):
    assert table.folder == "night-01"
    assert min(table.by_ear) == 10001 and min(table.plates) == 10001
    assert set(table.by_ear.values()) == set(PICTURES)
    assert sorted(table.plates.values()) == list(PICTURES)  # by eye each stands once


@pytest.mark.parametrize("name", PICTURES)
def test_no_picture_comes_before_its_line_has_told_of_it(table, name):
    line, _ = TOLD_AT[name]
    assert min(at for at, shown in table.by_ear.items() if shown == name) == line
    assert [at for at, shown in table.plates.items() if shown == name] == [line]


def test_the_bath_and_the_empty_stair_stand_for_their_own_line_alone(table):
    assert [(at, shown) for at, shown in table.by_ear.items() if 10027 <= at <= 10030] == [(10028, "06"), (10029, "07")]
    assert max(table.by_ear) == 10052 and table.by_ear[10052] == "12"


def test_the_words_of_the_book_stand_in_those_lines():
    lines = lines_in("bn", book=BOOK)
    for name, (line, words) in TOLD_AT.items():
        assert words in lines[line], name


# ---- nobody
@pytest.mark.parametrize("name", NOBODY)
def test_nobody_is_on_a_picture_where_nobody_is_said_to_be(name):
    drawing = PICTURES[name][1]()
    for skin in {TALKER, YOUNG, CLERK, FAIR, *KINSMEN, *(skin for _, _, skin in SERVANTS)}:
        assert skin not in drawing


def test_the_empty_stair_has_no_light_and_no_colour_of_anybody_on_it():
    """All of it lies in one blue shadow: from the foot of the palace down no patch of 10 by 10 pixels is warm."""
    assert warmest_patch("12") <= 5  # it is 1; with the servants and their lanterns, on 09, it is 112
    assert warmest_patch("09") > 50


def warmest_patch(name):
    """How much more red than blue there is in the warmest patch of the lower half."""
    red, _, blue = opened(bytes_of(name)).crop((0, 480, 780, 960)).resize((78, 48), Image.Resampling.BOX).split()
    return ImageChops.subtract(red, blue).getextrema()[1]
