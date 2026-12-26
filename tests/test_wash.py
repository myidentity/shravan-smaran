"""The pictures of the nights are what their programs paint: each is made again and held against its file."""

import io
import xml.etree.ElementTree as tree

import pytest
from PIL import Image, ImageChops

from book.wash.make import HIGH, PAPER, PICTURES, SHARP, STROKE, WIDE, a_browser, as_webp, file_of, made, painted, where

# Of 255, in any patch of 20 by 20 pixels. Made twice on one machine: 0. The drawing against its own compressed file: 2.
# One colour of the largest wash of 01 a little greener: 8. Another picture in its place: 154.
AS_GOOD_AS_THE_SAME = 3
PATCHES = (WIDE * SHARP // 20, HIGH * SHARP // 20)
LARGEST_WASH, A_LITTLE_GREENER = "#8a7aa0", "#8a8aa0"  # the ground they sit on
EVERY_PICTURE = [(night, name) for night, pictures in PICTURES.items() for name in pictures]
AT_MOST = {1: 200_000, 2: 150_000}  # bytes of one picture's file, by night: one is fetched while a sentence is read


def opened(data):
    return Image.open(io.BytesIO(data)).convert("RGB")


def apart(one, other):
    """How far two pictures are from each other in the patch where they differ most."""
    small = [picture.resize(PATCHES, Image.Resampling.BOX) for picture in (one, other)]
    return max(highest for _, highest in ImageChops.difference(*small).getextrema())


@pytest.fixture(scope="module")
def browser():
    with a_browser() as one:
        yield one


@pytest.mark.browser
@pytest.mark.parametrize("night, name", EVERY_PICTURE)
def test_a_picture_made_again_is_its_file(browser, night, name):
    again = opened(made(browser, name, night))
    assert again.size == (780, 960)
    assert apart(again, opened(file_of(name, night).read_bytes())) <= AS_GOOD_AS_THE_SAME


@pytest.mark.browser
def test_another_picture_or_one_other_colour_is_told_apart(browser):
    file = opened(file_of("01").read_bytes())
    assert apart(opened(file_of("02").read_bytes()), file) > AS_GOOD_AS_THE_SAME
    drawing = PICTURES[1]["01"][1]()
    assert drawing.count(LARGEST_WASH) == 1
    other = painted(browser, drawing.replace(LARGEST_WASH, A_LITTLE_GREENER))
    assert apart(opened(as_webp(other.convert("RGB"))), file) > AS_GOOD_AS_THE_SAME


@pytest.mark.browser
def test_the_bare_paper_is_its_file_and_joins_itself(browser):
    paper = opened(made(browser, PAPER))
    assert apart(paper, opened(file_of(PAPER).read_bytes())) <= AS_GOOD_AS_THE_SAME
    wide, high = paper.size
    seam = ImageChops.difference(paper.crop((0, 0, 1, high)), paper.crop((wide - 1, 0, wide, high))).convert("L")
    within = ImageChops.difference(paper.crop((99, 0, 100, high)), paper.crop((100, 0, 101, high))).convert("L")
    assert sum(seam.tobytes()) < 1.5 * sum(within.tobytes())


@pytest.mark.browser
def test_the_stroke_is_its_file_and_lies_on_any_paper(browser):
    strokes = [Image.open(io.BytesIO(data)) for data in (made(browser, STROKE), file_of(STROKE).read_bytes())]
    for paper in ("#ffffff", "#000000"):
        laid = [Image.alpha_composite(Image.new("RGBA", one.size, paper), one.convert("RGBA")).convert("RGB") for one in strokes]
        assert apart(*laid) <= AS_GOOD_AS_THE_SAME
    wide, high = strokes[1].size
    corners = [strokes[1].getpixel((x, y))[3] for x in (0, wide - 1) for y in (0, high - 1)]
    assert corners == [0, 0, 0, 0] and strokes[1].getpixel((wide // 2, high // 3))[3] > 200


@pytest.mark.parametrize("night", PICTURES)
def test_there_is_a_file_for_every_picture_and_no_other(night):
    files = sorted(where(night).iterdir())
    assert [file.name for file in files] == [f"{name}.webp" for name in PICTURES[night]]
    assert all(file.stat().st_size <= AT_MOST[night] for file in files)


@pytest.mark.parametrize("night, name", EVERY_PICTURE)
def test_a_drawing_is_the_same_each_time_and_well_formed(night, name):
    draw = PICTURES[night][name][1]
    assert draw() == draw()
    assert tree.fromstring(draw()).tag.endswith("svg")
    assert "nan" not in draw() and "url(#None)" not in draw()
