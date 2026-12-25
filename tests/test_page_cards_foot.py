"""The two places at the foot, Book and Cards: on which screens they stand, and on which not."""

import pytest

from tests import page_alone_screens, page_cards_screens
from tests.page_alone_browser import alone, browser, opens  # noqa: F401
from tests.page_alone_screens import bring

pytestmark = pytest.mark.browser

WITH_IT = {
    "next_day": "book", "next_day_by_eye": "book", "the_book_again": "book", "two_came_back": "cards", "what_she_asked_is_the_last": "cards",
    "all_done": "cards", "not_today": "cards", "none_yet": "cards", "no_connection": "cards", "the_quiet_seconds": "cards",
}  # fmt: skip
WITHOUT = [
    "first_screen", "listening", "stopped", "reading_myself", "typing", "asked_on_the_page", "asking_aloud", "answered_aloud",
    "the_end", "tonight", "tonight_the_other_side", "what_she_asked_turned", "the_end_by_eye",
]  # fmt: skip


def shown(name, alone, opens):
    """The page with this screen. A name may stand in both modules: "no_connection" is that of the cards."""
    screens = page_cards_screens.SCREENS if name in page_cards_screens.SCREENS else page_alone_screens.SCREENS
    return bring(name, alone, "en", opens, screens)


@pytest.mark.parametrize("name", WITH_IT)
def test_there_it_stands_and_shows_where_she_is(name, alone, opens):
    page = shown(name, alone, opens)
    places = page.locator(".tabs button")
    assert [one.inner_text() for one in places.all()] == ["Book", "Cards"] and page.locator(".tabs").get_attribute("aria-label") == "Book and cards"
    assert page.locator(".tabs [aria-current=page]").get_attribute("data-press") == WITH_IT[name]
    assert page.locator(".tabs").evaluate("one => one.getBoundingClientRect().bottom") == page.viewport_size["height"]


@pytest.mark.parametrize("name", WITHOUT)
def test_there_it_does_not(name, alone, opens):
    assert shown(name, alone, opens).locator(".tabs").count() == 0
