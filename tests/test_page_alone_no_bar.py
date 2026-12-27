"""The panel under the text that she reads herself has no bar and no minutes: both are the sound's, and told whoever scrolls nothing that was so. Where the book is read to her they stay."""

import pytest

from tests.page_alone_browser import alone, browser, has, opens, tap  # noqa: F401
from tests.page_alone_screens import bring

pytestmark = pytest.mark.browser


@pytest.mark.parametrize("look", ["light", "dark"])
@pytest.mark.parametrize("code", ["en", "kn"])
@pytest.mark.parametrize("screen", ["reading_myself", "reading_ahead", "the_end_of_the_text"])
def test_the_panel_under_the_text_has_no_bar_and_no_minutes(alone, opens, screen, code, look):  # noqa: F811
    page = bring(screen, alone, code, opens, look=look)
    assert page.locator(".progress, .along, [data-key=left]").count() == 0
    assert {"en": "left", "kn": "ನಿಮಿಷ"}[code] not in page.locator(".wall").inner_text() and has(page, "ask")


@pytest.mark.parametrize("look", ["light", "dark"])
@pytest.mark.parametrize(("code", "says"), [("en", "Looking for the connection"), ("kn", "ಸಂಪರ್ಕ")])
def test_there_it_says_that_the_connection_is_looked_for_also_beside_what_else_is_wrong(alone, opens, code, says, look):  # noqa: F811
    page = bring("reading_without_a_connection", alone, code, opens, look=look)
    looks = page.locator(".wall > .seeking")
    assert looks.count() == 1 and says in looks.inner_text() and looks.locator("svg").is_visible() and page.locator(".progress").count() == 0
    alone_there = looks.bounding_box()
    assert alone_there["y"] + alone_there["height"] <= page.locator(".wall .foot").bounding_box()["y"]
    alone.over = "all"
    alone.open = True
    page.wait_for_selector(".seeking", state="detached")
    alone.drop(stay_away=True)
    page.wait_for_timeout(300)
    page.evaluate("() => { const now = Date.now; Date.now = () => now() + 26000; }")
    looks.wait_for()
    tap(page, "ask")
    page.wait_for_selector(".wall .notice:not(:empty)")
    assert looks.is_visible() and says in looks.inner_text(), "one does not hide the other"


@pytest.mark.parametrize("code", ["en", "kn"])
def test_where_it_is_read_to_her_the_bar_and_the_minutes_stay(alone, opens, code):  # noqa: F811
    page = bring("listening", alone, code, opens)
    assert page.locator(".wall .progress .along").count() == 1 and page.locator("[data-key=left]").inner_text() != ""
