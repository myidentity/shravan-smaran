"""The pictures of Night Two: how many there are, how large, and that none comes before the line that tells of it."""

import io

import pytest
from PIL import Image, ImageChops

from book.night import lines_in
from book.pictures import load_pictures, pictures_file
from book.wash.make import PICTURES, file_of

FIRST, LAST = 355, 463
# Where each stands: nine scenes. The rowing boat is one of them, though four pictures are in it.
SCENES = {"01": "the ring at the ashram", "02": "the road", "03": "the water at the shore", "04": "the palms", "05": "the lighthouse",
    "06": "the open sea",
    "07": "the boat", "08": "the shore seen from the boat", "09": "the boat", "10": "the boat", "11": "the boat", "12": "the room at home"}
# The line that has told the last thing a picture shows, and words of that line in the book. Before it nobody may see the picture.
TOLD_AT = {
    "01": (355, "अक्काच्या लग्नाचे"), "02": (364, "मंडळी निघाली"), "03": (370, "तांडेलाच्या खांद्यावर"), "04": (378, "नारळीची"), "05": (382,
        "लाल फिरता दिवा"),
    "06": (393, "शेकडो चांद"), "07": (416, "अंगावर पिणारे मूल"), "08": (428, "वरचा दिवा"), "09": (433, "अधिकच रडू"), "10": (452,
    "माझ्याजवळ द्या त्याला"),
    "11": (454, "त्याला पाजले"), "12": (460, "माझी आई ती गोष्ट"),
}


@pytest.fixture(scope="module")
def table():
    return load_pictures(pictures_file(1, night=2), FIRST, LAST)


def small(name):
    return Image.open(io.BytesIO(file_of(name, 2).read_bytes())).convert("RGB").resize((39, 48), Image.Resampling.BOX)


def test_there_are_ten_to_twelve_in_eight_scenes_or_more():
    assert 10 <= len(PICTURES[2]) <= 12
    assert list(SCENES) == list(PICTURES[2]) and len(set(SCENES.values())) >= 8


@pytest.mark.parametrize("name", PICTURES[2])
def test_a_file_is_of_the_size_the_page_expects_and_not_too_heavy(name):
    data = file_of(name, 2).read_bytes()
    assert Image.open(io.BytesIO(data)).size == (780, 960)
    assert len(data) <= 150_000


def test_no_two_are_the_same_picture():
    names = list(PICTURES[2])
    for i, one in enumerate(names):
        for other in names[i + 1:]:
            most = max(highest for _, highest in ImageChops.difference(small(one), small(other)).getextrema())
            assert most > 60, f"{one} and {other}"  # the two most alike, 07 and 10, are 121 apart


def test_the_table_begins_with_the_part_and_uses_every_picture(table):
    assert table.folder == "night-02"
    assert min(table.by_ear) == 355 and min(table.plates) == 355
    assert set(table.by_ear.values()) == set(PICTURES[2])
    assert sorted(table.plates.values()) == list(PICTURES[2])  # by eye each stands once


@pytest.mark.parametrize("name", PICTURES[2])
def test_no_picture_comes_before_its_line_has_told_of_it(table, name):
    line, _ = TOLD_AT[name]
    assert min(at for at, shown in table.by_ear.items() if shown == name) == line
    assert [at for at, shown in table.plates.items() if shown == name] == [line]


def test_give_him_to_me_and_the_nursing_come_with_their_own_lines(table):
    by_ear = {line: name for line, name in table.by_ear.items() if name in ("10", "11")}
    assert by_ear == {452: "10", 454: "11"}  # 451: "My mother was close by."; 453: "I will take him."


def test_the_words_of_the_book_stand_in_those_lines():
    lines = lines_in("mr", night=2)
    if not lines:
        pytest.skip("the lines of Night Two are not cut yet")
    for name, (line, words) in TOLD_AT.items():
        assert words in lines[line], name
