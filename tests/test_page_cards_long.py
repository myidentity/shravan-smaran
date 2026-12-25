"""How long a card may be. The back of a night's card stands whole on the lowest phone, with both presses in view, at the longest that `book.cards.LONGEST` lets
through; a card of what somebody asked may be of any length: smaller letters first, then the words scroll, and the presses never move."""

import pytest

from book.cards import LONGEST
from book.night import PARTS, lines_in
from tests.page_alone_browser import alone, browser, opens, tap  # noqa: F401
from tests.page_alone_screens import bring
from tests.page_browser import LOW, PHONE
from tests.page_cards_screens import SCREENS, long_question, the_longest
from tests.page_cards_server import NIGHT

pytestmark = pytest.mark.browser
CODES = pytest.mark.parametrize("code", ["en", "kn"])
SAMPLES = 50

WHOLE = """() => {
  const faults = [], box = (node) => node.getBoundingClientRect(), all = (what) => [...document.querySelectorAll(what)];
  const card = box(document.querySelector(".keep")), wall = box(document.querySelector(".wall"));
  const parts = all(".keep :is(h1, li, .leaf)"), picture = box(document.querySelector(".scene"));
  parts.forEach((part, k) => {
    const { top, bottom, right } = box(part);
    if (top < card.top || bottom > card.bottom - 8 || right > card.right - 8) faults.push(`off the card: ${part.innerText}`);
    if (k > 0 && box(parts[k - 1]).bottom > top + 1) faults.push(`over the one before: ${part.innerText}`);
    const words = document.createRange();
    words.selectNodeContents(part);
    for (const row of words.getClientRects()) {
      if (row.right > picture.left && row.top < picture.bottom - 3 && row.bottom > picture.top + 3) faults.push(`over the picture: ${part.innerText}`);
      if (row.top < box(part).top - 6 || row.bottom > box(part).bottom + 6) faults.push(`runs out of its place: ${part.innerText}`);
    }
  });
  if (card.bottom > wall.top) faults.push("the card is behind the wall");
  for (const press of all(".even button")) if (box(press).bottom > innerHeight || box(press).top < wall.top || press.scrollWidth > press.clientWidth) faults.push("a press is cut off");
  return [...new Set(faults)];
}"""


def words_of_the_book(code):
    return [line for number, line in lines_in(code).items() if number in PARTS[2]]


def cut(words, start, most):
    """So many whole words from there on as have room in so many letters."""
    kept = ""
    for word in (words * 2)[start:]:
        if len(f"{kept} {word}".strip()) > most:
            break
        kept = f"{kept} {word}".strip()
    return kept


def as_long_as_it_goes(code, k):
    """One of many cards at their longest: the book's own words, and one of its own lines."""
    lines = words_of_the_book(code)
    words = " ".join(lines).split()
    longest = sorted((line for line in lines if len(line) <= LONGEST["line"]), key=len, reverse=True)
    start = k * (len(words) // SAMPLES)
    card = the_longest()
    return {**card, "title": {code: cut(words, start, LONGEST["title"])}, "quote": {code: longest[k % 25]},
            "points": [{code: cut(words, start + far, LONGEST["point"])} for far in (10, 25, 40)], "question": {code: cut(words, start, LONGEST["question"])}}  # fmt: skip


def test_these_are_the_numbers():
    assert LONGEST == {"question": 64, "title": 32, "point": 60, "line": 90}


@CODES
def test_the_longest_card_of_the_night_stands_whole_at_664(code, alone, opens):
    page = bring("the_longest_of_the_night_turned", alone, code, opens, SCREENS, size=LOW)
    assert LOW == (390, 664)
    faults = {}
    for k in range(SAMPLES):
        alone.held[0]["card"] = as_long_as_it_goes(code, k)
        alone.tell_state()
        page.wait_for_function("title => document.querySelector('.keep h1').textContent === title", arg=alone.held[0]["card"]["title"][code])
        found = page.evaluate(WHOLE)
        if found:
            faults[k] = found
    assert faults == {}, f"{len(faults)} of {SAMPLES}"
