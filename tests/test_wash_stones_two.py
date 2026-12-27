"""The pictures of the second part of The Hungry Stones: each is what its program paints, none comes before its line has told of it, and nobody is on them but the
stranger. He hears people in this part and sees nobody, and no picture may know better than he."""

import io
import sys
import xml.etree.ElementTree as tree
from contextlib import nullcontext

import pytest
from PIL import Image, ImageChops

from book.night import BOOKS, lines_in
from book.pictures import load_pictures, pictures_file
from book.wash import great_hall, people
from book.wash.__main__ import main
from book.wash.make import OF_EVERY_BOOK, a_browser, as_webp, file_of, made, painted, where
from book.wash.travellers import YOUNG
from tests.test_wash import AS_GOOD_AS_THE_SAME, apart, opened

BOOK = BOOKS["hungry_stones"]
PICTURES = OF_EVERY_BOOK["hungry_stones"][2]
SCENES = {"01": "the lowest step", "02": "the river", "03": "the wood", "04": "the river in the wind", "05": "the kitchen", "06": "the road by day", "07": "the road in the dusk",
    "08": "the great hall", "09": "the great hall", "10": "the great hall", "11": "the great hall"}
# The line that has told the last thing a picture shows, and words of that line in the book. Before it nobody may see the picture.
TOLD_AT = {
    "01": (10053, "ফিরিয়া বসিতেই"),  # the chair, the stair and the dusk are told in the lines before it
    "02": (10056, "গ্রীষ্মের সায়াহ্নে"),
    "03": (10065, "অরণ্যের ঝিল্লিরব"),
    "04": (10069, "সমস্ত বনভূমি"),  # the wind on the water in the line before
    "05": (10076, "ঘৃতপক মাস্\u200cলা"),
    "06": (10078, "নিজের হাতে গাড়ি হাঁকাইয়া"),
    "07": (10083, "তরুচ্ছায়াঘন নির্জ্জন পথ"),
    "08": (10085, "তিন সারি বড় বড় থামের"),
    "09": (10090, "কোথাও কিছু না দেখিতে পাইয়া"),  # the doors in the line before
    "10": (10093, "প্রস্তরস্তম্ভশ্রেণীর মাঝখানে দাঁড়াইয়া"),
    "11": (10100, "হাসিয়া উঠিলাম"),
}
WITH_HIM = ("01", "06", "07", "10", "11")


@pytest.fixture(scope="module")
def browser():
    with a_browser() as one:
        yield one


@pytest.fixture(scope="module")
def table():
    return load_pictures(pictures_file(1, BOOK.folder, 2), 10053, 10100)


def bytes_of(name):
    return file_of(name, 2, BOOK).read_bytes()


# ---- the files
@pytest.mark.browser
@pytest.mark.parametrize("name", PICTURES)
def test_a_picture_made_again_is_its_file(browser, name):
    again = opened(made(browser, name, 2, BOOK))
    assert again.size == (780, 960)
    assert apart(again, opened(bytes_of(name))) <= AS_GOOD_AS_THE_SAME


@pytest.mark.browser
def test_another_picture_or_one_other_colour_is_told_apart(browser):
    file = opened(bytes_of("08"))
    assert apart(opened(bytes_of("09")), file) > AS_GOOD_AS_THE_SAME
    drawing = PICTURES["08"][1]()
    assert drawing.count("#ffe9b4") == 7  # the daylight in the seven doors
    other = painted(browser, drawing.replace("#ffe9b4", "#ffb9b4"))
    assert apart(opened(as_webp(other.convert("RGB"))), file) > AS_GOOD_AS_THE_SAME


@pytest.mark.browser
def test_the_command_paints_a_picture_of_the_night_it_is_given(browser, monkeypatch, tmp_path):
    monkeypatch.setattr("book.wash.__main__.a_browser", lambda: nullcontext(browser))  # one is open already
    monkeypatch.setattr(sys, "argv", ["book.wash", "02", "--book", "hungry_stones", "--night", "2", "--into", str(tmp_path)])
    assert not main()
    assert apart(opened((tmp_path / "02.webp").read_bytes()), opened(bytes_of("02"))) <= AS_GOOD_AS_THE_SAME


def test_the_command_refuses_plainly_a_picture_that_the_night_has_not(monkeypatch, capsys, tmp_path):
    monkeypatch.setattr(sys, "argv", ["book.wash", "12", "--book", "hungry_stones", "--night", "2", "--into", str(tmp_path)])
    assert main()
    said = capsys.readouterr()
    assert "hungry_stones, night 2 has no picture 12: 01 to 11" in said.out + said.err and not list(tmp_path.iterdir())


def test_there_is_a_file_for_every_picture_and_no_other():
    assert [file.name for file in sorted(where(2, BOOK).iterdir())] == [f"{name}.webp" for name in PICTURES]


def test_there_are_six_to_twelve_in_six_scenes_or_more():
    assert 6 <= len(PICTURES) <= 12 and len(PICTURES) == 11
    assert list(SCENES) == list(PICTURES) and len(set(SCENES.values())) >= 6


@pytest.mark.parametrize("name", PICTURES)
def test_a_file_is_of_the_size_the_page_expects_and_not_too_heavy(name):
    data = bytes_of(name)
    assert Image.open(io.BytesIO(data)).size == (780, 960)
    assert len(data) <= 150_000


def test_no_two_are_the_same_picture_and_none_is_one_of_the_first_part():
    small = {(night, name): opened(file_of(name, night, BOOK).read_bytes()).resize((39, 48), Image.Resampling.BOX) for night, some in OF_EVERY_BOOK["hungry_stones"].items() for name in some}
    ours = [one for one in small if one[0] == 2]
    for one in ours:
        for other in (key for key in small if key != one):
            most = max(highest for _, highest in ImageChops.difference(small[one], small[other]).getextrema())
            assert most > 60, f"{one} and {other}"


@pytest.mark.parametrize("name", PICTURES)
def test_a_drawing_is_the_same_each_time_and_well_formed(name):
    draw = PICTURES[name][1]
    assert draw() == draw()
    assert tree.fromstring(draw()).tag.endswith("svg")
    assert "nan" not in draw() and "url(#None)" not in draw()


# ---- the lines
def test_the_table_begins_with_the_part_and_uses_every_picture(table):
    assert table.folder == "night-02"
    assert min(table.by_ear) == 10053 and min(table.plates) == 10053
    assert set(table.by_ear.values()) == set(PICTURES)
    assert sorted(table.plates.values()) == list(PICTURES)  # by eye each stands once


@pytest.mark.parametrize("name", PICTURES)
def test_no_picture_comes_before_its_line_has_told_of_it(table, name):
    line, _ = TOLD_AT[name]
    assert min(at for at, shown in table.by_ear.items() if shown == name) == line
    assert [at for at, shown in table.plates.items() if shown == name] == [line]


def test_two_come_back_by_ear_where_the_lines_do(table):
    """The empty river once the bathers are gone, and he in his cart where he counts up what he is by day."""
    assert [at for at, shown in table.by_ear.items() if shown == "02"] == [10056, 10072] and [at for at, shown in table.by_ear.items() if shown == "06"] == [10078, 10099]
    assert len(table.by_ear) == 13 and max(table.by_ear) == 10100 and table.by_ear[10100] == "11"


def test_the_words_of_the_book_stand_in_those_lines():
    lines = lines_in("bn", night=2, book=BOOK)
    for name, (line, words) in TOLD_AT.items():
        assert words in lines[line], name


# ---- nobody but him
@pytest.fixture
def heads(monkeypatch):
    """Everybody who is drawn has a head from one of these three; each is counted, with the skin it is drawn in."""
    seen = []
    for view in ("head_from_behind", "head_from_the_front", "head_from_the_side"):
        real = getattr(people, view)
        monkeypatch.setattr(people, view, lambda *given, real=real: seen.append(given[-1]) or real(*given))
    return seen


@pytest.mark.parametrize("name", PICTURES)
def test_nobody_is_on_them_but_the_stranger_and_he_where_a_line_puts_him(heads, name):
    drawing = PICTURES[name][1]()
    assert heads == ([YOUNG] if name in WITH_HIM else [])
    assert (YOUNG in drawing) == (name in WITH_HIM)


@pytest.mark.parametrize("name", ["08", "09", "10", "11"])
def test_no_door_of_the_hall_has_the_outline_of_somebody(monkeypatch, name):
    """A narrow door with a small round window over it is a body with a head, small and in the dark. So no opening stands above another, and each is at least half as broad as high."""
    seen, real = [], great_hall.opening
    monkeypatch.setattr(great_hall, "opening", lambda x, foot, w, high, bow: seen.append((x, foot, w, high + bow)) or real(x, foot, w, high, bow))
    PICTURES[name][1]()
    assert len(seen) >= 3 and len({foot for _, foot, _, _ in seen}) == 1, "all of them stand on the floor"
    assert len({x for x, *_ in seen}) == len(seen) and all(w >= .5 * high for _, _, w, high in seen)


@pytest.mark.parametrize("name", ["07", "08", "09", "10", "11"])
def test_no_lamp_is_lit_in_the_palace(name):
    """That day the lamps were not lit yet (10087), and the hall in which he stands has none (10093)."""
    drawing = PICTURES[name][1]()
    assert 'id="lit"' not in drawing and "#f0801e" not in drawing and "#ffc95a" not in drawing


def test_in_the_dark_hall_no_door_and_no_window_is_warm():
    above_him = (0, 300, 780, 580)
    assert warmest_patch("10", above_him) <= 5 and warmest_patch("11", above_him) <= 5  # 0 and 0
    assert warmest_patch("09", above_him) > 50  # there the evening stands in the doors


def warmest_patch(name, box):
    """How much more red than blue there is in the warmest patch of a piece of the picture."""
    red, _, blue = opened(bytes_of(name)).crop(box).resize(((box[2] - box[0]) // 10, (box[3] - box[1]) // 10), Image.Resampling.BOX).split()
    return ImageChops.subtract(red, blue).getextrema()[1]
