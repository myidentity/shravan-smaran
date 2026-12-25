"""The twelve figures of a club: each another one, the same on every phone, in every pose that a screen asks for."""

import re

import pytest

from tests.page_server import PAGE
from tests.page_together_browser import browser, club, phone  # noqa: F401

pytestmark = pytest.mark.browser
POSES = ["closed", "up", "phones", "back", "waves", "speaks", "holds"]


@pytest.fixture
def drawn(phone):
    """drawn(7, "closed") is the markup of that figure."""
    page = phone(wait="#app > *")
    return lambda number, *how: page.evaluate(
        "([number, how]) => import('/page/js/together/figures.js').then((m) => m.figure(number, ...how).text)", [number, list(how)]
    )


def test_twelve_figures_and_no_two_alike(drawn):
    assert len({drawn(number) for number in range(12)}) == 12
    for number in range(12):
        assert drawn(number) == drawn(number)
        assert f"--figure-{number})" in drawn(number) or f"--friend-{number})" in drawn(number) or (number == 0 and "--you)" in drawn(0))


@pytest.mark.parametrize("pose", POSES)
def test_each_of_them_has_each_pose(drawn, pose):
    for number in range(12):
        assert drawn(number, pose) != drawn(number), (number, pose)


def test_a_pose_that_nobody_knows_does_nothing(drawn):
    assert drawn(5, "flies") == drawn(5)


def test_every_colour_a_figure_wears_stands_in_the_sheet_of_colours():
    sheet = (PAGE / "css" / "bench.css").read_text(encoding="utf-8")
    drawings = "".join((PAGE / "js" / "together" / name).read_text(encoding="utf-8") for name in ("figures.js", "faces.js"))
    asked = set(re.findall(r"var\((--[\w-]+\d(?:-low)?)\)", drawings)) | {f"--figure-{number}" for number in range(12)}
    assert {name for name in asked if f"{name}:" not in sheet} == set()
