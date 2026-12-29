"""Two who read on one phone, and a club that one of them is in: every press of the club's page to "her own book" opens the book of whoever this phone is in that club, and whoever had the book there waits
beside it with all that is theirs, as after "Not you?". On a phone with one reader nothing is changed over."""

import pytest

from tests.page_browser import until
from tests.page_together_browser import browser, live, phone, press  # noqa: F401
from tests.page_leaving_screens import PRESS_LEAVE  # noqa: F401
from tests.page_server import LINK
from tests.test_page_back_mends import KEEP, on_this_phone
from tests.test_page_back_mends import held as holds
from tests.test_page_leaving import HELD, asks, club, on_its_page  # noqa: F401

pytestmark = pytest.mark.browser
OTHER = {"secret": "his", "hour": {"which": "way", "day": 5}, "chosen": {"1": [3]}, "signed": "Ravi", "asked": True}
HERS = {"secret": "hers", "hour": {"which": "sleep", "day": 3}, "chosen": {"1": [8]}, "signed": "Asha"}
THIRD = {"secret": "third"}
OWN, IN_THE_CLUB = "club:/", f"club:{LINK}"


def of_two(page):
    return {name: one for name, one in holds(page).items() if name in (OWN, "beside")}


@pytest.mark.parametrize(("name", "sign"), [("read_on", "#go-on"), ("book", "#from-club")])
def test_a_press_to_her_own_book_opens_the_one_of_the_clubs_member(club, on_its_page, name, sign):  # noqa: F811
    page = on_its_page()
    on_this_phone(page, {OWN: OTHER, IN_THE_CLUB: HELD[LINK]})
    page.route(f"{club.address}/", lambda route: route.fulfill(content_type="text/html", body="<title>her own book</title>"))
    press(page, name)
    page.wait_for_url(f"**/{sign}")
    assert of_two(page) == {OWN: {"secret": "hers"}, "beside": [OTHER]}, "nothing of his is handed to her"


@pytest.mark.parametrize("name", ["read_on", "book"])
def test_on_a_phone_with_one_reader_nobody_is_put_beside_anybody(club, on_its_page, name):  # noqa: F811
    page = on_its_page()
    on_this_phone(page, {OWN: HERS, IN_THE_CLUB: HELD[LINK]})
    page.route(f"{club.address}/", lambda route: route.fulfill(content_type="text/html", body="<title>her own book</title>"))
    press(page, name)
    page.wait_for_url("**/#*")
    assert of_two(page) == {OWN: HERS}


@pytest.mark.parametrize(("before", "after"), [
    ({OWN: OTHER}, {OWN: {"secret": "hers"}, "beside": [OTHER]}),
    ({OWN: OTHER, "beside": [HERS]}, {OWN: HERS, "beside": [OTHER]}),  # she has read here before, and "Not you?" has been pressed since: what she chose is hers again
    ({OWN: OTHER, "beside": [THIRD, HERS]}, {OWN: HERS, "beside": [OTHER, THIRD]}),  # and "Not you?" leads back to whoever had it just now
    ({OWN: OTHER, "beside": [HERS, OTHER]}, {OWN: HERS, "beside": [OTHER]}),  # nobody waits there twice
    ({OWN: HERS, "beside": [OTHER]}, {OWN: HERS, "beside": [OTHER]}),
    ({}, {OWN: {"secret": "hers"}, "beside": []}),
], ids=["the first time", "again", "of three", "nobody twice", "she has it", "nobody has it"])  # fmt: skip
def test_who_has_the_book_after_a_press_in_the_club(club, on_its_page, before, after):  # noqa: F811
    page = on_its_page()
    on_this_phone(page, {**before, IN_THE_CLUB: HELD[LINK]})
    page.evaluate(KEEP, f"keep.openHerBook('{LINK}')")
    assert of_two(page) == after
    page.evaluate(KEEP, f"keep.openHerBook('{LINK}')")
    assert of_two(page) == after, "twice is as once"


def test_a_club_in_which_this_phone_is_nobody_changes_nothing(club, on_its_page):  # noqa: F811
    page = on_its_page()
    on_this_phone(page, {OWN: OTHER, IN_THE_CLUB: {"name": "Sunday readers"}})
    page.evaluate(KEEP, f"keep.openHerBook('{LINK}')")
    assert of_two(page) == {OWN: OTHER}


def test_not_you_leads_back_to_him_with_all_that_is_his(club, on_its_page):  # noqa: F811
    page = on_its_page()
    on_this_phone(page, {OWN: OTHER, IN_THE_CLUB: HELD[LINK]})
    page.evaluate(KEEP, f"keep.openHerBook('{LINK}'); keep.keepFor('/').set('signed', 'Asha'); keep.changeOver()")
    assert of_two(page) == {OWN: OTHER, "beside": [{"secret": "hers", "signed": "Asha"}]}
