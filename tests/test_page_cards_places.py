"""The light at Cards, and where the two places at the foot lead."""

import pytest

from tests.page_alone_browser import alone, browser, has, opens, tap  # noqa: F401
from tests.page_browser import wait_for
from tests.page_cards_browser import question
from tests.page_cards_server import NIGHT, OWN
from tests.page_server import FIRST, a_night

pytestmark = pytest.mark.browser


def test_a_light_says_that_cards_have_come_and_never_how_many(alone, opens):
    alone.be("en", line=FIRST + 3)
    page = opens()
    cards = page.locator('.tabs [data-press="cards"]')
    assert page.locator(".due").count() == 0 and cards.get_attribute("aria-label") is None
    alone.hold(*NIGHT, OWN)
    alone.tell_state()
    page.wait_for_selector(".tabs .due")
    assert cards.get_attribute("aria-label") == "Cards are here" and page.locator(".tabs").inner_text() == "Book\nCards\nClub"
    alone.held = []
    alone.tell_state()
    page.wait_for_selector(".tabs .due", state="detached")


def test_the_light_goes_out_with_the_last_card_of_the_day_and_comes_again(alone, opens):
    alone.be("en", line=FIRST + 3).hold(NIGHT[0])
    page = opens()
    page.wait_for_selector(".tabs .due")
    tap(page, "cards")
    page.wait_for_selector(".keep")
    assert page.locator(".due").count() == 0, "she is there: the light has done its work"
    tap(page, "show")
    tap(page, "forgot")
    page.wait_for_selector(".resting")
    tap(page, "book")
    page.wait_for_selector("text=Where were we?")
    assert page.locator(".due").count() == 0
    alone.turn(1)
    page.wait_for_selector(".tabs .due")


@pytest.mark.parametrize("way", ["ear", "eye"])
def test_whoever_has_finished_is_not_asked_where_they_were(alone, opens, way):
    alone.be("en", line=alone.last - (way == "eye") * 3, furthest=alone.last, way=way).hold(*NIGHT)
    page = opens()
    page.wait_for_selector("text=You finished Night One.")
    words = page.locator(".phone").inner_text()
    assert "Where were we?" not in words and "minute" not in words and not has(page, "go_on")
    assert page.locator(".wall button").all_inner_texts() == ["From the beginning", "See the cards"]
    tap(page, "cards")
    page.wait_for_selector(".keep")
    tap(page, "book")
    tap(page, "restart")
    page.wait_for_selector(".page" if way == "eye" else ".sheet")
    tap(page, "leave")
    page.wait_for_selector("text=Where were we?" if way == "eye" else ".phone:not(.sheet)")
    assert not alone.you["finished"] and has(page, "go_on")


def test_without_a_card_from_the_beginning_is_all_that_is_left(alone, opens):
    alone.be("en", line=alone.last)
    page = opens()
    page.wait_for_selector("text=You finished Night One.")
    assert page.locator(".wall button").all_inner_texts() == ["From the beginning"] and has(page, "restart")


def test_book_leads_back_to_the_first_screen(alone, opens):
    alone.be("en", line=FIRST + 3).hold(OWN)
    page = opens()
    tap(page, "cards")
    page.wait_for_selector(".keep")
    tap(page, "book")
    page.wait_for_selector("text=Where were we?")
    assert has(page, "go_on") and page.locator(".keep").count() == 0
    assert [m["t"] for m in alone.heard] == ["hello", "cards"], "the server is not told of it: the cards are no place"


@pytest.mark.parametrize("press", ["book", "not_today"])
def test_book_leads_back_to_the_text_from_which_she_came(alone, opens, press):
    """The cards that came back stand there with the foot; behind them is the end of the text, not the first screen."""
    alone.read(a_night(lines=60))
    alone.be("en", line=FIRST + 50, way="eye", furthest=FIRST + 59, finished=False).hold(OWN, NIGHT[0])
    page = opens()
    tap(page, "go_on")
    tap(page, "cards")
    page.wait_for_selector(".tabs")
    assert question(page) == OWN["question"]["en"]
    tap(page, press)
    if press == "not_today":
        page.locator('.wall button[data-press="back_to_it"]').wait_for()
        page.wait_for_timeout(850)
        page.locator('.wall button[data-press="back_to_it"]').click()
    page.wait_for_selector(".page")
    assert alone.you["place"] == "text" and page.locator(".tabs").count() == 0


def test_the_place_she_is_in_is_no_press(alone, opens):
    alone.be("en", line=FIRST + 3).hold(OWN)
    page = opens()
    page.wait_for_timeout(850)
    page.locator('.tabs [data-press="book"]').click(force=True)
    tap(page, "cards")
    page.wait_for_selector(".keep")
    page.wait_for_timeout(850)
    page.locator('.tabs [data-press="cards"]').click(force=True)
    page.wait_for_timeout(200)
    wait_for(page, lambda: len(alone.said("cards")) == 1)
    assert question(page) == OWN["question"]["en"]
