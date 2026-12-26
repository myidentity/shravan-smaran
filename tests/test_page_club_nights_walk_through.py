"""Every state of the club's page where there are two nights, in both languages, on a high phone, a low one and two small ones, in the light and in the dark: nothing is cut off or covered, of the
letters in the tree neither, one language, and no word that is not one of the page's words."""

import pytest

from tests.page_browser import LOW, PHONE, SMALL
from tests.page_club_nights_screens import SCREENS
from tests.page_letters_screens import OTHER, SAID, TYPED
from tests.page_letters_server import club  # noqa: F401
from tests.page_together_browser import browser, phone  # noqa: F401
from tests.page_together_fits import FITS, everything, strange
from tests.page_together_screens import bring
from tests.test_page_letters_walk_through import CUT, LISTED
from tests.test_page_together_walk_through import CODES, KANNADA, LATIN, NARROW, group, typed_in

pytestmark = pytest.mark.browser

GROUPS = {
    "who_meets": ("may_begin_two", "may_begin_two_who_started_it", "reads_night_two", "all_read_night_two", "has_finished_night_two"),
    "together": ("together_in_two", "with_twelve_in_two", "alone_in_the_room_may_begin"),
    "before_two": ("they_wait_for_her_words", "they_wait_and_she_started_it", "she_has_written", "she_has_written_who_started_it", "nobody_waits"),
    "closed": ("closed_after_two", "closed_after_two_and_they_wait", "reads_two_and_it_is_closed", "reads_two_and_writes", "reads_two_and_nobody_ever_wrote"),
    "after_two": ("two_read_nobody_has_written", "two_read_they_have_written", "the_letters_after_two", "she_writes_after_two"),
    "of_twelve": ("two_nights_of_twelve", "two_nights_of_twelve_who_started_it", "two_nights_of_twelve_the_older"),
}
# What hangs in the tree of the night that is in view: between the leaves and the wall, whole, and the night's name with it.
HANGS = """() => {
  const faults = [], box = (node) => node.getBoundingClientRect(), tree = document.querySelector(".of-nights");
  if (!tree) return faults;
  const edge = box(document.querySelector(".crown .edge")).bottom, wall = box(document.querySelector(".wall")).top;
  const night = [...tree.children].find((one) => box(one).left > -40 && box(one).left < 60);
  if (!night) return ["no night is in view"];
  const name = night.querySelector("h2"), letters = [...night.querySelectorAll(".envelope")];
  for (const part of [name, ...letters, ...night.querySelectorAll(".its-name")]) {
    const { top, bottom, left, right, height } = box(part), what = part.innerText || "a letter";
    if (!height) continue;
    if (bottom > wall + 1) faults.push(`behind the wall by ${Math.round(bottom - wall)}: ${what}`);
    if (part === name && top < edge - 3) faults.push(`behind the leaves by ${Math.round(edge - top)}: ${what}`);
    if (part !== name && top < edge - 30) faults.push(`behind the leaves by ${Math.round(edge - top)}: ${what}`);
    if (left < -2 || right > innerWidth + 2) faults.push(`cut off at the side: ${what}`);
  }
  if (box(name).height && letters.some((one) => box(one).left < box(name).right - 1)) faults.push("a letter stands on the name of the night");
  return faults;
}"""


def test_every_screen_is_in_a_group():
    assert sorted(name for names in GROUPS.values() for name in names) == sorted(SCREENS)


def look(name, code, club, phone):  # noqa: F811
    page = bring(name, club, code, phone, SCREENS)
    mine, theirs = ({part for text in SAID for part in (text[one], text[one].replace("\n\n", " "))} for one in (code, OTHER[code]))
    pieces = [piece for piece in everything(page) if piece not in theirs]
    assert strange(pieces, code, typed_in(code) | TYPED | mine) == []
    said = " ".join(piece for piece in pieces if piece not in mine)
    for one in sorted(TYPED, key=len, reverse=True):
        said = said.replace(one, "")
    assert {"en": KANNADA, "kn": LATIN}[code].search(said) is None, said
    reads = page.locator(".letters").count() > 0
    for size, dark in ((PHONE, "light"), (LOW, "dark"), (NARROW, "light"), (SMALL, "dark")):
        page.emulate_media(color_scheme=dark)
        page.set_viewport_size({"width": size[0], "height": size[1]})
        page.wait_for_timeout(120)
        faults = page.evaluate(LISTED) if reads else [fault for fault in page.evaluate(FITS, False) if not (CUT.match(fault) and any(one in fault for one in TYPED))]
        assert faults + (page.evaluate(HANGS) if size in (PHONE, LOW) else []) == [], (size, dark)


@CODES
@group(*GROUPS["who_meets"])
def test_who_meets(name, code, club, phone):  # noqa: F811
    look(name, code, club, phone)


@CODES
@group(*GROUPS["together"])
def test_together(name, code, club, phone):  # noqa: F811
    look(name, code, club, phone)


@CODES
@group(*GROUPS["before_two"])
def test_before_night_two(name, code, club, phone):  # noqa: F811
    look(name, code, club, phone)


@CODES
@group(*GROUPS["closed"])
def test_closed(name, code, club, phone):  # noqa: F811
    look(name, code, club, phone)


@CODES
@group(*GROUPS["after_two"])
def test_after_night_two(name, code, club, phone):  # noqa: F811
    look(name, code, club, phone)


@CODES
@group(*GROUPS["of_twelve"])
def test_of_twelve(name, code, club, phone):  # noqa: F811
    look(name, code, club, phone)
