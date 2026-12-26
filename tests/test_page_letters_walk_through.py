"""Every screen on which a club that writes reads, in both languages, on a high phone, a low one and two small ones, in the light and in the dark: nothing is cut off or covered, and
one language but for the writers' own words."""

import re

import pytest

from tests.page_browser import LOW, PHONE, SMALL
from tests.page_letters_screens import OTHER, SAID, SCREENS, TYPED
from tests.page_letters_server import club  # noqa: F401
from tests.page_together_browser import browser, phone  # noqa: F401
from tests.page_together_fits import FITS, everything, strange
from tests.page_together_screens import bring
from tests.test_page_together_walk_through import CODES, KANNADA, LATIN, NARROW, group, typed_in

pytestmark = pytest.mark.browser

GROUPS = {
    "closed": ("closed", "closed_who_started_it", "closed_no_connection", "closed_long_names"),
    "to_be_read": ("not_begun", "not_begun_who_started_it", "closed_not_begun_who_started_it", "begun_nobody_has_written"),
    "of_twelve": ("closed_of_twelve", "twelve_who_started_it", "closed_of_twelve_who_started_it"),
    "finished": ("nobody_has_written", "nobody_has_written_who_started_it", "they_have_written", "she_and_another", "only_she"),
    "letters": ("one_letter", "three_letters", "twelve_letters", "twelve_letters_the_last", "a_long_letter", "letters_no_connection"),
    "whose_words": ("waits_for_her_language", "her_language_never_came", "letters_of_long_names"),
    "taking_back": ("her_own_among_them", "does_she_take_it_back", "all_were_taken_back"),
}
LISTED = """() => {
  const faults = [], box = (node) => node.getBoundingClientRect(), list = document.querySelector(".letters");
  if (list.scrollWidth > list.clientWidth + 1) faults.push("the letters are wider than the phone");
  for (const press of document.querySelectorAll("button")) {
    if (box(press).width < 48 || box(press).height < 48) faults.push(`${press.dataset.press} is small`);
    if (press.scrollWidth > press.clientWidth + 1) faults.push(`${press.dataset.press} is too narrow for its word`);
  }
  const wall = box(document.querySelector(".wall")), main = box(document.querySelector(".main"));
  if (wall.bottom > innerHeight + 1 || main.top < wall.top || main.bottom > innerHeight - 14) faults.push("the main press is not in view");
  const asks = document.querySelector(".asks-once");
  if (asks && box(document.querySelector(".pair")).top - box(asks).bottom < 6) faults.push("the question stands on its presses");
  for (const part of document.querySelectorAll(".letter > p, .letter .own, .as-written, .whose-words")) {
    const leaf = box(part.closest(".letter")), own = box(part);
    if (!own.height) faults.push(`hidden: ${part.innerText}`);
    if (own.left < leaf.left || own.right > leaf.right || own.bottom > leaf.bottom || own.top < leaf.top) faults.push(`off its leaf: ${part.innerText}`);
    if (part.scrollWidth > part.clientWidth + 1) faults.push(`cut: ${part.innerText}`);
  }
  return faults;
}"""
CUT = re.compile("^cut: ")  # a long name under a small face, or under a letter, ends in dots; it is read out whole


def test_every_screen_is_in_a_group():
    assert sorted(name for names in GROUPS.values() for name in names) == sorted(SCREENS)


def look(name, code, club, phone):  # noqa: F811
    page = bring(name, club, code, phone, SCREENS)
    mine, theirs = ({part for text in SAID for part in (text[one], text[one].replace("\n\n", " "))} for one in (code, OTHER[code]))
    pieces = [piece for piece in everything(page) if piece not in theirs]
    typed = typed_in(code) | TYPED | mine
    assert strange(pieces, code, typed) == []
    said = " ".join(piece for piece in pieces if piece not in mine)
    for one in sorted([*TYPED, *(part for name in TYPED for part in name.split())], key=len, reverse=True):
        said = said.replace(one, "")
    assert {"en": KANNADA, "kn": LATIN}[code].search(said) is None, said
    reads = page.locator(".letters").count() > 0
    for size, dark in ((PHONE, "light"), (PHONE, "dark"), (LOW, "dark"), (LOW, "light"), (NARROW, "light"), (SMALL, "dark")):
        page.emulate_media(color_scheme=dark)
        page.set_viewport_size({"width": size[0], "height": size[1]})
        page.wait_for_timeout(120)
        faults = page.evaluate(LISTED) if reads else [fault for fault in page.evaluate(FITS, False) if not (CUT.match(fault) and any(one in fault for one in TYPED))]
        assert faults == [], (size, dark)


@CODES
@group(*GROUPS["closed"])
def test_closed(name, code, club, phone):  # noqa: F811
    look(name, code, club, phone)


@CODES
@group(*GROUPS["to_be_read"])
def test_to_be_read(name, code, club, phone):  # noqa: F811
    look(name, code, club, phone)


@CODES
@group(*GROUPS["of_twelve"])
def test_of_twelve(name, code, club, phone):  # noqa: F811
    look(name, code, club, phone)


@CODES
@group(*GROUPS["finished"])
def test_finished(name, code, club, phone):  # noqa: F811
    look(name, code, club, phone)


@CODES
@group(*GROUPS["letters"])
def test_letters(name, code, club, phone):  # noqa: F811
    look(name, code, club, phone)


@CODES
@group(*GROUPS["whose_words"])
def test_whose_words(name, code, club, phone):  # noqa: F811
    look(name, code, club, phone)


@CODES
@group(*GROUPS["taking_back"])
def test_taking_back(name, code, club, phone):  # noqa: F811
    look(name, code, club, phone)
