"""The cards of somebody in a club: the end stays first, for somebody may wait to talk; the way in has the two places at its foot; and nobody else hears of it."""

import json

import pytest

from tests.page_browser import opener
from tests.page_cards_browser import buttons, head, question, wall
from tests.page_cards_server import NIGHT, OWN
from tests.page_server import FIRST, a_night
from tests.page_together_browser import browser, club, friend, friends, live, phone, press, wait_for, words  # noqa: F401

pytestmark = pytest.mark.browser
LAST = FIRST + 7


@pytest.fixture
def the_end(club, phone):
    def come(*others, **more):
        club.read(a_night(lines=8))
        club.be("en", "ended", "Amma", line=LAST).people = list(others)
        page = phone(**more)
        page.wait_for_selector(".sheet .headline")
        return page

    return come


def tap(page, name):
    page.locator(f'button[data-press="{name}"]').first.wait_for()
    live(page)
    press(page, name)


def test_the_end_stays_and_the_talk_stays_the_main_press(club, the_end):
    club.hold(*NIGHT, new=True)
    page = the_end(friend(0, "ended", LAST))
    page.wait_for_timeout(1300)
    assert page.locator("h1").inner_text() == "Night One is over."
    assert buttons(page) == ["leave", "cards", "enough", "come_in"]
    assert page.locator("button.main").inner_text() == "Talk with the others" and page.locator(".keep").count() == 0
    assert club.said("cards") == [], "nobody is taken to the cards"


def test_with_nobody_there_the_cards_are_the_main_press(club, the_end):
    club.hold(*NIGHT, new=True)
    page = the_end()
    assert page.locator("button.main").inner_text() == "See the cards" and buttons(page) == ["leave", "enough", "cards"]


@pytest.mark.parametrize("others", [0, 1])
def test_without_cards_for_today_the_end_is_as_it_was(club, the_end, others):
    club.hold(*NIGHT, due=3)
    page = the_end(*friends(others, "ended", LAST))
    assert buttons(page) == (["leave", "enough", "come_in"] if others else ["leave", "enough"])
    assert page.locator("button.main").inner_text() == ("Talk with the others" if others else "Enough for today")


def test_the_last_card_leads_back_to_the_end_where_the_talk_still_waits(club, the_end):
    club.hold(*NIGHT[:2], new=True)
    page = the_end(friend(0, "ended", LAST))
    tap(page, "cards")
    page.wait_for_selector(".keep")
    assert "Two small cards" in wall(page) and page.locator(".tabs").count() == 0
    tap(page, "back_to_it")
    page.wait_for_selector(".sheet .headline")
    tap(page, "cards")
    for turn in ("remembered", "forgot"):
        tap(page, "show")
        tap(page, turn)
    page.wait_for_selector(".sheet .headline")
    page.wait_for_timeout(200)
    assert buttons(page) == ["leave", "enough", "come_in"]
    assert club.counted == [("remembered", NIGHT[0]["number"]), ("forgot", NIGHT[1]["number"])]
    assert club.you["place"] == "ended" and page.evaluate("Boolean(window.call?.room)") is False


def test_the_way_in_has_the_places_at_the_foot_for_whoever_has_been_in(club, phone):
    club.be("en", name="Amma").hold(OWN)
    page = phone()
    page.wait_for_selector(".tabs .due")
    assert page.locator("button.main").inner_text() == "Come in"
    tap(page, "cards")
    page.wait_for_selector(".keep")
    assert question(page) == "What does Bayo mean?" and head(page) == "A card came back."
    tap(page, "club")
    page.wait_for_selector("main.door")
    assert "Good to see you again, Amma" in words(page) and club.you["place"] == "door"


def test_a_newcomer_and_whoever_has_only_a_language_see_no_foot(club, phone):
    assert phone().locator(".tabs").count() == 0
    club.be("en")
    assert phone().locator(".tabs").count() == 0


def test_the_figure_beside_the_cards_is_their_own(club, phone):
    """Number 1 has a plait and a yellow shawl; the reader of the page for one person is not here."""
    club.be("en", name="Amma")
    page = phone()
    mine = page.evaluate("import('/page/js/together/figures.js').then(({ figure }) => { const box = document.createElement('i'); box.innerHTML = figure(1, 'up', 'chin').text; return box.innerHTML; })")
    tap(page, "cards")
    page.wait_for_selector(".resting")
    assert page.locator(".wall .lean").inner_html() == mine


def test_another_language_that_was_only_pressed_at_the_door_goes_before_the_cards(club, phone):
    club.be("en", name="Amma").hold(OWN)
    page = phone()
    live(page)
    page.locator('button[data-press="language"][data-value="kn"]').click()
    tap(page, "cards")
    page.wait_for_selector(".keep")
    assert question(page) == OWN["question"]["kn"] and [m["t"] for m in club.heard] == ["hello", "language", "cards"]


def test_a_press_that_finds_no_line_stands_until_it_is_told_here_too(club, the_end):
    club.hold(*NIGHT, new=True)
    page = the_end()
    tap(page, "cards")
    tap(page, "show")
    club.drop(stay_away=True)
    page.wait_for_timeout(200)
    tap(page, "remembered")
    page.wait_for_selector(".wall .seeking")
    club.open = True
    page.wait_for_selector(".keep:not(.turned)", timeout=9000)
    assert question(page) == NIGHT[1]["question"]["en"] and club.counted == [("remembered", NIGHT[0]["number"])]


def test_whoever_is_taken_elsewhere_has_no_card_before_them_and_hears_none(club, the_end):
    club.hold(*NIGHT, new=True)
    page = the_end(friend(0, "ended", LAST))
    tap(page, "cards")
    page.wait_for_selector(".keep")
    club.move("room")
    page.wait_for_selector("main.gather")
    assert page.locator(".keep").count() == 0


def test_no_page_of_somebody_else_shows_that_cards_have_come(browser, club):  # noqa: F811
    """What the server tells of the others holds no word of cards, and a page that finds one there all the same shows nothing of it."""
    club.be("en", name="Amma").people = [{**friend(0), "cards": {"has": True, "today": True}}]
    opened = []
    page = opener(browser, club, opened)()
    page.wait_for_selector(".tabs")
    assert page.locator(".due").count() == 0 and "Cards are here" not in json.dumps(words(page))
    for context in opened:
        context.close()
