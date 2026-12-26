"""The phone's own back key at `/club`: through the steps of starting a club and out of the open evening it does what the arrow does. The first screen's own arrow leads to her book, which is another
page, and there the key goes where this page was opened from."""

import pytest

from tests.back_key import COUNTS, back_key, is_left_by_the_next
from tests.page_browser import live, press, wait_for
from tests.page_evening_browser import evening, opens, tap  # noqa: F401
from tests.page_starting_browser import browser, club, starts  # noqa: F401

pytestmark = pytest.mark.browser


def test_step_by_step_out_of_starting_a_club_and_what_was_typed_stays(club, starts):  # noqa: F811
    page = starts()
    page.evaluate(COUNTS)
    press(page, "next")
    page.locator("#her-name").wait_for()
    page.fill("#her-name", "Asha")
    press(page, "when")
    page.wait_for_selector(".the-hour")
    back_key(page)
    page.wait_for_selector("#her-name")
    assert page.input_value("#her-name") == "Asha"
    back_key(page)
    page.wait_for_selector(".ways")
    back_key(page)
    page.wait_for_selector("[data-press=start_a_club]")
    assert page.evaluate("untouched") == [] and club.said("start_club") == [] and is_left_by_the_next(page)


def test_out_of_the_count_and_out_of_the_book(evening, opens):  # noqa: F811
    page = opens(script=COUNTS)
    tap(page, "join_now")
    page.wait_for_selector(".counted")
    back_key(page)
    page.wait_for_selector("[data-press=join_now]")
    evening.count_ms = 100
    tap(page, "join_now")
    page.wait_for_selector("[data-press=pause]")
    back_key(page)
    page.wait_for_selector("[data-press=join_now]")
    wait_for(page, lambda: len(evening.said("leave")) == 2)
    assert page.evaluate("untouched") == [] and is_left_by_the_next(page)


def test_from_her_own_book_and_back_to_it_and_nobody_is_kept_between_the_two(evening, opens):  # noqa: F811
    """The key leads to her book as the arrow does, and there one press more leaves: she is not led round and round."""
    page = opens(script=COUNTS)
    here = page.url
    page.goto(evening.address + "/")
    page.goto(here)
    page.wait_for_selector("[data-press=join_now]")
    live(page)
    back_key(page)
    assert page.url == evening.address + "/"
    back_key(page)
    assert page.url == here
    page.wait_for_selector("[data-press=join_now]")
    assert is_left_by_the_next(page)
