"""She reads the text herself: what counts as read, looking ahead, looking back, changing over, late letters."""

import pytest

from tests.finger import goes_by
from tests.page_alone_browser import STILL, alone, browser, has, opens, scroll_to, seen, settle, tap  # noqa: F401
from tests.page_browser import LOW, _font, until, wait_for
from tests.page_server import FIRST, a_night

pytestmark = pytest.mark.browser


def top_line(page):
    return seen(page)[0]


@pytest.fixture
def text(alone, opens):
    alone.read(a_night(lines=100))
    page = opens()
    settle(page)
    tap(page, "begin", "eye")
    page.wait_for_selector(".page")
    return page


def test_nothing_counts_until_the_page_has_stood_still_for_a_second(text, alone):
    text.wait_for_timeout(500)
    assert alone.said("view") == [] and alone.you["furthest"] == FIRST - 1
    wait_for(text, lambda: alone.said("view"))
    lines = seen(text)
    assert (alone.you["line"], alone.you["furthest"]) == (lines[0], lines[-1]) and lines[0] == FIRST
    assert alone.made == 1 and alone.you["place"] == "text" and text.evaluate("book().paused")


def test_a_finger_that_keeps_moving_fast_is_not_reading(text, alone):
    text.wait_for_timeout(STILL)
    said, before = len(alone.said("view")), dict(alone.you)
    for step in range(10):
        scroll_to(text, FIRST + 3 + 3 * step)
        text.wait_for_timeout(300)
    assert len(alone.said("view")) == said and alone.you == before
    text.wait_for_timeout(STILL)
    assert len(alone.said("view")) == said + 1
    assert alone.said("view")[-1]["first"] == FIRST + 30


def test_a_finger_that_keeps_moving_slowly_is_reading(text, alone):
    text.wait_for_timeout(STILL)
    said, furthest = len(alone.said("view")), alone.you["furthest"]
    goes_by(text, 60, 500, times=8)
    assert 2 <= len(alone.said("view")) - said <= 5, "she has not rested yet"
    assert alone.you["line"] > FIRST and alone.you["furthest"] > furthest
    text.wait_for_timeout(STILL)
    lines = seen(text)
    assert (alone.you["line"], alone.you["furthest"]) == (lines[0], lines[-1])


def test_a_fling_to_the_end_counts_for_nothing_until_she_says_so(text, alone):
    text.wait_for_timeout(STILL)
    before = dict(alone.you)
    scroll_to(text, FIRST + 95)
    text.wait_for_selector('button[data-press="read_far"]')
    assert (alone.you["line"], alone.you["furthest"]) == (before["line"], before["furthest"])
    text.wait_for_timeout(STILL)  # the button makes the page lower: she still stands at the same line
    lines = seen(text)
    assert lines[0] == FIRST + 95
    tap(text, "read_far")
    wait_for(text, lambda: alone.said("read_far"))
    assert (alone.you["line"], alone.you["furthest"]) == (lines[0], lines[-1])
    until(text, "!document.querySelector('button[data-press=read_far]')")


def test_a_press_on_i_have_read_this_far_after_she_has_scrolled_back_does_no_harm(text, alone):
    text.wait_for_timeout(STILL)
    scroll_to(text, FIRST + 95)
    text.wait_for_selector('button[data-press="read_far"]')
    text.wait_for_timeout(850)
    text.evaluate("document.querySelector('.page').scrollTop = 0")
    text.wait_for_timeout(100)
    text.locator('button[data-press="read_far"]').click()
    text.wait_for_timeout(100)
    assert alone.said("read_far") == [] and alone.you["line"] == FIRST and not has(text, "read_far")


def test_beside_a_question_asked_from_there_she_can_say_it_too(text, alone):
    text.wait_for_timeout(STILL)
    scroll_to(text, FIRST + 70)
    text.wait_for_selector('button[data-press="read_far"]')
    lines = seen(text)
    tap(text, "ask")
    tap(text, "type")
    text.locator("textarea").fill("Who?")
    tap(text, "read_far")
    wait_for(text, lambda: alone.you["furthest"] == lines[-1])
    assert text.locator("textarea").input_value() == "Who?" and not has(text, "read_far")


def test_the_same_screen_counts_again_after_she_has_listened(text, alone):
    text.wait_for_timeout(STILL)
    scroll_to(text, FIRST + 5)
    text.wait_for_timeout(STILL)
    tap(text, "listen_on")
    wait_for(text, lambda: alone.you["line"] >= FIRST + 7)
    tap(text, "read")
    text.wait_for_selector(".page")
    text.wait_for_timeout(STILL)
    scroll_to(text, FIRST + 5)
    text.wait_for_timeout(STILL)
    assert alone.you["line"] == FIRST + 5


@pytest.mark.parametrize("way", ["ear", "eye"])
def test_a_book_that_is_slow_to_come_still_begins_at_its_first_line(alone, opens, way):
    page = opens(script="""const real = window.fetch; window.fetch = async (...given) => {
      if (String(given[0]).startsWith("/night/")) await new Promise((go) => setTimeout(go, 2500));
      return real(...given); };""")
    tap(page, "begin", way)
    wait_for(page, lambda: alone.you and alone.you["furthest"] >= FIRST, seconds=8)
    assert alone.you["line"] == FIRST and not has(page, "read_far")


def test_a_flick_of_a_screenful_counts_and_looking_back_moves_only_her_place(text, alone):
    text.wait_for_timeout(STILL)
    many = len(seen(text))
    scroll_to(text, FIRST + many)
    text.wait_for_timeout(STILL)
    furthest = alone.you["furthest"]
    assert alone.you["line"] == FIRST + many and furthest >= FIRST + 2 * many - 1
    scroll_to(text, FIRST + 2)
    text.wait_for_timeout(STILL)
    assert (alone.you["line"], alone.you["furthest"]) == (FIRST + 2, furthest)


@pytest.mark.parametrize("event", ["pagehide", "visibilitychange"])
def test_a_page_that_is_closed_or_hidden_tells_at_once(text, alone, event):
    text.wait_for_timeout(STILL)
    said = len(alone.said("view"))
    scroll_to(text, FIRST + 4)
    text.wait_for_timeout(200)
    hide = "Object.defineProperty(document, 'hidden', { get: () => true, configurable: true });"
    text.evaluate(f"() => {{ {hide} (('{event}' === 'pagehide') ? window : document).dispatchEvent(new Event('{event}')); }}")
    text.wait_for_timeout(200)
    assert len(alone.said("view")) == said + 1 and alone.you["line"] == FIRST + 4


def test_a_hidden_page_does_not_count_by_the_clock(text, alone):
    text.wait_for_timeout(STILL)
    text.evaluate("Object.defineProperty(document, 'hidden', { get: () => true, configurable: true })")
    said = len(alone.said("view"))
    scroll_to(text, FIRST + 5)
    text.wait_for_timeout(STILL)
    assert len(alone.said("view")) == said


def test_from_the_ear_to_the_eye_the_text_opens_at_her_sentence(alone, opens):
    alone.read(a_night(lines=100))
    alone.be(line=FIRST + 40)
    page = opens()
    settle(page)
    tap(page, "go_on")
    until(page, "book().currentTime > 40.3 && !book().paused")
    page.wait_for_timeout(900)
    page.locator('button[data-press="read"]').click()
    assert page.evaluate("book().paused")
    line = page.evaluate("Number(document.querySelector('.kept').dataset.line)")
    assert top_line(page) == line and line in (FIRST + 41, FIRST + 42)
    page.wait_for_selector("text=You listened up to here")
    wait_for(page, lambda: alone.you["place"] == "text" and alone.you["way"] == "eye")
    assert alone.said("go_on")[-1]["line"] == line
    page.wait_for_timeout(STILL)
    assert alone.you["line"] == line


def test_from_the_eye_to_the_ear_the_book_sounds_at_the_first_line_in_view(text, alone):
    text.wait_for_timeout(STILL)
    scroll_to(text, FIRST + 7)
    text.wait_for_timeout(300)  # not a second yet: a press counts at once
    text.evaluate("""() => { const real = HTMLMediaElement.prototype.play; window.at = null;
      HTMLMediaElement.prototype.play = function () { if (this.src.includes('/sound/')) window.at ??= this.currentTime; return real.call(this); }; }""")
    text.locator('button[data-press="listen_on"]').click()
    assert text.evaluate("window.at") == pytest.approx(7, abs=0.1)
    wait_for(text, lambda: alone.you["place"] == "reading")
    assert alone.you["way"] == "ear" and alone.you["line"] in (FIRST + 7, FIRST + 8)
    kinds = [message["t"] for message in alone.heard]
    assert kinds.index("go_on") > max(k for k, kind in enumerate(kinds) if kind == "view")


def test_whoever_only_looks_ahead_is_read_to_from_where_she_was(text, alone):
    text.wait_for_timeout(STILL)
    scroll_to(text, FIRST + 80)
    text.wait_for_timeout(300)
    text.locator('button[data-press="listen_on"]').click()
    until(text, "!book().paused")
    assert text.evaluate("book().currentTime") < 2
    wait_for(text, lambda: alone.you["place"] == "reading")
    assert alone.you["line"] < FIRST + 3 and alone.you["furthest"] < FIRST + 30


def test_every_line_can_stand_at_the_top_also_the_last(alone, opens):
    alone.read(a_night(lines=60), None)
    alone.be("en", "door", "eye", FIRST + 59, finished=False)
    page = opens(size=LOW)
    settle(page)
    tap(page, "go_on")
    page.wait_for_selector(".page")
    page.wait_for_timeout(STILL)
    assert top_line(page) == FIRST + 59 and alone.you["line"] == FIRST + 59
    page.wait_for_selector("text=You reached Milestone One.")
    assert has(page, "restart")
    assert "left" not in page.locator(".wall").inner_text(), "beside the end of the night no minutes are left"


def test_letters_that_come_late_leave_her_at_her_line(alone, opens):
    alone.read(a_night(lines=100, texts={"en": {FIRST + k: "He walked along the river until the evening came. " * (1 + k % 3) for k in range(100)}}))
    alone.be("en", "door", "eye", FIRST + 50)

    def late(route):
        if "gstatic" in route.request.url:
            held.append(route)  # the letters themselves come later
        else:
            _font(route)

    held = []
    page = opens(late_fonts=late)
    tap(page, "go_on")
    page.wait_for_selector(".page")
    assert top_line(page) == FIRST + 50
    for route in held:
        _font(route)
    page.wait_for_timeout(400)
    assert top_line(page) == FIRST + 50
    page.add_style_tag(content=".page p { font-size: 25px !important; line-height: 1.7 !important }")  # as large letters would
    page.wait_for_timeout(100)
    assert top_line(page) == FIRST + 50
    page.wait_for_timeout(STILL)
    assert alone.you["line"] == FIRST + 50


def test_from_the_beginning_moves_her_place_and_not_how_far_she_may_ask(alone, opens):
    alone.read(a_night(lines=60))
    alone.be("en", "door", "eye", FIRST + 30, FIRST + 33)
    page = opens()
    tap(page, "restart")
    page.wait_for_selector(".page")
    page.wait_for_timeout(STILL)
    assert alone.said("restart")[0]["way"] == "eye"
    assert alone.you["line"] == FIRST and alone.you["furthest"] == FIRST + 33
