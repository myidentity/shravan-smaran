"""The picture under her words is that of the moment her own line belongs to: after Again, after a stop, on the next day in mid-night, begun anew after the
last moment, and under every step of a question. How it comes, fades and is fetched stands in `test_page_pictures.py`."""

import pytest

from tests.made_pictures import IN, ROWS
from tests.page_alone_browser import STILL, alone, browser, has, opens, scroll_to, tap  # noqa: F401
from tests.page_browser import until, wait_for
from tests.page_server import FIRST, a_night

pytestmark = pytest.mark.browser

AT = {FIRST + after: name for after, name in ROWS}
STANDS = "document.querySelector('.moment .pic.in')?.dataset.key.slice(-7, -5) ?? null"
EVER = """() => {
  window.ever = new Set();
  window.look = () => { const pic = document.querySelector('.moment .pic.in'); if (pic) ever.add(pic.dataset.key.slice(-7, -5)); return [...ever]; };
  setInterval(look, 15);
}"""


def moment_of(line):
    return AT[max(at for at in AT if at <= line)]


def shows(page, line):
    page.wait_for_function(f"({STANDS}) === '{moment_of(line)}'")


@pytest.fixture
def book(alone, opens):
    """Somebody at a line, in a book in which each takes four seconds: nothing changes while a test looks."""

    def begin(line, furthest=None, way="ear", seconds=4.0, **phone):
        alone.read(a_night(lines=60, seconds_a_line=seconds))
        alone.be(line=line, furthest=furthest, way=way, finished=False)
        return opens(**phone)

    return begin


NOW = "Number(document.querySelector('.now')?.dataset.key)"


def test_after_again_and_after_a_stop_it_is_that_of_her_line(alone, book):
    """Line 256 is the only one of its moment: before it and after it another picture stands."""
    page = book(FIRST + 3, seconds=2.6)
    tap(page, "go_on")
    until(page, f"{NOW} === {FIRST + 4}")
    shows(page, FIRST + 4)
    tap(page, "again")
    assert page.evaluate(NOW) == FIRST + 4
    shows(page, FIRST + 4)
    tap(page, "pause")
    assert page.evaluate(NOW) == FIRST + 4
    shows(page, FIRST + 4)
    page.wait_for_timeout(3000)  # the clock goes on, the book stands still, and so does its picture
    assert page.evaluate(STANDS) == moment_of(FIRST + 4)
    tap(page, "go_on")
    shows(page, FIRST + 4)


def test_the_next_day_in_mid_night_the_book_opens_with_hers_and_with_no_other(alone, book):
    page = book(FIRST + 6, furthest=FIRST + 20, seconds=8.0)
    page.evaluate(EVER)
    tap(page, "go_on")
    shows(page, FIRST + 6)
    assert page.evaluate("look()") == ["02"], "neither the first one nor that of the furthest line has stood there"


def test_begun_anew_after_the_last_moment_it_is_the_first_again(alone, opens):
    alone.read(a_night(lines=9), None)
    alone.be(line=FIRST + 8, finished=False)
    page = opens()
    tap(page, "go_on")
    page.wait_for_selector(".phone.the-end")
    shows(page, FIRST + 8)
    page.evaluate(EVER)
    tap(page, "restart")
    until(page, "ever.has('01')")
    assert page.evaluate("look()") == ["04", "01"] and alone.you["furthest"] == FIRST + 8


def test_under_every_step_of_a_question_stands_that_of_her_line(alone, book):
    """Not that of the furthest line, nor of the sentence that stands under the answer: that one is of line 252, and hers is 254."""
    alone.answer = {**alone.answer, "book": alone.night["en"]["lines"][str(FIRST)]}
    page = book(FIRST + 2, furthest=FIRST + 30)
    tap(page, "go_on")
    shows(page, FIRST + 2)
    page.evaluate(EVER)
    tap(page, "ask")
    page.wait_for_selector(".open-now")
    shows(page, FIRST + 2)
    until(page, "window.call?.room")
    page.evaluate("message => call.svaram(message)", {"ask": alone.asks, "t": "thinking", "q": 7, "text": "Who?"})
    page.wait_for_selector("text=The book is thinking")
    shows(page, FIRST + 2)
    page.evaluate("message => call.svaram(message)", {"ask": alone.asks, "t": "answer", "q": 7, "text": "He.", "kind": "held"})
    page.wait_for_selector("text=He.")
    shows(page, FIRST + 2)
    tap(page, "back")
    page.wait_for_selector("text=Your place is kept.")
    tap(page, "ask")
    tap(page, "type")
    page.locator("textarea").fill("Who?")
    tap(page, "send")
    page.wait_for_selector(".rests")
    assert page.evaluate("look()") == ["02"], "one picture from the first step to the last"
    tap(page, "go_on")
    shows(page, FIRST + 2)


def test_a_question_from_the_text_has_the_picture_of_the_line_she_stands_at(alone, book):
    page = book(FIRST + 20, way="eye")
    tap(page, "go_on")
    page.wait_for_timeout(STILL)
    scroll_to(page, FIRST + 5)
    page.wait_for_timeout(STILL)
    tap(page, "ask")
    page.wait_for_selector(".open-now")
    line = alone.you["line"]
    assert line == FIRST + 5 and alone.you["furthest"] > FIRST + 7
    shows(page, line)
    tap(page, "type")
    page.wait_for_selector("textarea")
    shows(page, line)


@pytest.mark.parametrize("name", ["asking", "answer", "stopped", "the end"])
def test_one_that_cannot_be_had_leaves_the_paper_and_every_word_and_press(alone, opens, name):
    for file in (alone.folder / "pictures" / IN).iterdir():
        file.unlink()
    alone.read(a_night(lines=9), None)
    alone.be(line=FIRST + 8 if name == "the end" else FIRST + 2, finished=False)
    page = opens()
    tap(page, "go_on")
    if name in ("asking", "answer"):
        tap(page, "ask")
        page.wait_for_selector("text=I’m listening")
    if name == "answer":
        tap(page, "type")
        page.locator("textarea").fill("Who?")
        tap(page, "send")
        page.wait_for_selector("text=She has malaria.")
    if name == "stopped":
        tap(page, "pause")
        page.wait_for_selector("text=Your place is kept.")
    if name == "the end":
        page.wait_for_selector("text=You reached Milestone One.")
    page.wait_for_timeout(200)
    assert page.locator(".pic, #app img").count() == 0 and page.locator(".moment").count() == 1
    assert page.evaluate("getComputedStyle(document.querySelector('.moment'), '::after').content") == "none", "nor its tint on the bare paper"
    assert has(page, {"asking": "done", "answer": "hear_it", "stopped": "go_on", "the end": "ask"}[name])
    wait_for(page, lambda: alone.you["line"] >= FIRST + 2)
