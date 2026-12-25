"""How long a card of the night may be. Its back stands whole on the lowest phone, with both presses in view, at the longest that `book.cards.LONGEST` and
`TOGETHER` let through, in both languages, with the book's own words."""

import pytest

from book.cards import LONGEST, TOGETHER
from book.night import PARTS, lines_in
from tests.page_alone_browser import alone, browser, opens  # noqa: F401
from tests.page_alone_screens import bring
from tests.page_browser import LOW
from tests.page_cards_screens import SCREENS, the_longest

pytestmark = pytest.mark.browser
CODES = pytest.mark.parametrize("code", ["en", "kn"])
SAMPLES = 50
SHAPES = [(90, 90), (60, 60, 60), (90, 60, 30), (90, 45, 45), (75, 75, 30)]  # the points of a card, as long as they may be together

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


def as_long_as_it_goes(code, k, shape):
    """One of many cards at their longest: the book's own words, and one of its own lines."""
    lines = words_of_the_book(code)
    words = " ".join(lines).split()
    longest = sorted((line for line in lines if len(line) <= LONGEST["line"]), key=len, reverse=True)
    start = k * (len(words) // SAMPLES)
    return {**the_longest(), "title": {code: cut(words, start, LONGEST["title"])}, "quote": {code: longest[k % 25]},
            "points": [{code: cut(words, start + far, most)} for far, most in zip((10, 30, 50), shape, strict=False)], "question": {code: cut(words, start, LONGEST["question"])}}  # fmt: skip


def test_these_are_the_numbers():
    assert LONGEST == {"question": 90, "title": 32, "point": 90, "line": 90} and TOGETHER == 180
    assert all(sum(shape) == TOGETHER and max(shape) <= LONGEST["point"] for shape in SHAPES)


def faults_of(page, server, code, shape, step=1):
    """What does not fit, of all these cards one after the other: {which: what}."""
    faults = {}
    for k in range(0, SAMPLES, step):
        card = server.held[0]["card"] = as_long_as_it_goes(code, k, shape)
        server.tell_state()
        page.wait_for_function("title => document.querySelector('.keep h1').textContent === title", arg=card["title"][code])
        found = page.evaluate(WHOLE)
        if found:
            faults[k] = found
    return faults


@CODES
@pytest.mark.parametrize("shape", SHAPES)
def test_the_longest_card_of_the_night_stands_whole_at_664(shape, code, alone, opens):
    page = bring("the_longest_of_the_night_turned", alone, code, opens, SCREENS, size=LOW)
    assert LOW == (390, 664)
    assert faults_of(page, alone, code, shape) == {}
