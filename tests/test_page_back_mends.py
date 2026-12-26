"""Small things on the way back. Who started a club by the command and has left it: the key in the address opens nothing any more, and she stands at the door like any guest."""

import json

import pytest

from tests.page_together_browser import browser, club, live, phone, until, wait_for, words  # noqa: F401

pytestmark = pytest.mark.browser


def test_a_key_that_opens_nothing_any_more_makes_nobody_who_started_the_club(club, phone):  # noqa: F811
    page = phone(secret="dead", wait="main .foot button")
    said = words(page).replace("\u00a0", " ")
    assert "Your club" not in said and "Rajesh would like to read a book with you" in said and "Nobody is here yet" not in said
    assert "#" not in page.url and page.locator("button[data-press=come_in]").count() == 0


def test_a_living_key_leads_to_the_clubs_page_and_brings_this_browser_its_own_secret(club, phone):  # noqa: F811
    page = phone(secret="only-his", wait="main.our-club")
    assert club.said("hello")[0]["inviter"] == "only-his" and "#" not in page.url
    until(page, "localStorage.getItem('club:' + location.pathname.split('/')[2])?.includes('s3cret')")
    assert page.locator("button[data-press=invite]").count() == 1
    held = json.loads(page.evaluate("localStorage.getItem('club:' + location.pathname.split('/')[2])"))
    assert held["secret"] == "s3cret"
