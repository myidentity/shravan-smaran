"""Wherever "See the cards" stands it leads to her cards, and to a card where one waits: at the end of an open evening, at both ends of her own book, on her first screen, and at the end in a club's room."""

import pytest

from tests.page_alone_browser import alone, browser, has, opens, tap  # noqa: F401
from tests.page_browser import opener, wait_for
from tests.page_cards_server import NIGHT
from tests.page_evening_browser import Phones as EveningPhones
from tests.page_evening_browser import into_the_talk
from tests.page_evening_browser import tap as tap_there
from tests.page_evening_server import EveningServer
from tests.page_goes_on_screens import stands, the_end
from tests.page_second_book import FIRST_BOOK
from tests.page_server import FIRST, a_night
from tests.page_together_browser import TogetherServer, friend
from tests.test_page_alone_go_on import comes  # noqa: F401

pytestmark = pytest.mark.browser
WORD = {"en": "See the cards", "kn": "ಕಾರ್ಡ್‌ಗಳನ್ನು ನೋಡಿ"}


def sees_a_card(page):
    page.wait_for_selector(".keep h1")
    assert page.locator(".keep h1").inner_text().strip() and has(page, "show")


# From the evening, which is on another page


@pytest.mark.parametrize("code", ["en", "kn"])
def test_after_the_evening_a_card_stands_there_and_the_way_from_it_is_the_first_screen(alone, comes, code):  # noqa: F811
    """She has only just become somebody, and has never opened this page."""
    alone.be(code, line=FIRST, furthest=FIRST - 1, way=None).hold(*NIGHT, new=True)
    page = comes("#cards")
    sees_a_card(page)
    assert page.evaluate("location.href").endswith("/"), "the sign is gone"
    tap(page, "back_to_it")
    page.wait_for_selector("[data-press=begin]")
    assert alone.said("go_on") == [] == alone.said("begin")
    page.reload()
    page.wait_for_selector("[data-press=begin]")


def test_where_no_card_waits_it_is_the_place_of_the_cards_all_the_same(alone, comes):  # noqa: F811
    alone.be(line=FIRST, furthest=FIRST - 1, way=None)
    page = comes("#cards")
    page.wait_for_selector(".resting")
    assert page.locator(".tabs [aria-current=page]").get_attribute("data-press") == "cards"


@pytest.mark.parametrize("why", [None, "top"])
def test_the_evening_leads_there(browser, tmp_path, why):  # noqa: F811
    server = EveningServer(tmp_path)
    phones = EveningPhones(browser, server)
    page = into_the_talk(server, phones.open, turn=4)
    server.is_over(why)
    page.wait_for_selector("[data-press=cards]")
    assert page.locator("button.main").inner_text() == WORD["en"]
    tap_there(page, "cards")
    page.wait_for_url(f"{server.address}/#cards")
    phones.close()
    server.stop()


# On her own page


@pytest.mark.parametrize("way", ["ear", "eye"])
@pytest.mark.parametrize("two", [False, True])
def test_at_both_ends_of_her_own_book(alone, opens, way, two):  # noqa: F811
    stands(alone, FIRST_BOOK, way=way, two=two, finished=False, cards={})
    page = opens()
    the_end(page, way)
    page.wait_for_timeout(300)
    tap(page, "cards")
    sees_a_card(page)


def test_on_the_first_screen_after_everything_is_read(alone, opens):  # noqa: F811
    stands(alone, FIRST_BOOK, two=True, cards={})
    page = opens()
    tap(page, "cards")
    sees_a_card(page)


def test_at_the_end_in_a_clubs_room(browser, tmp_path):  # noqa: F811
    club, opened = TogetherServer(tmp_path), []
    club.read(a_night(lines=8))
    club.be("en", "ended", "Amma", line=FIRST + 7).people = [friend(0, "ended", FIRST + 7)]
    club.hold(*NIGHT, new=True)
    page = opener(browser, club, opened)()
    page.wait_for_selector(".sheet .headline")
    tap(page, "cards")
    sees_a_card(page)
    wait_for(page, lambda: club.said("cards"))
    for context in opened:
        context.close()
    club.stop()
