"""Somebody of a club asks, just for this reader, for what comes later. The press says "Read on" and leads where "And then?" led; a club's milestones are not theirs alone to open, so none is offered at an end."""

import pytest

from tests.page_not_yet_screens import sentence
from tests.page_server import FIRST, a_night
from tests.page_together_browser import browser, club, friend, live, phone, press, until, wait_for, words  # noqa: F401

pytestmark = pytest.mark.browser
LINES = 40


@pytest.fixture
def asked(club, phone):  # noqa: F811
    """`tells_at`: the later line that tells it. The book is read to them at FIRST + 2, a line taking nine seconds."""

    def go(code="en", which="held_here", tells_at=None, line=FIRST + 2):
        club.read(a_night(lines=LINES, seconds_a_line=9, seconds=LINES * 9))
        club.be(code, "paused", "Amma", line=line).people = [friend(0, "reading", FIRST + 6)]
        page = phone(locale=f"{code}-IN")
        press(page, "ask")
        until(page, "window.call?.room")
        page.evaluate("call.join('svaram')")
        until(page, "call.published.length > 0")
        for message in ({"t": "thinking", "text": "Who comes?"}, {"t": "answer", "kind": "held", "text": sentence(code, which), **({"tells_at": tells_at} if tells_at else {})}):
            page.evaluate("(message) => call.svaram(message)", {"ask": club.asks, "q": 7, **message})
        page.wait_for_selector(".quoted")
        return page

    return go


def told(page):
    return [one.strip() for one in page.locator(".told").inner_text().split("\n") if one.strip()]


@pytest.mark.parametrize(("code", "word"), [("en", "Read on"), ("kn", "ಮುಂದೆ ಓದಿ ಹೇಳಿ")])
def test_the_press_says_read_on_and_the_book_goes_on_in_that_tap(asked, club, code, word):  # noqa: F811
    page = asked(code, tells_at=FIRST + 22)
    main = page.locator(".wall .main")
    assert main.inner_text().strip() == word and main.get_attribute("data-press") == "go_on" and page.locator(".lock").count() == 1
    minutes = {"en": "About 3 minutes from here.", "kn": "ಇಲ್ಲಿಂದ ಸುಮಾರು 3 ನಿಮಿಷ."}
    assert told(page) == [sentence(code, "held_here"), minutes[code]]
    live(page)
    press(page, "go_on")
    assert not page.evaluate("book().paused")
    wait_for(page, lambda: club.said("go_on"))
    assert club.said("go_on")[-1].get("night") is None


def test_at_the_last_line_no_milestone_is_opened_from_here(asked, club):  # noqa: F811
    page = asked(which="held_in", tells_at=FIRST + LINES + 3, line=FIRST + LINES - 1)
    assert told(page) == [sentence("en", "held_in")] and page.locator(".wall .main").inner_text().strip() == "Read on"
