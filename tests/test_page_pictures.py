"""The picture of each moment, by ear: which one stands under the words, when it is fetched, the fade from one to the next, and what happens when one
does not come. The made-up night has five moments and four pictures (`tests/made_pictures.py`); Kannada has seconds of its own."""

import pytest

from tests.made_pictures import IN, ROWS
from tests.page_alone_browser import PHONE, alone, browser, opens, tap  # noqa: F401
from tests.page_browser import FONTS, _font, until
from tests.page_server import FIRST

pytestmark = pytest.mark.browser

AT = {FIRST + after: name for after, name in ROWS}  # the line at which each moment begins
LAST_MOMENT = max(AT)
WATCH = """
  window.seen = [];
  window.asked = [];
  const marked = () => Number(document.querySelector(".sheet p.now")?.dataset.key ?? 0);
  const name = (pic) => pic?.dataset.key.slice(-7, -5) ?? null;
  setInterval(() => {
    const pics = [...document.querySelectorAll(".moment .pic")].filter((pic) => getComputedStyle(pic).display !== "none");
    if (marked()) seen.push({ line: marked(), at: window.book?.().currentTime ?? 0, comes: name(pics.find((pic) => pic.matches(".in"))), goes: name(pics.find((pic) => pic.matches(".out"))) });
  }, 40);
  const fetched = window.fetch;
  window.fetch = (address, ...more) => {
    if (String(address).includes("/picture/")) asked.push({ name: String(address).slice(-7, -5), line: marked() });
    return fetched(address, ...more);
  };
"""


def moment_of(line):
    """The picture that belongs to a line: the one of the last row at or before it."""
    return AT[max(at for at in AT if at <= line)]


def read_to(page, line):
    tap(page, "begin", "ear")
    page.wait_for_function(f"seen.some((one) => one.line >= {line})", timeout=1000 * (line - FIRST + 8))
    return page.evaluate("seen")


@pytest.mark.parametrize("locale", ["en-IN", "kn-IN"])
def test_by_ear_each_picture_stands_under_the_words_from_its_own_line_and_never_before(alone, opens, locale):
    page = opens(locale=locale, script=WATCH)
    seen = read_to(page, LAST_MOMENT + 1)
    early = [one for one in seen if one["comes"] not in (None, moment_of(one["line"]))]
    assert early == [], "a picture of another moment stood under her line"
    assert {one["line"]: one["comes"] for one in seen if one["comes"]}.items() >= {line: name for line, name in AT.items()}.items(), "each came at its line"


@pytest.mark.parametrize(("locale", "stands"), [("en-IN", "02"), ("kn-IN", "01")])
def test_kannada_changes_its_picture_by_its_own_seconds(alone, opens, locale, stands):
    """Line 254 begins at 2.0 s in English and at 3.5 s in Kannada: between them a Kannada page still shows the first picture."""
    seen = read_to(opens(locale=locale, script=WATCH), FIRST + 4)
    assert {one["comes"] for one in seen if 2.3 <= one["at"] <= 3.3 and one["comes"]} == {stands}


def test_the_next_one_is_fetched_when_the_line_before_its_own_begins_and_none_twice(alone, opens):
    page = opens(script=WATCH)
    read_to(page, LAST_MOMENT + 1)
    asked = page.evaluate("asked")
    names = [one["name"] for one in asked]
    assert sorted(names) == ["01", "02", "03", "04"], "the one that comes back is not fetched twice"
    assert asked[0] == {"name": "01", "line": 0}, "the first of a visit before the book opens"
    own = {name: min(line for line, of in AT.items() if of == name) for name in AT.values()}
    for one in asked[1:]:  # it asks while it draws the line before the picture's own: the one before that still stands on the screen
        assert one["line"] == own[one["name"]] - 2, one


def test_one_that_cannot_be_had_leaves_the_paper_and_the_reading_goes_on(alone, opens):
    (alone.folder / "pictures" / IN / "02.webp").unlink()
    page = opens(script=WATCH)
    seen = read_to(page, FIRST + 5)
    assert all(one["comes"] != "02" for one in seen) and any(one["comes"] == "03" for one in seen)
    held = [one for one in seen if FIRST + 2 <= one["line"] < FIRST + 4]
    assert held and all(one["comes"] is None for one in held), "the paper stands where no picture came"
    assert page.evaluate("[...document.images].every((image) => image.naturalWidth > 0)"), "no broken image"


def test_one_that_gets_no_answer_holds_up_neither_the_sound_nor_the_words(alone, browser):  # noqa: F811
    context = browser.new_context(viewport={"width": PHONE[0], "height": PHONE[1]}, locale="en-IN", has_touch=True, reduced_motion="reduce")
    context.route(FONTS, _font)
    context.route(f"**/picture/{IN}/02.webp", lambda route: None)  # never answered
    page = context.new_page()
    page.add_init_script(WATCH)
    page.add_init_script("window.sounds = []; const play = HTMLMediaElement.prototype.play; HTMLMediaElement.prototype.play = function () { sounds.push(this); return play.apply(this, arguments); }; window.book = () => sounds.find((sound) => sound.src.includes('/sound/')) ?? new Audio();")
    page.goto(f"{alone.address}/")
    seen = read_to(page, FIRST + 5)
    assert any(one["comes"] == "03" for one in seen) and all(one["comes"] != "02" for one in seen)
    assert page.evaluate("!book().paused && book().currentTime > 4")
    context.close()


def moving(browser, alone, script=""):  # noqa: F811
    """A phone that has not asked for less motion: only such a one sees a fade."""
    context = browser.new_context(viewport={"width": PHONE[0], "height": PHONE[1]}, locale="en-IN", has_touch=True)
    context.route(FONTS, _font)
    page = context.new_page()
    page.add_init_script(WATCH + script)
    page.goto(f"{alone.address}/")
    page.wait_for_selector("button")
    return context, page


def test_from_one_to_the_next_is_a_fade_of_900_ms_that_begins_with_the_new_line(alone, browser):  # noqa: F811
    context, page = moving(browser, alone)
    seen = read_to(page, FIRST + 3)
    both = [one for one in seen if one["comes"] == "02" and one["goes"] == "01"]
    assert both and both[0]["line"] == FIRST + 2, "the old one goes while the new one comes, from the new line on"
    assert not [one for one in seen if one["goes"] and one["line"] < FIRST + 2]
    fade = "document.querySelector('.pic.in').getAnimations()[0]"
    assert page.evaluate(f"{fade}.effect.getTiming().duration") == 900
    context.close()


def test_a_drawing_in_the_middle_of_a_fade_begins_nothing_anew(alone, browser):  # noqa: F811
    context, page = moving(browser, alone)
    tap(page, "begin", "ear")
    page.wait_for_function(f"seen.some((one) => one.line === {FIRST + 2} && one.comes === '02')", timeout=9000)
    page.evaluate("() => { window.node = document.querySelector('.pic.in'); window.fade = node.getAnimations()[0]; }")
    page.wait_for_function(f"seen.at(-1).line === {FIRST + 3}", timeout=6000)  # the page has drawn again, at a new line of the same moment
    assert page.evaluate("node.isConnected && node === document.querySelector('.pic.in')"), "the same node"
    assert page.evaluate("fade !== undefined && (node.getAnimations()[0] ?? fade) === fade"), "and the same fade, or it is over"
    context.close()


def test_with_reduced_motion_it_is_a_cut(alone, opens):
    page = opens(script=WATCH)
    seen = read_to(page, FIRST + 3)
    assert not [one for one in seen if one["goes"]], "nothing fades away: the old one is gone at once"
    assert page.evaluate("document.querySelector('.pic.in').getAnimations().length") == 0


@pytest.mark.parametrize("wide", [320, 390, 412, 430])
def test_the_picture_is_as_wide_as_the_sheet_and_no_word_lies_on_it(alone, opens, wide):
    page = opens(size=(wide, 844), script=WATCH)
    read_to(page, FIRST + 1)
    box = page.evaluate("""() => {
      const of = (what) => document.querySelector(what).getBoundingClientRect();
      return { sheet: of(".sheet").width, picture: of(".pic.in").width, left: of(".pic.in").left - of(".sheet").left, words: of(".sheet .words").bottom, room: of(".moment").top, panel: of(".wall").top, foot: of(".pic.in").bottom };
    }""")
    assert box["picture"] == box["sheet"] == wide and box["left"] == 0, "no bare strip beside it"
    assert box["words"] <= box["room"] + 0.5, "the words end where the picture's room begins"
    assert box["foot"] - box["panel"] == pytest.approx(24, abs=0.5), "its foot stands behind the panel"


def test_the_browsers_own_bar_is_paper_where_the_book_is_read_and_the_trees_elsewhere(alone, opens):
    page = opens(script=WATCH)
    bar = """[...document.querySelectorAll("meta[name='theme-color']")].map((meta) => meta.content)"""
    assert page.evaluate(bar) == ["rgb(69, 24, 79)"] * 2
    read_to(page, FIRST + 1)
    assert page.evaluate(bar) == ["rgb(245, 240, 227)"] * 2
