"""The four places at the foot of "/", Book, Shelf, Cards and Club: on which screens they stand, on which not, and where the last leads."""

import pytest

from tests import page_alone_screens, page_cards_screens
from tests.page_alone_browser import alone, browser, has, opens, tap  # noqa: F401
from tests.page_alone_screens import bring
from tests.page_browser import LOW

pytestmark = pytest.mark.browser

WITH_IT = {
    "first_screen": "book", "finished": "book",
    "next_day": "book", "next_day_by_eye": "book", "the_book_again": "book", "two_came_back": "cards", "what_she_asked_is_the_last": "cards",
    "all_done": "cards", "not_today": "cards", "none_yet": "cards", "no_connection": "cards", "the_quiet_seconds": "cards",
}  # fmt: skip
WITHOUT = [
    "listening", "stopped", "reading_myself", "typing", "asked_on_the_page", "asking_aloud", "answered_aloud",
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
    assert places.locator(".word-on").all_inner_texts() == ["Book", "Shelf", "Cards", "Club"] and page.locator(".tabs").get_attribute("aria-label") == "The places of the app"
    assert page.locator(".tabs [aria-current=page]").get_attribute("data-press") == WITH_IT[name]
    assert page.locator(".tabs").evaluate("one => one.getBoundingClientRect().bottom") == page.viewport_size["height"]


@pytest.mark.parametrize("code", ["en", "kn"])
def test_on_a_low_phone_the_newcomers_screen_keeps_its_reader_and_its_book_above_the_foot(code, alone, opens):
    page = bring("first_screen", alone, code, opens, size=LOW)
    assert page.locator(".wall .lean").is_visible() and page.locator(".wall .stands").is_visible(), "the foot has taken their room"


@pytest.mark.parametrize("name", WITHOUT)
def test_there_it_does_not(name, alone, opens):
    assert shown(name, alone, opens).locator(".tabs").count() == 0


def leads_to(page, press):
    """Which page this press opens. The stand-in server has no such page, and that is no matter here."""
    with page.expect_navigation():
        tap(page, press)
    return page.evaluate("location.pathname")


def test_for_whoever_has_no_club_the_third_leads_to_the_open_evening(alone, opens):
    assert leads_to(shown("first_screen", alone, opens), "club") == "/club"


def hold(page, **clubs):
    """This phone is somebody in these clubs, as `keep.js` writes it: link, and the secret."""
    for link, secret in clubs.items():
        page.evaluate("([link, secret]) => localStorage.setItem(`club:${link}`, JSON.stringify({secret, been: true}))", [link, secret])


def test_it_leads_to_this_phones_club_also_to_one_from_before(alone, opens):
    page = shown("next_day", alone, opens)
    hold(page, abc="a-secret")
    assert leads_to(page, "club") == "/c/abc"


def test_of_several_it_leads_to_the_one_used_last(alone, opens):
    page = shown("next_day", alone, opens)
    hold(page, abc="a-secret", xyz="another", nobody_there=None)
    page.evaluate("localStorage.setItem('last-club', 'xyz')")
    assert leads_to(page, "club") == "/c/xyz"


def test_a_club_of_which_only_the_door_was_seen_is_not_hers(alone, opens):
    page = shown("next_day", alone, opens)
    hold(page, nobody_there=None)
    page.evaluate("localStorage.setItem('last-club', 'nobody_there')")
    assert leads_to(page, "club") == "/club"


def test_a_newcomer_finds_under_cards_that_there_are_none_yet_and_not_a_line_that_is_dead(alone, opens):
    page = shown("first_screen", alone, opens)
    tap(page, "cards")
    page.wait_for_selector(".tabs [data-press=cards][aria-current]")
    page.wait_for_timeout(1300)  # by then a page that had asked in vain would say that there is no connection
    assert "three small cards will hang here" in page.locator(".crown").inner_text() and not alone.said("cards")
    tap(page, "back_to_it")
    assert has(page, "begin")
