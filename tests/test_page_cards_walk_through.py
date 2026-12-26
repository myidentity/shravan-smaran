"""Every screen of the cards, in both languages: one language, also in what is read out, no word that belongs to the works, everything on the screen, every
press large enough, on a high phone and on a low one."""

import re
from pathlib import Path

import pytest

from tests.page_alone_browser import alone, browser, everything, opens  # noqa: F401
from tests.page_alone_paper import ON_PAPER
from tests.page_alone_screens import bring
from tests.page_browser import LOW, PHONE
from tests.page_cards_screens import SCREENS
from tests.page_server import a_sound

pytestmark = pytest.mark.browser

KANNADA, LATIN = re.compile("[\u0c80-\u0cff]"), re.compile("[A-Za-z]")
NEVER = r"lines?|numbers?|prices?|rupees?|consent|streaks?|deck|reviews?|spaced|scores?|missed|forgotten|due|waiting|wait"
NEVER_KN = "ಸಾಲು|ಸಂಖ್ಯೆ|ಬೆಲೆ|ರೂಪಾಯಿ|ಒಪ್ಪಿಗೆ|ಪರೀಕ್ಷೆ|ಅಂಕ|ಬಾಕಿ|ಪುನರಾವರ್ತನೆ"

FITS = """() => {
  const faults = [], wide = innerWidth, high = innerHeight, box = (node) => node.getBoundingClientRect();
  const all = (what) => [...document.querySelectorAll(what)].filter((node) => box(node).height > 0);
  if (document.documentElement.scrollWidth > wide || Math.round(box(document.querySelector(".phone")).top) !== 0) faults.push("the page is moved");
  const presses = all("button");
  for (const press of presses) {
    if (press.closest(".page")) continue; // it scrolls with the text
    const { left, right, top, bottom, width, height } = box(press), name = press.dataset.press;
    if (width < 48 || height < 48) faults.push(`${name} is small: ${width} x ${height}`);
    if (left < 6 || right > wide - 6 || top < 0 || bottom > high) faults.push(`${name} is cut off`);
    if (press.scrollWidth > press.clientWidth + 1) faults.push(`${name} is too narrow for its word`);
    if (!(press.getAttribute("aria-label") || press.innerText).trim()) faults.push(`${name} says nothing`);
  }
  const tabs = all(".tabs")[0], foot = tabs ? box(tabs).top : high, main = all(".wall .main, .wall .even");
  const stands = foot - box(main.at(-1)).bottom, room = tabs ? (high > 740 ? 14 : 12) : high > 740 ? 20 : 16;
  if (main.length !== 1 || Math.abs(stands - room) > 1) faults.push(`${main.length} main presses, ${stands}`);
  const edge = box(document.querySelector(".crown .edge")).bottom, crown = box(document.querySelector(".crown")), wall = box(document.querySelector(".wall"));
  for (const words of all(".crown h1, .crown p")) if (box(words).bottom > crown.bottom + 4 || box(words).right > wide) faults.push(`out of the tree: ${words.innerText}`);
  for (const words of all(".wall p, .wall h1")) if (box(words).top < wall.top || box(words).bottom > foot) faults.push(`out of the wall: ${words.innerText}`);
  for (const card of all(".keep, .in-tree li")) {
    if (box(card).bottom > wall.top - 1) faults.push("a card behind the wall");
    if (box(card).left < 0 || box(card).right > wide) faults.push("a card is cut off");
    if (card.matches(".keep") && box(card).top < edge) faults.push("a card behind the tree");
  }
  for (const person of all(".wall .lean, .wall .stands")) {
    if (box(person).top < edge - 8) faults.push("somebody stands behind the tree");
    for (const card of all(".in-tree li")) {
      const a = box(card), b = box(person);
      if (a.left < b.right && b.left < a.right && a.bottom > b.top + 6) faults.push("a small card hangs over somebody");
    }
  }
  for (const words of all(".keep :is(h1, p, li)")) {
    if (words.closest(".runs")) { if (box(words).right > box(words.closest(".keep")).right - 8) faults.push(`too wide: ${words.innerText}`); }
    else if (box(words).bottom > box(words.closest(".keep")).bottom - 6) faults.push(`off the card: ${words.innerText}`);
  }
  return [...new Set(faults)];
}"""

CODES = pytest.mark.parametrize("code", ["en", "kn"])


def look(name, code, alone, opens):
    page = bring(name, alone, code, opens, SCREENS, size=PHONE)
    said = everything(page).replace("English", "").replace("ಕನ್ನಡ", "")
    assert {"en": KANNADA, "kn": LATIN}[code].search(said) is None, said
    assert not re.search(rf"\b({NEVER})\b", said, re.IGNORECASE), said
    assert not re.search(NEVER_KN, said), said
    assert page.evaluate("document.documentElement.lang") == code
    ruler = ON_PAPER if name == "the_end_by_eye" else FITS  # the text stands on the book's own sheet
    assert page.evaluate(ruler) == []
    page.set_viewport_size({"width": LOW[0], "height": LOW[1]})
    page.wait_for_timeout(200)
    assert page.evaluate(ruler) == []


@CODES
@pytest.mark.parametrize("name", ["the_book_again", "the_book_again_and_nothing_has_come", "the_end_by_eye", "tonight", "tonight_one_card"])
def test_where_they_come_from(name, code, alone, opens):
    look(name, code, alone, opens)


@CODES
@pytest.mark.parametrize("name", ["tonight_the_other_side", "tonight_the_next", "tonight_the_last", "tonight_read_aloud", "tonight_without_a_sound"])
def test_by_the_end_of_the_night(name, code, alone, opens):
    look(name, code, alone, opens)


@CODES
@pytest.mark.parametrize("name", ["two_ends", "two_ends_the_other_side", "two_ends_the_second", "two_ends_the_second_turned", "two_ends_the_third", "two_ends_the_third_turned"])
def test_by_the_end_of_night_two_with_the_books_own_cards(name, code, alone, opens):
    look(name, code, alone, opens)


@CODES
@pytest.mark.parametrize("name", ["the_longest_of_the_night", "the_longest_of_the_night_turned", "two_long_points_of_the_night"])
def test_the_longest_of_the_night(name, code, alone, opens):
    look(name, code, alone, opens)


@CODES
@pytest.mark.parametrize("name", ["two_came_back", "three_came_back", "what_she_asked", "what_she_asked_is_the_last"])
def test_a_later_day(name, code, alone, opens):
    look(name, code, alone, opens)


@CODES
@pytest.mark.parametrize("name", ["what_she_asked_turned", "what_she_asked_without_a_sentence", "what_she_asked_and_the_book_says"])
def test_the_other_side_of_what_she_asked(name, code, alone, opens):
    look(name, code, alone, opens)


@CODES
@pytest.mark.parametrize("name", ["a_long_question", "a_long_question_turned", "the_longest_question", "the_longest_question_turned"])
def test_long_questions(name, code, alone, opens):
    look(name, code, alone, opens)


@CODES
@pytest.mark.parametrize("name", ["the_quiet_seconds", "the_other_side_is_read"])
def test_read_aloud(name, code, alone, opens):
    alone.card_sound_bytes = a_sound(2)
    look(name, code, alone, opens)


@CODES
@pytest.mark.parametrize("name", ["the_next_one_is_read", "later_without_a_sound", "reading_aloud_is_used_up", "reading_aloud_is_used_up_turned"])
def test_read_aloud_and_not(name, code, alone, opens):
    look(name, code, alone, opens)


@CODES
@pytest.mark.parametrize("name", ["all_done", "all_done_for_days", "nothing_comes_today", "not_today", "none_yet"])
def test_when_no_card_stands_there(name, code, alone, opens):
    look(name, code, alone, opens)


@CODES
@pytest.mark.parametrize("name", ["a_press_without_a_line", "no_connection"])
def test_without_a_line(name, code, alone, opens):
    look(name, code, alone, opens)


def test_no_screen_is_left_out():
    text = Path(__file__).read_text(encoding="utf-8")
    assert [name for name in SCREENS if f'"{name}"' not in text] == []


def test_the_quiet_light_is_still_for_whoever_wants_no_movement(alone, opens):
    """The pretend phone asks for reduced motion."""
    page = bring("the_quiet_seconds", alone, "en", opens, SCREENS)
    light = page.evaluate("(() => { const { animationName, content } = getComputedStyle(document.querySelector('.quiet-now .scene'), '::before'); return [animationName, content]; })()")
    assert light == ["none", '""'], "it is there, and does not breathe"
    page.emulate_media(reduced_motion="no-preference")
    assert page.evaluate("getComputedStyle(document.querySelector('.quiet-now .scene'), '::before').animationName") == "breathes"
