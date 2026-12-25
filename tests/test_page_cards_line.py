"""A press on a card and the line to the server: it is not lost, it counts once, and nothing stands on the screen that the server does not have."""

import pytest

from tests.page_alone_browser import alone, browser, heard_of, opens, tap  # noqa: F401
from tests.page_browser import wait_for
from tests.page_cards_browser import counts, head, question, wall
from tests.page_cards_server import NIGHT, OWN
from tests.page_server import FIRST

pytestmark = pytest.mark.browser
SEARCHING = "Looking for the connection"
ONE, TWO = NIGHT[0]["number"], NIGHT[1]["number"]


@pytest.fixture
def turned(alone, opens):
    """The other side of the first of these cards."""

    def come(*held, **more):
        alone.be("en", line=FIRST + 3).hold(*held, **more)
        page = opens()
        tap(page, "cards")
        tap(page, "show")
        return page

    return come


def lose(page, server):
    server.drop(stay_away=True)
    page.wait_for_timeout(200)


@pytest.mark.parametrize(("new", "half"), [(True, "remembered"), (False, "forgot")])
def test_a_finger_that_lands_twice_counts_once(alone, turned, new, half):
    """By the end of the night "Show it" of the next card comes under it, on a later day "Book" at the foot."""
    page = turned(*NIGHT, new=new)
    page.wait_for_timeout(850)
    page.locator(f'button[data-press="{half}"]').dblclick()
    page.wait_for_timeout(200)
    assert question(page) == NIGHT[1]["question"]["en"], "it neither turns the next one nor leads away from it"
    counts(page, alone, (half, ONE))


def test_a_press_without_a_line_leaves_the_card_until_the_server_has_it(alone, turned):
    page = turned(*NIGHT)
    lose(page, alone)
    tap(page, "remembered")
    page.wait_for_selector(".wall .seeking")
    assert SEARCHING in wall(page) and NIGHT[0]["title"]["en"] in page.locator(".keep.turned").inner_text()
    page.wait_for_timeout(1500)
    assert page.locator(".keep.turned").count() == 1
    alone.open = True
    page.wait_for_selector(".keep:not(.turned)", timeout=9000)
    assert question(page) == NIGHT[1]["question"]["en"] and SEARCHING not in wall(page)
    counts(page, alone, ("remembered", ONE))


def test_who_thinks_better_of_it_meanwhile_is_counted_once_and_by_the_last_press(alone, turned):
    page = turned(*NIGHT)
    lose(page, alone)
    tap(page, "remembered")
    tap(page, "forgot")
    tap(page, "forgot")
    alone.open = True
    page.wait_for_selector(".keep:not(.turned)", timeout=9000)
    page.wait_for_timeout(500)
    counts(page, alone, ("forgot", ONE))


def test_a_line_that_dies_between_the_press_and_its_answer_does_not_make_it_count_twice(alone, turned):
    """The server has it and could not say so."""
    page = turned(*NIGHT)
    alone.silent.add("remembered")
    tap(page, "remembered")
    wait_for(page, lambda: alone.said("remembered"))
    alone._on_remembered(alone.said("remembered")[0])
    alone.silent.clear()
    alone.drop()
    page.wait_for_timeout(4500)
    assert len(alone.said("remembered")) >= 2, "the page cannot know, and says it again"
    assert question(page) == NIGHT[1]["question"]["en"] and head(page) == "And the next one."
    counts(page, alone, ("remembered", ONE))


def test_a_line_that_dies_before_the_press_arrives_does_not_lose_it(alone, turned):
    page = turned(*NIGHT)
    alone.silent.add("forgot")
    tap(page, "forgot")
    wait_for(page, lambda: alone.said("forgot"))
    alone.silent.clear()
    alone.drop()
    page.wait_for_timeout(300)
    assert question(page) == NIGHT[1]["question"]["en"], "it does not come back under her eyes"
    wait_for(page, lambda: alone.counted, seconds=9)
    counts(page, alone, ("forgot", ONE))


def test_two_presses_in_a_row_arrive_in_their_order(alone, turned):
    page = turned(*NIGHT)
    alone.silent |= {"forgot", "remembered"}
    tap(page, "forgot")
    lose(page, alone)
    tap(page, "show")
    tap(page, "remembered")
    page.wait_for_selector(".wall .seeking")
    alone.silent.clear()
    alone.open = True
    wait_for(page, lambda: len(alone.counted) == 2, seconds=12)
    counts(page, alone, ("forgot", ONE), ("remembered", TWO))
    page.wait_for_selector(".keep:not(.turned)")
    assert question(page) == NIGHT[2]["question"]["en"]


def test_the_last_card_without_a_line_stands_until_it_is_told(alone, turned):
    page = turned(OWN)
    lose(page, alone)
    tap(page, "remembered")
    page.wait_for_timeout(300)
    assert page.locator(".keep.turned").count() == 1
    alone.open = True
    page.wait_for_selector(".resting", timeout=9000)
    page.wait_for_selector("text=The next one comes in 3 days.")
    counts(page, alone, ("remembered", OWN["number"]))


def test_not_today_without_a_line_waits_too(alone, opens):
    alone.be("en", line=FIRST + 3).hold(OWN, NIGHT[0])
    page = opens()
    tap(page, "cards")
    page.wait_for_selector(".keep")
    lose(page, alone)
    tap(page, "not_today")
    page.wait_for_selector(".wall .seeking")
    assert question(page) == OWN["question"]["en"]
    alone.open = True
    page.wait_for_selector("text=Tomorrow, then.", timeout=9000)
    page.wait_for_timeout(300)
    assert head(page) == "Tomorrow, then." and alone.counted == [("not_today", None)]


def test_what_was_pressed_is_told_even_when_she_has_gone_back_to_the_book(alone, turned):
    page = turned(*NIGHT)
    lose(page, alone)
    tap(page, "remembered")
    tap(page, "front")
    tap(page, "book")
    tap(page, "go_on")
    alone.open = True
    wait_for(page, lambda: alone.counted, seconds=9)
    counts(page, alone, ("remembered", ONE))
    wait_for(page, lambda: alone.you["place"] == "reading", seconds=9)
    page.wait_for_timeout(300)
    assert page.locator(".now").count() == 1


def test_a_press_that_is_refused_shows_what_the_server_has(alone, turned):
    """Another phone of hers was quicker: this card does not come today any more."""
    page = turned(*NIGHT)
    alone.held[0]["due"] = alone.held[1]["due"] = alone.day + 3
    tap(page, "remembered")
    page.wait_for_timeout(500)
    assert question(page) == NIGHT[2]["question"]["en"] and alone.counted == []


def test_cards_without_a_line_say_so_and_try_again(alone, opens):
    alone.be("en", line=FIRST + 3).hold(OWN)
    page = opens()
    page.wait_for_selector(".tabs")
    lose(page, alone)
    tap(page, "cards")
    page.wait_for_selector('[data-press="try_again"]', timeout=2000)
    assert head(page) == "No connection just now." and "Your cards are safe." in page.locator(".crown p").inner_text()
    tap(page, "try_again")
    page.wait_for_selector(".wall .seeking")
    page.wait_for_selector(".wall .seeking", state="detached")
    alone.open = True
    tap(page, "try_again")
    page.wait_for_selector(".keep")
    assert question(page) == OWN["question"]["en"]


def test_when_the_line_comes_back_by_itself_so_do_the_cards(alone, opens):
    alone.be("en", line=FIRST + 3).hold(OWN)
    page = opens()
    page.wait_for_selector(".tabs")
    lose(page, alone)
    tap(page, "cards")
    page.wait_for_selector('[data-press="try_again"]', timeout=2000)
    alone.open = True
    page.wait_for_selector(".keep", timeout=9000)


def test_a_new_line_asks_for_the_cards_again(alone, opens):
    """The server tells a page nothing of cards that has not asked on this line."""
    alone.be("en", line=FIRST + 3).hold(OWN)
    page = opens()
    tap(page, "cards")
    page.wait_for_selector(".keep")
    alone.drop()
    wait_for(page, lambda: len(alone.said("cards")) == 2)
    alone.hold(NIGHT[0])
    alone.tell_state()
    page.wait_for_selector(".keep.behind-1")
    assert heard_of(alone, "leave", "go_on") == []
