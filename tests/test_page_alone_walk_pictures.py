"""The whole part from its first line to its last, by ear, without a reload: the book's own lines and the table of its pictures, and a made-up sound. Each of
the sixteen changes is seen at its line, with a stop, a question aloud, one in writing and "And then?" between them."""

import pytest

from tests.page_alone_book import BOOK, LAST, the_book
from tests.page_alone_browser import alone, browser, opens, settle, tap  # noqa: F401
from tests.page_browser import until, wait_for
from tests.page_server import FIRST
from tests.test_page_pictures import WATCH

pytestmark = pytest.mark.browser

AT = BOOK.pictures().by_ear


def moment_of(line):
    return AT[max(at for at in AT if at <= line)]


def read_until(page, line):
    page.wait_for_function(f"Number(document.querySelector('p.now')?.dataset.key) >= {line}", timeout=40000)


@pytest.mark.parametrize("code", ["en", "kn"])
def test_each_of_the_sixteen_comes_at_its_line(code, alone, opens):
    the_book(alone, seconds_a_line=0.42)
    page = opens(locale=f"{code}-IN", script=WATCH)
    settle(page)
    tap(page, "begin", "ear")
    read_until(page, 262)
    tap(page, "pause")
    tap(page, "go_on")
    read_until(page, 286)
    tap(page, "ask")
    until(page, "window.call?.room")
    for message in ({"t": "thinking", "q": 7, "text": "?"}, {"t": "answer", "q": 7, "text": "!", "kind": "answer"}):
        page.evaluate("message => call.svaram(message)", {"ask": alone.asks, **message})
    tap(page, "go_on")
    read_until(page, 312)
    tap(page, "ask")
    tap(page, "type")
    page.locator("textarea").fill("?")
    tap(page, "send")
    page.wait_for_selector(".rests")
    tap(page, "go_on")
    page.wait_for_selector(".phone.the-end", timeout=40000)
    wait_for(page, lambda: alone.you["place"] == "ended" and alone.you["furthest"] == LAST)

    seen = [one for one in page.evaluate("seen") if one["comes"]]
    assert [one for one in seen if one["comes"] != moment_of(one["line"])] == [], "a picture of another moment stood under her line"
    first = {}
    for one in seen:
        first.setdefault(one["line"], one["comes"])
    assert {line: first.get(line) for line in AT} == AT and len(AT) == 16, "each stood there while its own line was read"
    assert first[FIRST] == "01" and len(alone.said("hello")) == 1, "one visit, without a reload"
