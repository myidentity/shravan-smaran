"""Every screen of the shelf of clubs on four sizes of a phone, in both languages: nothing is cut off, nothing stands over another thing, each press is large enough, the app's own words are in one language
and none of them is a word that must not stand there. Measured from outside of the page's own code."""

import re

import pytest

from tests.club_phone import KANNADA, LATIN
from tests.page_browser import settle
from tests.page_clubs_browser import browser, clubs, opens, word  # noqa: F401
from tests.page_clubs_screens import ASKING, NOT_ALONG, SCREENS, SHEETS, bring
from tests.page_server import PAGE
from tests.page_together_fits import everything
from tests.test_page_clubs_words import forbidden

pytestmark = pytest.mark.browser
SIZES = [(390, 844), (390, 664), (360, 640), (320, 568)]

FITS = """() => {
  const faults = [], wide = innerWidth, high = innerHeight, box = (node) => node.getBoundingClientRect();
  const all = (what) => [...document.querySelectorAll(what)].filter((node) => box(node).height > 0);
  const over = (a, b) => a.left < b.right - 1 && b.left < a.right - 1 && a.top < b.bottom - 1 && b.top < a.bottom - 1;
  const rolls = document.querySelector(".rolls"), wall = document.querySelector(".wall"), moves = (node) => Boolean(rolls?.contains(node));
  if (document.documentElement.scrollWidth > wide || (rolls && rolls.scrollWidth > rolls.clientWidth)) faults.push("wider than the phone");
  if (Math.abs(box(wall).bottom - high) > 1) faults.push("the wall does not stand at the foot");
  if (rolls && Math.abs(box(rolls).bottom - box(wall).top) > 27) faults.push("the shelf ends before the foot"); // whose corners are round: the boards are seen behind them
  const presses = all("button"), name = (node) => `${node.dataset.press} ${node.dataset.value ?? ""}`;
  for (const press of presses) {
    const { left, right, top, bottom, width, height } = box(press), small = press.closest(".examples") ? 44 : 48;
    if (width < small || height < small) faults.push(`${name(press)} is small: ${width} x ${height}`);
    if (left < 6 || right > wide - 6 || (!moves(press) && (top < 0 || bottom > high))) faults.push(`${name(press)} is cut off`);
    if (press.scrollWidth > press.clientWidth + 1) faults.push(`${name(press)} is too narrow for what stands in it`);
    for (const other of presses) if (other !== press && moves(press) === moves(other) && over(box(press), box(other))) faults.push(`${name(press)} over ${name(other)}`);
    if (!(press.getAttribute("aria-label") || press.innerText).trim()) faults.push(`nothing is read out of ${name(press)}`);
  }
  const texts = all(".crown h1, .told-you > span, .says, .examples .word-on, .choice .word-on, .its-club .word-on > span, .the-evening h2, .the-evening p, .plank > span, .wall > p, .its-way b, .its-way p > span, .foot .word-on");
  if (texts.length === 0) faults.push("no words");
  const drawnAt = (words) => { // from the first letter to the last; as high as its rows are
    const range = document.createRange();
    range.selectNodeContents(words);
    const { left, right } = range.getBoundingClientRect(), { top, bottom } = box(words);
    return { left, right, top, bottom };
  };
  for (const words of texts) {
    const drawn = drawnAt(words);
    if (drawn.left < 5 || drawn.right > wide - 5 || (!moves(words) && drawn.bottom > high)) faults.push(`cut off: ${words.innerText}`);
    if (words.scrollWidth > words.clientWidth + 1 && getComputedStyle(words).display !== "inline") faults.push(`runs out: ${words.innerText}`);
    for (const other of texts) if (other !== words && moves(words) === moves(other) && over(drawn, drawnAt(other))) faults.push(`written over: ${words.innerText}`);
    for (const press of presses) if (!press.contains(words) && moves(words) === moves(press) && over(drawn, box(press))) faults.push(`${name(press)} over ${words.innerText}`);
    if (parseFloat(getComputedStyle(words).fontSize) < 14) faults.push(`in small letters: ${words.innerText}`);
  }
  // what is said of a club keeps clear of its sign, and its name of the arrow
  for (const club of all(".its-club")) {
    const words = [...club.querySelectorAll(".word-on > span")].map(drawnAt), [title] = words;
    if (words.some((one) => over(one, box(club.querySelector(".way-sign"))))) faults.push(`over its sign: ${club.innerText.slice(0, 20)}`);
    if (over(title, box(club.querySelector(".sign")))) faults.push(`its name over the arrow: ${club.innerText.slice(0, 20)}`);
  }
  const dolls = all(".puppet"), beside = document.querySelector(".the-evening > .word-on");
  if (beside && dolls.some((doll) => over(box(doll), drawnAt(beside)))) faults.push("a puppet over the words of the evening");
  if (rolls && rolls.scrollTop === 0) {
    const edge = box(document.querySelector(".bough .edge")).bottom, first = box(document.querySelector(".clubs-hung > li")).top;
    if (first < edge - 14) faults.push(`the first board hangs in the tree: ${first} ${edge}`);
    if (Math.max(...all(".crown *").map((one) => box(one).bottom)) > first) faults.push("the head over the boards");
  }
  const plank = document.querySelector(".plank");
  if (plank) {
    if (box(plank).top < box(document.querySelector(".crown .edge")).bottom - 14 || box(plank).bottom > box(wall).top) faults.push("the board of the sheet is not whole");
    for (const drawn of all(".wall .stands, .wall .lean")) if (over(box(plank), box(drawn))) faults.push("the board over what stands there");
  }
  return [...new Set(faults)];
}"""
TO_THE_END = """() => { const rolls = document.querySelector('.rolls'); if (rolls) rolls.scrollTop = 1e6;
  return !rolls || [...rolls.querySelectorAll('li')].at(-1).getBoundingClientRect().bottom <= document.querySelector('.at-foot').getBoundingClientRect().top; }"""
THEIR_OWN = """() => [...document.querySelectorAll(".own")].flatMap((one) => [one, ...one.children].map((part) => part.textContent.trim()))"""  # what somebody wrote who started a club


@pytest.mark.parametrize("code", ["en", "kn"])
@pytest.mark.parametrize("name", SCREENS)
def test_it_fits_on_every_phone_in_one_language_and_says_nothing_that_it_must_not(clubs, opens, name, code):  # noqa: F811
    page = bring(name, clubs, opens, code)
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
    theirs = {club[part] for club in clubs.visit["shelf"]["clubs"] for part in ("name", "about") if club[part]} | set(page.evaluate(THEIR_OWN))
    pieces = [_without(piece, theirs) for piece in everything(page)]
    foreign = [piece for piece in pieces if (LATIN if code == "kn" else KANNADA).search(piece.replace("“Allow”", ""))]  # what stands on the phone's own button
    assert foreign == [] and {one: forbidden(one, code) for one in pieces if forbidden(one, code)} == {}
    assert not [one for one in pieces if re.search(r"\d", re.sub(r"\bಮೈಲಿಗಲ್ಲು \d\b", "", one))], "no number stands there but that of a milestone"


def _without(piece, theirs):
    """What the app says in it. A name is read out together with the app's own words."""
    for one in sorted(theirs, key=len, reverse=True):
        piece = piece.replace(one, "").replace(one.rstrip(". "), "")
    return piece


@pytest.mark.parametrize("name", ["words_at_length", "nothing_suits"])
def test_with_the_phones_keyboard_open_the_whole_field_is_seen(clubs, opens, name):  # noqa: F811
    page = bring(name, clubs, opens, "kn", size=(390, 664))
    page.locator(".mood textarea").focus()
    page.evaluate("document.documentElement.style.setProperty('--seen', '394px')")
    page.wait_for_timeout(100)
    field, foot = page.locator(".mood").bounding_box(), page.locator(".at-foot").bounding_box()
    assert foot["y"] + foot["height"] == 394 and field["y"] >= 0 and field["y"] + field["height"] < foot["y"]


@pytest.mark.parametrize("name", [*(screen.__name__ for screen in ASKING), *SHEETS, *NOT_ALONG])
def test_each_of_them_has_the_arrow_and_one_press_in_words(clubs, opens, name):  # noqa: F811
    page = bring(name, clubs, opens, "en")
    of_the_wall = name in SHEETS or name in NOT_ALONG
    where = ".wall .main" if of_the_wall else ".is-heard .done-now" if name in ("she_speaks", "the_phone_asks") else ".choice button"
    assert page.locator("button.round").count() == 1 and page.locator(where).count() == 1
    assert of_the_wall or page.locator(".at-foot button").all_inner_texts() == [word("en", "start_own", "evening")], "a club of her own is always in sight"


@pytest.mark.parametrize("name", [name for name in SCREENS if name not in SHEETS and name not in NOT_ALONG])
@pytest.mark.parametrize("code", ["en", "kn"])
def test_wherever_one_of_the_three_is_seen_it_says_that_the_app_plays_them(clubs, opens, name, code):  # noqa: F811
    page = bring(name, clubs, opens, code)
    row = page.locator(".the-evening")
    if name.startswith("found_") or name == "the_evening_is_over":
        assert page.locator(".puppet").count() == 0
        return
    all_three, real = word(code, "not_real", "evening")
    assert row.locator(".puppet").count() == 3 and row.locator("p").all_inner_texts() == [all_three, real] and row.locator("p").first.is_visible()
    assert row.locator("[aria-hidden=true] .puppet").count() == 3, "that sentence is what is read out for them"


def test_a_name_without_a_gap_stays_on_its_board(clubs, opens):  # noqa: F811
    clubs.stands([{**clubs.visit["shelf"]["clubs"][0], "name": "W" * 40, "about": "w" * 80}])
    page = opens("en", size=(320, 568))
    assert page.evaluate(FITS) == []
    page.wait_for_timeout(850)
    page.locator(".its-club").click()
    page.wait_for_selector(".one-club")
    page.set_viewport_size({"width": 390, "height": 664})
    page.wait_for_timeout(150)
    assert page.evaluate(FITS) == []


def test_every_screen_that_the_shelf_knows_is_gone_through():
    """`PHASES` of its screens, each with the one that shows it here; the sheet and "not here any more" are in `SHEETS` and `NOT_ALONG`."""
    shows = {
        "whole": "the_clubs", "hears": "she_speaks", "looks": "looking", "found": "found_three", "nothing": "nothing_suits", "late": "too_long", "enough": "used_up", "refused": "mic_refused",
        "unheard": "nothing_heard",
    }  # fmt: skip
    code = (PAGE / "js" / "clubs" / "screens.js").read_text(encoding="utf-8")
    known = re.search(r"const PHASES = \{ (.+) \};", code)[1].split(", ")
    assert {one.split(":")[0] for one in known} == set(shows) and set(shows.values()) <= set(SCREENS)
