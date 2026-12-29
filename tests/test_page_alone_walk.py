"""One evening from the bare address, every press by hand and no reload in between: listening, a question aloud, one in writing,
reading, a question from the text, listening again to the end, and once more from the beginning."""

import pytest

from tests.page_alone_browser import asks_aloud, STILL, alone, browser, everything, opens, seen, settle, tap  # noqa: F401
from tests.page_browser import until, wait_for
from tests.page_server import FIRST, a_night

pytestmark = pytest.mark.browser


@pytest.mark.parametrize("code", ["en", "kn"])
def test_an_evening_alone(code, alone, opens):
    alone.read(a_night(lines=16), None)
    page = opens(locale=f"{code}-IN")
    settle(page)
    tap(page, "begin", "ear")
    wait_for(page, lambda: alone.you and alone.you["line"] >= FIRST + 1)

    asks_aloud(page)
    until(page, "window.call?.room")
    page.evaluate("call.join('svaram')")
    until(page, "call.published.length === 1")
    for message in ({"t": "thinking", "q": 7, "text": "?"}, {"t": "answer", "q": 7, "text": "!", "kind": "answer"}):
        page.evaluate("message => call.svaram(message)", {"ask": alone.asks, **message})
    line = alone.you["line"]
    page.mouse.up()

    tap(page, "go_on")
    wait_for(page, lambda: alone.you["place"] == "reading")
    assert alone.you["line"] in (line, line + 1)
    tap(page, "pause")
    tap(page, "ask")
    tap(page, "type")
    page.locator("textarea").fill("?")
    tap(page, "send")
    tap(page, "hear_it")
    tap(page, "go_on")
    until(page, "!book().paused")
    assert page.evaluate("sounds.filter((sound) => !sound.paused).length") == 1  # the answer is silent when the book goes on

    tap(page, "read")
    page.wait_for_timeout(STILL)
    assert alone.you["place"] == "text" and seen(page)[0] == alone.you["line"]
    furthest = alone.you["furthest"]
    tap(page, "ask")
    tap(page, "type")
    page.locator("textarea").fill("?")
    tap(page, "send")
    tap(page, "go_on")
    page.wait_for_selector('button[data-press="listen_on"]')
    here = alone.you["line"]
    tap(page, "listen_on")
    until(page, "!book().paused")
    wait_for(page, lambda: alone.you["place"] == "reading")
    assert here <= alone.you["line"] <= here + 1 and alone.you["furthest"] >= furthest

    page.wait_for_selector(".phone.the-end", timeout=20000)
    wait_for(page, lambda: alone.you["place"] == "ended" and alone.you["furthest"] == FIRST + 15)
    tap(page, "restart")
    wait_for(page, lambda: alone.you["place"] == "reading" and alone.you["line"] == FIRST)
    tap(page, "pause")
    tap(page, "enough")
    page.wait_for_selector(".phone.home button[data-press=go_on]")  # she has finished the night once: how far she has come, and on from where she is
    assert alone.made == 1 and alone.paid == 2 and len(alone.said("ask")) == 1 and len(alone.said("hello")) == 1
    assert "undefined" not in everything(page) and "null" not in everything(page)
