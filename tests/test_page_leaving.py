"""Leaving a club on its page: one question, and then this phone forgets the club and is at her own book. And the door's later words."""

import json

import pytest

from tests import page_starting_screens
from tests.page_club_screens import stands
from tests.page_leaving_screens import PRESS_LEAVE, SCREENS, LeavingServer, asks
from tests.page_server import LINK, a_night
from tests.page_together_browser import browser, live, phone, press, until, words  # noqa: F401
from tests.phone import words_in
from tests.test_page_starting_walk_through import fits
from tests.test_page_together_walk_through import CODES, look

pytestmark = pytest.mark.browser
HELD = {LINK: {"secret": "hers", "been": True, "name": "Sunday readers"}, "/": {"secret": "hers"}, "other": {"name": "no secret"}}


@pytest.fixture
def club(tmp_path):
    server = LeavingServer(tmp_path)
    yield server
    server.stop()


@pytest.fixture
def on_its_page(club, phone):  # noqa: F811
    """A phone on which she has come into the club, on its page."""

    def opened(kind="apart", code="en", **how):
        club.speaks(code)
        stands(club, code, kind=kind, hour=None)
        page = phone(wait="main.our-club", locale=f"{code}-IN", **how)
        page.evaluate("(kept) => Object.entries(kept).forEach(([place, held]) => localStorage.setItem(`club:${place}`, JSON.stringify(held)))", HELD)
        page.reload()
        page.wait_for_selector("main.our-club")
        live(page)
        return page

    return opened


def held(page, place):
    return json.loads(page.evaluate("(place) => localStorage.getItem(`club:${place}`)", place) or "{}")


@CODES
def test_it_asks_once_and_says_what_stays_with_whom(club, on_its_page, code):
    page, say = on_its_page(code=code), words_in(code)["leaving"]
    asks(page)
    assert page.locator("h1").inner_text() == say["question"] and page.locator(".about").inner_text() == say["what_stays"]
    assert page.locator(".wall button").all_inner_texts() == [say["not_now"], say["leave"]] and page.locator("button.main").inner_text() == say["leave"]
    assert club.said("leave_club") == [], "nothing has happened yet"


@pytest.mark.parametrize("back", ["not_now", "the arrow"])
def test_not_now_leads_back_to_the_clubs_page_and_nothing_has_happened(club, on_its_page, back):
    page = on_its_page()
    asks(page)
    live(page)
    page.locator('button[data-press="our_page"]').nth(0 if back == "the arrow" else 1).click()
    page.wait_for_selector("main.our-club:not(.leaving) .how-far")
    assert club.said("leave_club") == [] and held(page, LINK)["secret"] == "hers"


@pytest.mark.parametrize("kind", ["together", "apart", "letters"])
def test_after_it_this_phone_forgets_the_club_and_is_at_her_own_book_as_who_she_was(club, on_its_page, kind):
    page = on_its_page(kind)
    asks(page)
    live(page)
    press(page, "leave_sure")
    until(page, "location.pathname === '/'")
    assert len(club.said("leave_club")) == 1
    assert held(page, LINK) == {} and held(page, "/") == {"secret": "hers"}
    assert page.evaluate("import('/page/js/keep.js').then((keep) => keep.clubAddress())") == "/club", "Club leads to where one can be started"


def test_where_the_phones_own_book_is_somebody_elses_hers_is_there_after_it_and_the_other_waits_beside_it(club, on_its_page):
    page = on_its_page()
    page.evaluate("""localStorage.setItem("club:/", '{"secret": "his"}')""")
    asks(page)
    live(page)
    press(page, "leave_sure")
    until(page, "location.pathname === '/'")
    assert held(page, LINK) == {} and held(page, "/") == {"secret": "hers"} and page.evaluate("localStorage.getItem('beside')") == '[{"secret":"his"}]'


def test_a_page_that_is_told_so_unasked_forgets_the_club_too_and_keeps_her_own_book(club, on_its_page):
    """The answer was lost, or she has left it on another page of this phone."""
    page = on_its_page()
    club.say({"t": "left"})
    until(page, "location.pathname === '/'")
    assert held(page, LINK) == {} and held(page, "/") == {"secret": "hers"}


def test_what_did_not_work_is_said_and_she_is_in_the_club_still(club, on_its_page):
    page = on_its_page()
    club.refused.add("leave_club")
    asks(page)
    live(page)
    press(page, "leave_sure")
    page.wait_for_selector(f"text={words_in('en')['alone']['did_not_work']}")
    assert page.locator("main.leaving").count() == 1 and held(page, LINK)["secret"] == "hers"
    club.refused.clear()
    press(page, "leave_sure")
    until(page, "location.pathname === '/'")


def test_a_page_that_a_newer_one_has_replaced_is_hers_again_first(club, on_its_page):
    page = on_its_page()
    asks(page)
    club.say({"t": "replaced"})
    live(page)
    press(page, "leave_sure")  # the question still stands there; on the club's page itself a replaced page has no way to it
    until(page, "location.pathname === '/'")
    assert [message["t"] for message in club.heard[-2:]] == ["hello", "leave_club"]


# The door


def test_the_door_says_this_is_me_and_the_nights_name_and_how_long_it_is(club, phone):
    club.read(a_night(seconds=350))
    SCREENS["door_of_a_club_that_writes"](club, "en")
    page = phone()
    page.wait_for_selector(".meta >> text=minutes")  # the night has come
    assert page.locator(".meta").inner_text() == "Milestone One, read to you in 6 minutes."
    assert page.locator('button[data-press="be"]').inner_text() == "This is me" and "Come in" not in words(page)
    live(page)
    page.locator('button[data-press="somebody_else"]').click()
    page.wait_for_selector("#name")
    assert page.locator('button[data-press="be"]').inner_text() == "This is me" and "Come in" not in words(page)


def test_a_club_that_meets_says_its_day_beside_it(club, phone):
    club.read(a_night(seconds=350))
    SCREENS["door_with_an_hour"](club, "en")
    page = phone()
    page.wait_for_selector(".meta >> text=minutes")
    assert page.locator(".meta").inner_text().split("\n") == ["Milestone One, read to you in 6 minutes.", "Sunday at 8 pm"]


@CODES
@pytest.mark.parametrize("name", [name for name in SCREENS if name.startswith("leave")])
def test_the_question_fits_every_phone_and_speaks_one_language(name, code, club, phone):  # noqa: F811
    look(name, code, club, phone, SCREENS)


@CODES
@pytest.mark.parametrize("name", [name for name in SCREENS if name.startswith("door")])
def test_and_so_does_the_door(name, code, club, phone, monkeypatch):  # noqa: F811
    monkeypatch.setitem(page_starting_screens.SCREENS, name, SCREENS[name])
    fits(name, club, code, phone)
