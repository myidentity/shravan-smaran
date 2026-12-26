"""Every screen of the shelf on four sizes of a phone, in both languages: nothing is cut off, nothing stands over another thing, each press is large enough, all of it is in one language and
none of it is a word that must not stand there. Measured from outside of the page's own code."""

import re

import pytest

from tests.club_phone import KANNADA, LATIN
from tests.page_alone_browser import alone, browser, opens  # noqa: F401
from tests.page_alone_screens import bring
from tests.page_browser import settle
from tests.page_shelf_screens import ASKING, SCREENS, SHEETS
from tests.page_together_fits import everything
from tests.test_page_shelf_words import forbidden

pytestmark = pytest.mark.browser
SIZES = [(390, 844), (390, 664), (360, 640), (320, 568)]
SMALL = 48  # pixels: no press is lower or narrower

FITS = """() => {
  const faults = [], wide = innerWidth, high = innerHeight, box = (node) => node.getBoundingClientRect();
  const all = (what) => [...document.querySelectorAll(what)].filter((node) => box(node).height > 0);
  const over = (a, b) => a.left < b.right - 1 && b.left < a.right - 1 && a.top < b.bottom - 1 && b.top < a.bottom - 1;
  const rolls = document.querySelector(".rolls"), tabs = document.querySelector(".tabs"), foot = tabs ? box(tabs).top : high;
  if (document.documentElement.scrollWidth > wide || (rolls && getComputedStyle(rolls).overflowX !== "hidden")) faults.push("wider than the phone");
  if (tabs && Math.abs(box(tabs).bottom - high) > 1) faults.push("the foot does not stand at the foot");
  const presses = all("button"), name = (node) => `${node.dataset.press} ${node.dataset.value ?? ""}`;
  for (const press of presses) {
    const { left, right, top, bottom, width, height } = box(press), moves = rolls?.contains(press);
    if (width < %d || height < %d) faults.push(`${name(press)} is small: ${width} x ${height}`);
    if (left < 6 || right > wide - 6 || (!moves && (top < 0 || bottom > high))) faults.push(`${name(press)} is cut off`);
    if (!press.matches(".its-book") && press.scrollWidth > press.clientWidth + 1) faults.push(`${name(press)} is too narrow for what stands in it`);
    for (const other of presses) if (other !== press && moves === rolls?.contains(other) && !liesOnIts(press, other) && over(box(press), box(other))) faults.push(`${name(press)} over ${name(other)}`);
    if (!(press.getAttribute("aria-label") || press.innerText).trim()) faults.push(`nothing is read out of ${name(press)}`);
  }
  function liesOnIts(one, two) { return one.parentElement === two.parentElement && [one, two].some((each) => each.matches(".begins")); } // straight into the book of the same row
  const texts = all(".crown h1, .told-you > span, .says, .examples .word-on, .choice .word-on, .books .word-on > span, .three-found .reason, .three-found .why > span, .wall h1, .wall .about, .of-whom > *, .wall .main .word-on");
  if (texts.length === 0) faults.push("no words");
  const drawnAt = (words) => { // from the first letter to the last; as high as its rows are
    const range = document.createRange();
    range.selectNodeContents(words);
    const { left, right } = range.getBoundingClientRect(), { top, bottom } = box(words);
    return { left, right, top, bottom };
  };
  for (const words of texts) {
    const drawn = drawnAt(words), room = { ...drawn, right: drawn.right + 4 }; // two that stand side by side are not read as one
    if (drawn.left < 5 || drawn.right > wide - 5 || (!rolls && drawn.bottom > high)) faults.push(`cut off: ${words.innerText}`);
    if (words.scrollWidth > words.clientWidth + 1 && getComputedStyle(words).display !== "inline") faults.push(`runs out: ${words.innerText}`);
    for (const other of texts) if (other !== words && over(room, drawnAt(other))) faults.push(`written over: ${words.innerText}`);
    for (const press of presses) if (!press.contains(words) && moved(words) === moved(press) && over(drawn, box(press))) faults.push(`${name(press)} over ${words.innerText}`);
  }
  function moved(node) { return Boolean(rolls?.contains(node)); }
  // what stands under a book keeps clear of the board, and of the books of the next one
  const books = all(".books .stood"), boards = all(".books li");
  for (const words of all(".books .word-on")) if (books.some((book) => over(box(words), box(book)))) faults.push(`a book over ${words.innerText}`);
  if (boards.length) {
    const edge = box(document.querySelector(".bough .edge")).bottom, first = Math.min(...boards.slice(0, 2).map((one) => box(one).top));
    if (rolls.scrollTop === 0 && first < edge - 14) faults.push(`the first books hang in the tree: ${first} ${edge}`);
    if (rolls.scrollTop === 0 && Math.max(...all(".crown *").map((one) => box(one).bottom)) > first) faults.push("the head over the books");
  }
  const stands = document.querySelector(".one-book .stands");
  if (document.querySelector(".one-book") && !(stands && box(stands).height > 100 && box(stands).top >= box(document.querySelector(".crown .row")).top)) faults.push("the book of the sheet is not whole");
  if (stands && over(box(stands), box(document.querySelector("button.round")))) faults.push("the book over the arrow");
  return [...new Set(faults)];
}""" % (SMALL, SMALL)
TO_THE_END = "() => { const rolls = document.querySelector('.rolls'); if (rolls) rolls.scrollTop = 1e6; return !rolls || !document.querySelector('.tabs') || [...rolls.querySelectorAll('li')].every((one) => one.getBoundingClientRect().bottom <= document.querySelector('.tabs').getBoundingClientRect().top); }"


@pytest.mark.parametrize("code", ["en", "kn"])
@pytest.mark.parametrize("name", SCREENS)
def test_it_fits_on_every_phone_in_one_language_and_says_nothing_that_it_must_not(alone, opens, name, code):  # noqa: F811
    page = bring(name, alone, code, opens, SCREENS)
    settle(page)
    at_its_top = page.evaluate("document.querySelector('.rolls')?.scrollTop ?? 0")
    wrong = {}
    for wide, high in SIZES:
        page.set_viewport_size({"width": wide, "height": high})
        page.wait_for_timeout(150)
        page.evaluate("(top) => { const rolls = document.querySelector('.rolls'); if (rolls) rolls.scrollTop = top; }", at_its_top)
        faults = page.evaluate(FITS)
        if not page.evaluate(TO_THE_END):
            faults.append("the last of them cannot be seen whole")
        if faults:
            wrong[f"{wide} x {high}"] = faults
    assert wrong == {}, wrong
    pieces = everything(page)
    foreign = [piece for piece in pieces if (LATIN if code == "kn" else KANNADA).search(piece.replace("“Allow”", ""))]  # what stands on the phone's own button
    assert foreign == [] and {one: forbidden(one, code) for one in pieces if forbidden(one, code)} == {}
    assert not [one for one in pieces if re.search(r"\b20[2-9]\d\b", one)], "nobody can say when"


@pytest.mark.parametrize("name", ["words_at_length", "nothing_suits"])
def test_with_the_phones_keyboard_open_the_whole_field_is_seen(alone, opens, name):  # noqa: F811
    page = bring(name, alone, "kn", opens, SCREENS, size=(390, 664))
    page.locator(".mood textarea").focus()
    page.evaluate("document.documentElement.style.setProperty('--seen', '394px')")
    page.wait_for_timeout(100)
    field, foot = page.locator(".mood").bounding_box(), page.locator(".tabs").bounding_box()
    assert foot["y"] + foot["height"] == 394 and field["y"] >= 0 and field["y"] + field["height"] < foot["y"]


@pytest.mark.parametrize("name", [screen.__name__ for screen in ASKING] + list(SHEETS))
def test_each_of_them_has_the_arrow_and_one_press_in_words(alone, opens, name):  # noqa: F811
    page = bring(name, alone, "en", opens, SCREENS)
    where = ".wall .main" if name in SHEETS else ".is-heard .done-now" if name in ("she_speaks", "the_phone_asks") else ".choice button"
    assert page.locator("button.round").count() == 1 and page.locator(where).count() == 1
