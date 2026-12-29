"""Every screen of somebody who reads alone, in every language: one language, none of the words that are for others, everything on
the screen, every press large enough, on a high phone and on a low one. Each group of screens is a test of its own."""

import re
from pathlib import Path

import pytest

from tests.page_alone_browser import alone, browser, but_for_the_third_place, everything, opens  # noqa: F401
from tests.page_alone_paper import ON_PAPER, sign_of, signs
from tests.page_alone_presses import PAPER, WITH_CARDS
from tests.page_alone_screens import SCREENS, TYPED, bring
from tests.page_browser import LOW, PHONE, SMALL
from tests.page_cards_screens import SCREENS as OF_THE_CARDS
from tests.page_hindi import LANGUAGES, foreign
from tests.phone import words_in

pytestmark = pytest.mark.browser

NOT_FOR_HER = r"lines?|rooms?|links?|pass|passed|clubs?|wait|waiting|tonight|hours?|invited?|prices?|rupees?|consent|agree"
NOT_FOR_HER_KN = "ಸಾಲು|ಕ್ಲಬ್|ಕಾಯ|ಲಿಂಕ್|ಗಂಟೆ|ರೂಪಾಯಿ|ಒಪ್ಪಿಗೆ|ಬೇರೆಯವರು|ಕರೆದಿದ್ದಾರೆ"
NOT_FOR_HER_HI = "पंक्ति|लाइन|क्लब|इंतज़ार|लिंक|घंट|रुपय|सहमति|दूसरों|बुलाया"

FITS = """() => {
  const faults = [], wide = innerWidth, high = innerHeight;
  if (document.documentElement.scrollWidth > wide) faults.push("wider than the phone");
  for (const press of document.querySelectorAll("button")) {
    const { left, right, top, bottom, width, height } = press.getBoundingClientRect(), name = press.dataset.press;
    if (width < 48 || height < 48) faults.push(`${name} is small: ${width} x ${height}`);
    if (left < 6 || right > wide - 6 || top < 0 || bottom > high) faults.push(`${name} is cut off`);
    if (press.scrollWidth > press.clientWidth + 1) faults.push(`${name} is too narrow for its word`);
  }
  const wall = document.querySelector(".wall").getBoundingClientRect();
  if (wall.bottom > high + 1) faults.push("the wall hangs out");
  const main = [...document.querySelectorAll(".main")], tabs = document.querySelector(".tabs");
  const stands = (tabs?.getBoundingClientRect().top ?? high) - main.at(-1)?.getBoundingClientRect().bottom, room = tabs ? (high > 740 ? 14 : 12) : high > 740 ? 20 : 16;
  const box = (node) => node.getBoundingClientRect(), shows = (node) => node && box(node).height > 0;
  const quiet = document.querySelector(".wall > .with-others"); // one line that may stand under the main press
  if (main.length !== 1 || (!shows(quiet) && !document.querySelector(".home .under") && Math.abs(stands - room) > 1)) faults.push(`${main.length} main presses, ${stands}`);
  if (shows(quiet) && (box(quiet).top < box(main[0]).bottom + 3 || box(quiet).bottom > tabs.getBoundingClientRect().top + 1)) faults.push("no room for the line under the main press");
  const edge = document.querySelector(".crown .edge").getBoundingClientRect().bottom;
  const lamps = [...document.querySelectorAll(".crown .voice .lamp")].map((lamp) => box(lamp).bottom), roots = Math.max(edge - 8, ...lamps);
  if (roots > wall.top + 1) faults.push("the roots hang over the wall");
  const figure = document.querySelector(".wall .lean"), low = shows(figure) ? box(figure).top : wall.top;
  const texts = [...document.querySelectorAll(".field p, .field h1")];
  for (const p of texts) {
    if (box(p).top < roots - 2) faults.push(`behind the roots: ${p.innerText}`);
    if (box(p).bottom > low + 2) faults.push(`behind the one who listens, or the wall: ${p.innerText}`);
    if (texts.some((other) => other !== p && box(other).top < box(p).bottom - 2 && box(p).top < box(other).bottom - 2)) faults.push(`over each other: ${p.innerText}`);
  }
  for (const drawn of document.querySelectorAll(".wall .lean, .wall .stands"))
    if (shows(drawn) && box(drawn).top < edge - 8) faults.push("somebody stands behind the tree");
  for (const words of document.querySelectorAll(".wall p, .wall h1"))
    if (box(words).height > 0 && (box(words).top < wall.top || box(words).bottom > high)) faults.push(`out of the wall: ${words.innerText}`);
  return faults;
}"""
KEYBOARD = "() => { const open = document.documentElement.style; if (open.getPropertyValue('--seen')) open.setProperty('--seen', innerHeight - 270 + 'px'); }"
PRESSES = "[...document.querySelectorAll('button[data-press]')].map((one) => one.dataset.press).join(' ')"


CODES = pytest.mark.parametrize("code", LANGUAGES)


def look(name, code, alone, opens):
    page = bring(name, alone, code, opens, size=PHONE)
    said = but_for_the_third_place(everything(page), code)
    said = said.replace(words_in(code)["back"]["waits"], "").replace(TYPED[code], "")  # it is the book that waits, for nobody has to
    assert foreign(said, code, "Allow") == [], said
    assert not re.search(rf"\b({NOT_FOR_HER})\b", said, re.IGNORECASE), said
    assert not re.search(NOT_FOR_HER_KN, said) and not re.search(NOT_FOR_HER_HI, said), said
    assert page.evaluate("document.documentElement.lang") == code
    measure(page, name)
    for wide, high in (LOW, SMALL) if name in PAPER else (LOW,):
        page.set_viewport_size({"width": wide, "height": high})
        page.evaluate(KEYBOARD)
        page.wait_for_timeout(150)
        measure(page, name)


def measure(page, name):
    if name not in PAPER:
        assert page.evaluate(FITS) == []
        return
    assert page.evaluate(PRESSES) == PAPER[name], "the list of presses"
    assert page.evaluate(ON_PAPER) == []
    assert signs(page) == sign_of(name), "how it is with the voice"


@CODES
@pytest.mark.parametrize("name", ["first_screen", "next_day", "next_day_by_eye", "finished", "too_many_new_people"])
def test_the_first_screen(name, code, alone, opens):
    look(name, code, alone, opens)


@CODES
@pytest.mark.parametrize("name", ["listening", "listening_to_a_long_line", "held_back", "no_connection"])
def test_the_book_that_is_read_to_her(name, code, alone, opens):
    look(name, code, alone, opens)


@CODES
@pytest.mark.parametrize("name", ["stopped", "stopped_at_a_long_line", "the_end"])
def test_the_book_that_stands_still(name, code, alone, opens):
    look(name, code, alone, opens)


@CODES
@pytest.mark.parametrize("name", ["about_to_ask", "about_to_ask_ahead", "held_too_short", "asking_aloud", "asking_aloud_before_a_word", "not_heard", "phone_asks", "no_microphone", "asking_aloud_ahead"])
def test_a_question_aloud(name, code, alone, opens):
    look(name, code, alone, opens)


@CODES
@pytest.mark.parametrize("name", ["thinking", "no_answer_yet", "answered_aloud", "not_yet"])
def test_an_answer_aloud(name, code, alone, opens):
    look(name, code, alone, opens)


@CODES
@pytest.mark.parametrize("name", ["reading_myself", "listened_up_to_here", "reading_without_a_connection", "reading_ahead", "the_end_of_the_text"])
def test_the_text(name, code, alone, opens):
    look(name, code, alone, opens)


@CODES
@pytest.mark.parametrize("size", [PHONE, LOW, SMALL])
def test_the_end_of_the_text_when_the_nights_cards_have_come(size, code, alone, opens):
    page = bring("the_end_by_eye", alone, code, opens, OF_THE_CARDS, size=size)
    assert page.evaluate(PRESSES) == WITH_CARDS and page.evaluate(ON_PAPER) == [] and signs(page) == []


@CODES
@pytest.mark.parametrize("name", [  # fmt: skip
    "typing", "typing_that_did_not_work", "typing_ahead", "asked_on_the_page", "asked_ahead", "asked_on_the_page_not_yet", "the_books_line_alone", "typed_while_listening",
])
def test_a_question_in_writing(name, code, alone, opens):
    look(name, code, alone, opens)


@CODES
@pytest.mark.parametrize("name", [  # fmt: skip
    "talking_is_over", "talking_does_not_work", "talking_is_over_by_eye", "talking_does_not_work_by_eye", "no_more_questions", "no_more_questions_while_listening",
])
def test_what_is_used_up(name, code, alone, opens):
    look(name, code, alone, opens)


@CODES
@pytest.mark.parametrize("name", ["a_long_answer_on_the_page", "a_long_answer_while_listening", "a_long_answer_aloud"])
def test_a_long_answer(name, code, alone, opens):
    look(name, code, alone, opens)


@CODES
@pytest.mark.parametrize("name", ["a_long_question_aloud", "a_long_question_that_is_thought_about", "typing_at_length"])
def test_a_long_question(name, code, alone, opens):
    look(name, code, alone, opens)


def test_no_screen_is_left_out():
    text = Path(__file__).read_text(encoding="utf-8")
    assert [name for name in SCREENS if f'"{name}"' not in text] == []
