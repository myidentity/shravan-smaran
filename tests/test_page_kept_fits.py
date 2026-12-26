"""Every screen of "What I kept from it", in both languages, on a high phone, a low one, a narrow one and the smallest: all of it on the screen, every press large enough and whole, one
language, and no word that nags or speaks of how it works."""

import re

import pytest

from tests.page_alone_browser import alone, browser, everything, opens  # noqa: F401
from tests.page_kept_screens import LONG_NAME, SCREENS, bring

pytestmark = pytest.mark.browser
SIZES = [(390, 844), (390, 664), (360, 640), (320, 568)]
KANNADA, LATIN = re.compile("[\u0c80-\u0cff]"), re.compile("[A-Za-z]")
NEVER = r"streak\w*|goal\w*|progress|recap|remind\w*|habit\w*|image\w*|download\w*|links?|shar(?:e|es|ing)|price\w*|consent|canvas|file\w*|blob|error|null|undefined|png"
ADDRESS = re.compile(r"http://127\.0\.0\.1:\d+")

FITS = """() => {
  const faults = [], wide = innerWidth, high = innerHeight, box = (node) => node.getBoundingClientRect();
  const all = (what) => [...document.querySelectorAll(what)].filter((node) => box(node).height > 0);
  if (document.documentElement.scrollWidth > wide || Math.round(box(document.querySelector(".phone")).top) !== 0 || box(document.querySelector(".phone")).bottom > high + 0.5) faults.push("the page is moved");
  const seen = Math.min(high, visualViewport.height), presses = all("button, input");
  const scrolls = (press) => { const list = press.closest(".to-choose"); return list !== null && list.scrollHeight > list.clientHeight + 1; };
  for (const press of presses) {
    const { left, right, top, bottom, width, height } = box(press), name = press.dataset.press ?? "her name", list = scrolls(press);
    if (width < 47.5 || height < 47.5) faults.push(`${name} is small: ${width} x ${height}`);
    if (left < 6 || right > wide - 6 || (!list && (top < 0 || bottom > seen - 6))) faults.push(`${name} is cut off: ${left} ${right} ${top} ${bottom}`);
    if (press.scrollWidth > press.clientWidth + 1 && press.matches("button")) faults.push(`${name} is too narrow for its word`);
    for (const word of press.querySelectorAll(".word-on, b")) if (box(word).left < left + 4 || box(word).right > right - 4) faults.push(`${name}: its word runs over its edge`);
    for (const other of presses) {
      const a = box(press), b = box(other);
      if (other !== press && a.left < b.right - 0.5 && b.left < a.right - 0.5 && a.top < b.bottom - 0.5 && b.top < a.bottom - 0.5 && !list && !scrolls(other)) faults.push(`${name} lies over ${other.dataset.press}`);
    }
  }
  const under = all(".send-row, .wall")[0] ? box(all(".send-row, .wall")[0]).top : seen;
  for (const words of all("h1, .notice:not(:empty), .the-words, .being-made p")) {
    const { left, right, top, bottom } = box(words);
    if (left < 6 || right > wide - 6 || top < 0 || bottom > seen) faults.push(`cut off: ${words.innerText}`);
    if (words.matches(".the-words, .holds-words h1") && bottom > under) faults.push(`under the presses: ${words.innerText}`);
    for (const press of presses) { const a = box(words), b = box(press); if (!scrolls(press) && a.left < b.right && b.left < a.right && a.top < b.bottom - 1 && b.top < a.bottom - 1) faults.push(`${words.innerText} lies over ${press.dataset.press}`); }
    const picture = all(".picture > *")[0];
    if (words.matches(".notice") && picture && box(words).top < box(picture).bottom && box(picture).top < box(words).bottom) faults.push("what is said lies over the picture");
  }
  const picture = all(".picture > *")[0];
  if (picture) {
    const { left, right, top, bottom, width, height } = box(picture);
    if (Math.abs(height / width - 1.5) > 0.01) faults.push(`the picture is pulled: ${width} x ${height}`);
    if (left < 6 || right > wide - 6 || top < box(all(".top .round")[0]).bottom - 1 || bottom > under + 1) faults.push("the picture is cut off");
  }
  const card = all(".to-choose")[0], wall = all(".wall")[0];
  if (card && all(".crown .row")[0] && box(wall).top < box(all(".crown .row")[0]).bottom) faults.push("the wall covers the heading");
  if (card && card.scrollHeight > card.clientHeight + 1 && getComputedStyle(card).overflowY !== "auto") faults.push("a card cannot be reached");
  if (card && card.clientHeight < Math.min(card.scrollHeight, 150)) faults.push(`so little is seen of the cards: ${card.clientHeight}`);
  if (card && wall.contains(card) && (box(card).bottom > box(all(".signs")[0]).top + 0.5 || box(card).top < box(wall).top)) faults.push("the cards run out of their place");
  for (const words of all(".to-choose:not(.many) .its-words > *")) if (words.scrollWidth > words.clientWidth + 1) faults.push(`cut: ${words.innerText}`);
  return [...new Set(faults)];
}"""


@pytest.mark.parametrize("code", ["en", "kn"])
@pytest.mark.parametrize("name", SCREENS)
def test_it_has_room_and_speaks_one_language(alone, opens, name, code):  # noqa: F811
    page, found = bring(name, alone, code, opens, size=SIZES[0]), {}
    for size in SIZES:
        page.set_viewport_size({"width": size[0], "height": size[1]})
        page.wait_for_timeout(200)
        found[size] = page.evaluate(FITS)
        said = ADDRESS.sub("", everything(page)).replace("English", "").replace("ಕನ್ನಡ", "").replace(LONG_NAME, "")
        assert {"en": KANNADA, "kn": LATIN}[code].search(said) is None, said
        assert not re.search(rf"\b({NEVER})\b", said, re.IGNORECASE), said
    assert {size: faults for size, faults in found.items() if faults} == {}


def how_wide(page):
    return page.evaluate("document.querySelector('.picture > *').getBoundingClientRect().width")


@pytest.mark.parametrize(("name", "least"), [("as_drawn", 340), ("was_sent", 318), ("takes_no_file_and_was_kept", 318), ("no_sheet", 318), ("copied", 318)])
def test_on_a_low_phone_the_picture_stays_as_large_as_it_can_be(alone, opens, name, least):  # noqa: F811
    """The book's sentence on it has letters of 46: at 318 wide they are 13.5 pixels high on the screen."""
    assert how_wide(bring(name, alone, "en", opens, size=(390, 664))) >= least
