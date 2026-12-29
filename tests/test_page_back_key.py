"""The phone's own back key, for whoever reads alone: it does what the arrow on the screen does, and leaves the app only from a first screen, the book's or that of the cards."""

import pytest

from tests import page_alone_screens
from tests.back_key import COUNTS, back_key, entries, goes_forward, is_left_by_the_next
from tests.page_alone_browser import alone, browser, has, heard_of, opens, tap  # noqa: F401
from tests.page_browser import until, wait_for
from tests.page_cards_server import NIGHT
from tests.page_kept_browser import finished, to_the_picture

pytestmark = pytest.mark.browser


def is_read_to_her(alone, page):  # noqa: F811
    """The book has begun, and its first line has counted."""
    wait_for(page, lambda: alone.you and alone.you["place"] == "reading" and heard_of(alone, "at"))


def test_out_of_the_book_and_then_out_of_the_app(alone, opens):  # noqa: F811
    page = opens(script=COUNTS)
    address = page.url
    tap(page, "begin", "ear")
    is_read_to_her(alone, page)
    back_key(page)
    page.wait_for_selector("text=Where were we?")
    wait_for(page, lambda: alone.you["place"] == "door")
    assert page.url == address and page.evaluate("sounds.every((sound) => sound.paused)")
    assert is_left_by_the_next(page)


def test_it_leaves_at_once_from_a_first_screen(alone, opens):  # noqa: F811
    page = opens(script=COUNTS)
    assert entries(page).count(page.url) == 1, "nothing is laid down where there is no arrow"
    assert is_left_by_the_next(page)


def test_out_of_a_question_it_comes_to_the_book_first(alone, opens):  # noqa: F811
    page = opens(script=COUNTS)
    tap(page, "begin", "ear")
    is_read_to_her(alone, page)
    tap(page, "ask")
    page.wait_for_selector("[data-press=done]")
    back_key(page)
    page.wait_for_selector("[data-press=enough]")
    wait_for(page, lambda: alone.you["place"] == "paused")
    until(page, "phone.tracks.every((track) => track.readyState === 'ended')")
    back_key(page)
    page.wait_for_selector("text=Where were we?")
    assert page.evaluate("untouched") == [] and is_left_by_the_next(page)


def test_from_the_other_side_of_a_card_at_the_nights_end_step_by_step_with_no_touch_between(alone, opens):  # noqa: F811
    """The longest way out for whoever reads alone. A phone skips what was laid down after the last touch, so all of it has to lie there before the first press of the key."""
    from tests import page_cards_screens

    then = page_cards_screens.tonight(alone, "en")
    page = opens(script=COUNTS)
    then(page)
    tap(page, "show")
    page.wait_for_selector(".keep.turned")
    for there in (".keep:not(.turned)", ".the-end [data-press=restart]", ".phone.home"):
        back_key(page)
        page.wait_for_selector(there)
    assert page.evaluate("untouched") == [] and is_left_by_the_next(page)


def test_from_what_she_can_change_on_the_picture_by_way_of_the_picture(alone, opens):  # noqa: F811
    finished(alone)
    page = to_the_picture(opens(script=COUNTS, wait="[data-press=share_kept]"))
    tap(page, "change_kept")
    page.wait_for_selector(".to-choose")
    back_key(page)
    page.wait_for_selector(".picture")
    assert has(page, "change_kept")
    back_key(page)
    page.wait_for_selector("[data-press=suits]")
    assert page.evaluate("untouched") == [] and is_left_by_the_next(page)


def test_the_cards_are_a_first_screen_and_the_other_side_of_one_is_not(alone, opens):  # noqa: F811
    alone.read(page_alone_screens.a_book())
    alone.be(line=alone.last).hold(NIGHT[0])
    page = opens(script=COUNTS, wait="[data-press=cards]")
    tap(page, "cards")
    page.wait_for_selector(".keep")
    tap(page, "show")
    page.wait_for_selector(".keep.turned")
    back_key(page)
    page.wait_for_selector(".keep:not(.turned)")
    assert is_left_by_the_next(page)


@pytest.mark.parametrize("way", ["ear", "eye"])
def test_after_the_arrow_itself_one_press_of_the_key_leaves(alone, opens, way):  # noqa: F811
    page = opens(script=COUNTS)
    tap(page, "begin", way)
    wait_for(page, lambda: alone.you and alone.you["place"] != "door")
    tap(page, "leave")
    page.wait_for_selector("[data-press=begin], [data-press=go_on]")
    assert is_left_by_the_next(page)


def test_going_forward_again_does_nothing(alone, opens):  # noqa: F811
    page = opens(script=COUNTS)
    tap(page, "begin", "ear")
    is_read_to_her(alone, page)
    back_key(page)
    wait_for(page, lambda: alone.you["place"] == "door")
    said = heard_of(alone, "leave", "go_on", "begin", "pause")
    for _ in range(3):
        goes_forward(page)
    page.wait_for_selector("text=Where were we?")
    assert heard_of(alone, "leave", "go_on", "begin", "pause") == said and page.evaluate("sounds.every((sound) => sound.paused)")
    assert is_left_by_the_next(page)


def test_going_forward_inside_the_book_presses_nothing(alone, opens):  # noqa: F811
    page = opens(script=COUNTS)
    tap(page, "begin", "ear")
    is_read_to_her(alone, page)
    tap(page, "ask")
    page.wait_for_selector("[data-press=done]")
    back_key(page)
    page.wait_for_selector("[data-press=enough]")
    goes_forward(page)
    assert has(page, "enough") and heard_of(alone, "leave") == []


def test_a_page_that_was_opened_again_inside_the_book_is_left_by_one_press(alone, opens):  # noqa: F811
    page = opens(script=COUNTS)
    tap(page, "begin", "ear")
    is_read_to_her(alone, page)
    page.reload()
    page.wait_for_selector("text=Where were we?")
    assert is_left_by_the_next(page)


def test_after_the_key_she_goes_on_and_the_key_is_there_again(alone, opens):  # noqa: F811
    page = opens(script=COUNTS)
    tap(page, "begin", "ear")
    for _ in range(2):
        is_read_to_her(alone, page)
        back_key(page)
        page.wait_for_selector("text=Where were we?")
        wait_for(page, lambda: alone.you["place"] == "door")
        tap(page, "go_on")
    is_read_to_her(alone, page)
    back_key(page)
    page.wait_for_selector("text=Where were we?")
    assert page.evaluate("untouched") == [] and is_left_by_the_next(page)


def test_whoever_goes_on_at_once_after_the_arrow_stays_in_the_book(alone, opens):  # noqa: F811
    """The page is still on its way back to its first entry when the book begins again: that is no press of the key."""
    page = opens(script=COUNTS)
    tap(page, "begin", "ear")
    is_read_to_her(alone, page)
    page.wait_for_timeout(850)
    page.evaluate("for (const name of ['leave', 'go_on']) document.querySelector(`[data-press=${name}]`).click()")
    page.wait_for_timeout(400)
    assert has(page, "pause") and len(alone.said("leave")) == 1
    back_key(page)
    page.wait_for_selector("text=Where were we?")
    assert is_left_by_the_next(page)
