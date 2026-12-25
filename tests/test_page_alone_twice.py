"""A finger that lands twice. On paper the presses stand in one row, so the next screen's may stand under that very finger: it does nothing more than was meant."""

import pytest

from tests.page_alone_browser import alone, browser, has, opens, tap  # noqa: F401
from tests.page_alone_paper import signs
from tests.page_alone_screens import bring
from tests.page_browser import until

pytestmark = pytest.mark.browser


def twice(page, name):
    button = page.locator(f'button[data-press="{name}"]').first
    button.wait_for()
    page.wait_for_timeout(850)
    box = button.bounding_box()
    for _ in range(2):
        page.mouse.click(box["x"] + box["width"] / 2, box["y"] + box["height"] / 2)
        page.wait_for_timeout(120)
    page.wait_for_timeout(400)


@pytest.mark.parametrize("code", ["en", "kn"])
@pytest.mark.parametrize(("screen", "name", "says"), [("stopped", "go_on", "heard"), ("listening", "pause", "stands"), ("typed_while_listening", "go_on", "heard")])
def test_going_on_and_stopping_open_no_microphone(alone, opens, code, screen, name, says):
    page = bring(screen, alone, code, opens)
    asked = page.evaluate("phone.asked.length"), len(alone.said("ask"))
    twice(page, name)
    assert (page.evaluate("phone.asked.length"), len(alone.said("ask"))) == asked
    assert signs(page) == [says], "and the first press has done what it says"


@pytest.mark.parametrize("code", ["en", "kn"])
@pytest.mark.parametrize("screen", ["reading_ahead", "typing_ahead"])
def test_i_have_read_this_far_neither_asks_nor_sends(alone, opens, code, screen):
    page = bring(screen, alone, code, opens)
    twice(page, "read_far")
    assert len(alone.said("read_far")) == 1 and not has(page, "read_far")
    assert page.locator("textarea").count() == (screen == "typing_ahead") and alone.said("typed") == []
    tap(page, "ask" if screen == "reading_ahead" else "send")  # a moment later it is a press like any other
    until(page, "document.querySelector('textarea')" if screen == "reading_ahead" else "document.querySelector('.quoted')")
