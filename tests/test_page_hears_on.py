"""By ear the book goes on by itself: the last line of a milestone is over, two quiet seconds pass in which the screen says which one she has reached and what comes, and the next one is heard, with no
press. The press that stops the book stops that too; then the end stands there, with the press that goes on. Where no later one is here, the end and her cards come as they did."""

import pytest

from tests.page_alone_book import LAST, TWO, the_book
from tests.page_alone_browser import alone, browser, everything, has, opens, tap  # noqa: F401
from tests.page_browser import until, wait_for
from tests.page_cards_server import NIGHT, NIGHT_TWO
from tests.page_goes_on_screens import stands
from tests.page_hindi import foreign
from tests.page_second_book import FIRST_BOOK
from tests.phone import words_in
from tests.test_page_reads_on import FIRST_OF_TWO, NAME, REACHED
from tests.test_page_typed_only import MICROPHONE

pytestmark = pytest.mark.browser
CODES = pytest.mark.parametrize("code", ["en", "kn", "hi"])
SIZES = pytest.mark.parametrize("size", [(390, 844), (390, 664), (320, 568)], ids=lambda size: f"{size[0]}x{size[1]}")
GO_ON = "Go on to Milestone Two"
WATCHES = """(() => {
  window.sounds = []; const play = HTMLMediaElement.prototype.play;
  HTMLMediaElement.prototype.play = function () { sounds.push([this.src, performance.now()]); window.lastPlayed = this; return play.apply(this, arguments); };
})();"""


AT_ONCE = 1700  # milliseconds: less than the quiet between two of them
WHEN_IT_IS_OVER = "() => { window.over = null; lastPlayed.addEventListener('ended', () => (window.over ??= performance.now()), { capture: true }); }"


def hears_the_last_line(alone, opens, code="en", size=(390, 844), **her):  # noqa: F811
    alone.speaks(code)
    the_book(alone)
    alone.gives = list(NIGHT)
    alone.be(code, **{"line": LAST, "furthest": LAST - 1, "finished": False, **her})
    page = opens(locale=f"{code}-IN", size=size, script=WATCHES)
    tap(page, "go_on")
    page.wait_for_selector(".the-turn", timeout=15000)
    return page


def presses(server):
    return [(one["t"], one.get("night")) for one in server.heard if one["t"] in ("go_on", "restart", "pause", "ended", "leave")]


@CODES
@SIZES
def test_after_the_last_line_of_one_two_is_heard_by_itself(alone, opens, code, size):  # noqa: F811
    page = hears_the_last_line(alone, opens, code, size)
    assert page.locator(".goes-over .reached").inner_text().startswith(REACHED[code].split(".")[0].split("।")[0]) and page.locator(".goes-over h2").inner_text() == NAME[code]
    page.wait_for_timeout(300)
    assert page.locator(".goes-over .reached").inner_text().startswith(REACHED[code]) and TWO.called[code] in page.locator(".goes-over .its-name").inner_text()
    assert foreign(everything(page), code) == [] and page.locator(".wall button").evaluate_all("all => all.map((one) => one.dataset.press)") == ["ask", "pause"]
    assert page.locator(".wall button").evaluate_all("all => all.every((one) => one.getBoundingClientRect().bottom <= innerHeight && one.scrollWidth <= one.clientWidth)")
    assert page.evaluate("(document.querySelector('.goes-over').getBoundingClientRect().bottom <= document.querySelector('.wall').getBoundingClientRect().top)")
    wait_for(page, lambda: alone.you["place"] == "reading" and alone.you["line"] >= FIRST_OF_TWO)
    until(page, "!lastPlayed.paused")
    assert presses(alone) == [("go_on", None), ("ended", None), ("go_on", 2)], "no press of hers, and its end was told before"
    assert page.locator(".phone.sheet:not(.paged) .now").count() == 1 and len([one for one in alone.held if one["new"]]) == 3 and not has(page, "show")


def test_two_seconds_are_quiet_and_they_are_played_by_the_element_that_reads(alone, opens):  # noqa: F811
    """A phone lets a page go on for as long as that one sounds."""
    page = hears_the_last_line(alone, opens)
    for _ in range(3):  # also while the server speaks, which draws the page anew
        alone.tell_state()
        page.wait_for_timeout(250)
        assert page.evaluate("[lastPlayed.src.slice(0, 14), lastPlayed.paused]") == ["data:audio/wav", False]
    wait_for(page, lambda: alone.you["line"] >= FIRST_OF_TWO)
    played = page.evaluate("sounds")
    one, quiet, two = played[-3:]
    assert "/sound" in one[0]
    assert quiet[0].startswith("data:audio/wav") and "/sound" in two[0] and 1900 < two[1] - quiet[1] < 3500


def test_the_press_that_stops_the_book_stops_it_there_too_and_the_end_has_the_press_that_goes_on(alone, opens):  # noqa: F811
    page = hears_the_last_line(alone, opens)
    page.locator("button[data-press=pause]").wait_for()
    page.wait_for_timeout(850)
    page.locator("button[data-press=pause]").click()
    page.wait_for_selector(".phone.the-end")
    page.wait_for_timeout(2600)
    assert page.locator(".wall .main").all_inner_texts() == [GO_ON] and alone.you["place"] == "ended" and alone.you["furthest"] == LAST and ("pause", None) not in presses(alone)
    tap(page, "go_on", 2)
    wait_for(page, lambda: alone.you["place"] == "reading" and alone.you["line"] >= FIRST_OF_TWO)


def test_asked_in_these_seconds_nothing_goes_on_and_nothing_of_two_is_told(alone, opens):  # noqa: F811
    page = hears_the_last_line(alone, opens)
    page.wait_for_timeout(850)
    page.locator("button[data-press=ask]").click()
    page.wait_for_timeout(2900)
    assert alone.you["furthest"] == LAST and alone.you["place"] == "ended" and page.locator("[data-hold]").count() == 1 and ("go_on", 2) not in presses(alone)


@pytest.mark.parametrize("press", ["leave", "read"])
def test_nor_does_it_when_she_goes_or_takes_the_text(alone, opens, press):  # noqa: F811
    page = hears_the_last_line(alone, opens)
    page.wait_for_timeout(850)
    page.locator(f"button[data-press={press}]").click()
    page.wait_for_timeout(2900)
    assert alone.you["place"] == ("door" if press == "leave" else "text") and "ear" not in [one["way"] for one in alone.said("go_on") if one.get("night") == 2]
    assert (has(page, "suits") and alone.you["furthest"] == LAST) if press == "leave" else page.locator(f".page [data-line='{FIRST_OF_TWO}']").count() == 1


@pytest.mark.parametrize(("furthest", "opens_at", "press"), [(TWO.first + 60, TWO.first + 60, "go_on"), (TWO.last, TWO.first, "restart")], ids=["half", "read"])
def test_who_hears_one_once_more_hears_two_where_she_stopped_or_from_its_beginning(alone, opens, furthest, opens_at, press):  # noqa: F811
    page = hears_the_last_line(alone, opens, furthest=furthest)
    assert "Three cards" not in page.locator(".goes-over").inner_text() and ("left" in page.locator(".goes-over").inner_text()) == (press == "go_on")
    wait_for(page, lambda: alone.you["place"] == "reading" and alone.you["line"] >= opens_at)
    assert alone.you["line"] <= opens_at + 1 and presses(alone)[-1] == (press, 2)


@pytest.mark.parametrize("over", [False, True])
def test_after_the_newest_one_nothing_goes_on_and_her_cards_come(alone, opens, over):  # noqa: F811
    alone.goes_on = not over
    _, two = stands(alone, FIRST_BOOK, two=True, finished=False, cards=None)
    alone.gives_two = list(NIGHT_TWO)
    alone.be(line=two.last, furthest=two.last - 1, finished=False)
    page = opens(script=WATCHES)
    tap(page, "go_on")
    page.evaluate(WHEN_IT_IS_OVER)
    page.wait_for_selector(".keep", timeout=9000)
    assert page.evaluate("performance.now() - over") < AT_ONCE, "her cards wait for no quiet, where nothing goes on"
    assert "Milestone Two" in everything(page) and page.locator(".the-turn").count() == 0
    page.wait_for_timeout(2600)
    assert alone.you["place"] == "ended" and presses(alone)[-1] == ("ended", None)


def test_where_nobody_can_say_what_comes_the_end_stands_there(alone, opens):  # noqa: F811
    """The line is dead at the last line."""
    the_book(alone)
    alone.be(line=LAST, furthest=LAST - 1, finished=False)
    page = opens(script=WATCHES)
    alone.drop(stay_away=True)
    tap(page, "go_on")
    page.wait_for_selector(".phone.the-end", timeout=15000)
    assert words_in("en")["alone"]["the_end"][1] in everything(page) and not has(page, "go_on")
    alone.open = True
    page.wait_for_selector(".wall .main[data-press=go_on]", timeout=15000)
    page.wait_for_timeout(2600)
    assert alone.you["furthest"] == LAST and ("go_on", 2) not in presses(alone)


def test_in_a_book_that_is_asked_in_writing_only_the_press_opens_the_field_here_too(alone, opens):  # noqa: F811
    alone.typed_only = {("hi", FIRST_BOOK)}
    page = hears_the_last_line(alone, opens, "hi")
    assert page.evaluate(MICROPHONE) == 0
    page.wait_for_timeout(850)
    page.locator("button[data-press=ask]").click()
    page.wait_for_selector("textarea.ask")
    page.wait_for_timeout(2600)
    assert page.locator("textarea.ask").count() == 1 and alone.you["furthest"] == LAST and alone.said("ask") == []
