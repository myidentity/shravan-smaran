"""Where a third language is offered its press stands beside the two others, whole, on every width of a phone and whatever language the page is in: whoever reads the third one has to find it on a page in English."""

import pytest

from tests.page_alone_browser import alone, browser, opens  # noqa: F401
from tests.page_alone_screens import bring
from tests.page_back_screens import bring as at_home
from tests.page_browser import opener
from tests.page_hindi import LANGUAGES
from tests.page_open_club_screens import bring as at_an_open_door
from tests.page_open_club_screens import path_of, server_for

pytestmark = pytest.mark.browser
CODES = pytest.mark.parametrize("code", LANGUAGES)
WIDTHS = (320, 340, 360, 375, 390)
FAULTS = """() => {
  const box = (one) => one.getBoundingClientRect(), all = [...document.querySelectorAll("[data-press=language]")], faults = [];
  if (all.length !== 3) faults.push(`${all.length} presses`);
  for (const one of all) {
    if (box(one).right > innerWidth - 6 || box(one).left < 6) faults.push(`${one.innerText} is cut off: ${box(one).left} to ${box(one).right}`);
    if (box(one).width < 48 || box(one).height < 44) faults.push(`${one.innerText} is small: ${box(one).width}`);
    if (one.scrollWidth > one.clientWidth + 1) faults.push(`${one.innerText} is too narrow for its word`);
  }
  const beside = document.querySelector(".crown .row > :not(.choice)");
  if (Math.max(...[...beside.querySelectorAll("span, i, svg")].map((one) => box(one).right)) > box(all[0]).left) faults.push("over what stands beside them");
  return faults;
}"""


def on_every_width(page):
    wrong = {}
    for wide in WIDTHS:
        page.set_viewport_size({"width": wide, "height": 664})
        page.wait_for_timeout(120)
        if faults := page.evaluate(FAULTS):
            wrong[wide] = faults
    assert wrong == {}


@CODES
@pytest.mark.parametrize("name", ["first_screen", "next_day"])
def test_on_the_first_screen(alone, opens, name, code):  # noqa: F811
    alone.speaks("hi")
    on_every_width(bring(name, alone, code, opens))


@CODES
@pytest.mark.parametrize("name", ["two_on_this_phone", "two_in_mid_night"])
def test_where_two_read_on_one_phone(alone, opens, name, code):  # noqa: F811
    """There "Not you?" stands between the name and the languages."""
    alone.speaks("hi")
    page = at_home(name, alone, code, opens)
    on_every_width(page)
    its, name_ends = page.locator(".not-you").bounding_box(), page.locator(".crown .name").bounding_box()
    assert its["width"] >= 47.5 and its["height"] >= 47.5 and its["x"] >= name_ends["x"] + 40


@CODES
def test_at_the_door_of_a_club(browser, tmp_path, code):  # noqa: F811
    name, opened = "door_of_ours", []
    club = server_for(name)(tmp_path)
    try:
        club.speaks("hi")
        on_every_width(at_an_open_door(name, club, code, opener(browser, club, opened, path=path_of(name))))
    finally:
        for context in opened:
            context.close()
        club.stop()
