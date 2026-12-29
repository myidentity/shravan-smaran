"""A finger that lands twice. On paper the presses stand in one row, so the next screen's may stand under that very finger: it does nothing more than was meant."""

import pytest

from tests.page_alone_browser import alone, browser, has, opens, tap  # noqa: F401
from tests.page_alone_paper import signs
from tests.page_alone_screens import bring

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
@pytest.mark.parametrize(("screen", "name", "says"), [("stopped", "go_on", "heard"), ("listening", "pause", None), ("typed_while_listening", "go_on", "heard")])
def test_going_on_and_stopping_open_no_microphone(alone, opens, code, screen, name, says):
    page = bring(screen, alone, code, opens)
    asked = page.evaluate("phone.asked.length"), len(alone.said("ask"))
    twice(page, name)
    assert (page.evaluate("phone.asked.length"), len(alone.said("ask"))) == asked
    assert signs(page) == ([says] if says else []), "and the first press has done what it says"


@pytest.mark.parametrize("code", ["en", "kn"])
@pytest.mark.parametrize(("screen", "main", "then"), [  # fmt: skip
    ("reading_ahead", "ask", ".speaks"), ("about_to_ask_ahead", "type", "textarea.ask"), ("typing_ahead", "send", ".quoted"), ("asked_ahead", "go_on", ".choice"),
])
def test_i_have_read_this_far_neither_asks_nor_sends_nor_goes_on(alone, opens, code, screen, main, then):
    page = bring(screen, alone, code, opens)
    sent = len(alone.said("typed")), len(alone.said("go_on"))
    twice(page, "read_far")
    assert len(alone.said("read_far")) == 1 and not has(page, "read_far")
    assert (len(alone.said("typed")), len(alone.said("go_on"))) == sent and has(page, main) and page.locator(then).count() == 0
    tap(page, main)  # a moment later it is a press like any other
    page.wait_for_selector(then)
