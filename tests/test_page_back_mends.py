"""Small things on the way back. Who started a club by the command and has left it: the key in the address opens nothing any more, and she stands at the door like any guest.
And a phone that two read on: who leaves a club there finds her own book again, beside the other's."""

import json

import pytest

from tests import page_alone_screens
from tests.page_alone_browser import alone, opens, tap  # noqa: F401
from tests.page_browser import LOW, PHONE, settle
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


KEEP = """async (what) => { const keep = await import("/page/js/keep.js"); return (new Function("keep", what))(keep); }"""
HERS = {"secret": "hers", "hour": {"which": "sleep", "day": 3}, "chosen": [8], "signed": "Asha"}
HIS = {"secret": "his"}


def held(page):
    """What this phone keeps, by its place."""
    return {name: json.loads(value) for name, value in page.evaluate("() => Object.entries(localStorage)") if value[0] in "[{"}


def on_this_phone(page, places):
    page.evaluate("(places) => { localStorage.clear(); Object.entries(places).forEach(([place, one]) => localStorage.setItem(place, JSON.stringify(one))); }", places)


@pytest.mark.parametrize(("own", "after"), [
    (HERS, {"club:/": HERS, "beside": [HIS]}),  # her book is at "/", and he leaves the club
    (HIS, {"club:/": HIS}),  # it is the same person's: nothing has to be kept twice
])  # fmt: skip
def test_who_leaves_a_club_on_a_phone_of_two_keeps_her_own_book_beside_the_others(alone, opens, own, after):  # noqa: F811
    page = opens(wait="[data-press=begin]")
    on_this_phone(page, {"club:/": own, "club:abc": {"secret": "his", "been": True, "name": "Sunday readers"}})
    page.evaluate(KEEP, "keep.leaveClub('abc')")
    assert held(page) == after


def test_a_club_that_nobody_finds_any_more_leaves_nothing_behind(alone, opens):  # noqa: F811
    page = opens(wait="[data-press=begin]")
    on_this_phone(page, {"club:/": HERS, "club:abc": HIS})
    page.evaluate(KEEP, "keep.forgetClub('abc')")
    assert held(page) == {"club:/": HERS}


def test_changing_over_takes_everything_of_theirs_and_twice_is_as_before(alone, opens):  # noqa: F811
    page = opens(wait="[data-press=begin]")
    on_this_phone(page, {"club:/": HERS, "beside": [HIS]})
    page.evaluate(KEEP, "keep.changeOver()")
    assert held(page) == {"club:/": HIS, "beside": [HERS]}
    page.evaluate(KEEP, "keep.changeOver()")
    assert held(page) == {"club:/": HERS, "beside": [HIS]}


@pytest.mark.parametrize("line", ["home", "again", "first"])
def test_not_you_changes_the_two_over_with_all_that_is_theirs(alone, opens, line):  # noqa: F811
    """On each of the first screens; and the same press again brings the first of them back."""
    alone.read(page_alone_screens.a_book())
    line != "first" and alone.be(line=alone.last if line == "home" else page_alone_screens.LINE)
    page = opens(known=False, script=f"localStorage.getItem('beside') || (localStorage.setItem('club:/', {json.dumps(json.dumps({**HERS, 'secret': 's3cret'}))}), localStorage.setItem('beside', {json.dumps(json.dumps([HIS]))}))")
    page.wait_for_selector("button[data-press=not_you]")
    assert page.locator("button[data-press=not_you]").inner_text() == "Not you?"
    with page.expect_navigation():
        tap(page, "not_you")
    page.wait_for_selector("button[data-press]")
    assert page.locator("button[data-press=not_you]").count() == (line != "first"), "a book that nobody knows any more has nobody to change back to"
    assert alone.said("hello")[-1]["secret"] == "his"
    known = {**HERS, "secret": "s3cret"} if line != "first" else {}
    assert held(page)["beside"] == ([known] if known else [])


def test_on_a_phone_of_one_it_is_not_there(alone, opens):  # noqa: F811
    alone.be(line=page_alone_screens.LINE)
    page = opens()
    page.wait_for_selector("button[data-press=go_on]")
    assert page.locator("button[data-press=not_you]").count() == 0


OTHERS = "button.with-others[data-press=club]"


def test_a_newcomer_reads_that_there_are_others_and_the_line_leads_where_club_leads(alone, opens):  # noqa: F811
    page = opens(wait="[data-press=begin]")
    assert page.locator(OTHERS).inner_text().replace("\n", " ") == "With others? Join an evening, or start a club."
    assert page.locator(".wall .foot [data-press]").evaluate_all("all => all.map((one) => one.dataset.press)") == ["begin", "begin"], "the two ways into the book stay as they are"
    with page.expect_navigation():
        page.wait_for_timeout(850)
        page.locator(OTHERS).click()
    assert page.evaluate("location.pathname") == "/club"


def test_who_is_in_a_club_already_does_not_read_it(alone, opens):  # noqa: F811
    page = opens(wait="[data-press=begin]", script="""localStorage.setItem("club:abc", '{"secret": "hers"}')""")
    assert page.locator(OTHERS).count() == 0


def test_nor_does_who_has_begun(alone, opens):  # noqa: F811
    alone.be(line=page_alone_screens.LINE)
    page = opens()
    page.wait_for_selector("button[data-press=go_on]")
    assert page.locator(OTHERS).count() == 0


@pytest.mark.parametrize("code", ["en", "kn"])
@pytest.mark.parametrize("size", [PHONE, LOW])
def test_she_and_the_book_give_the_line_room_and_do_not_go(alone, opens, code, size):  # noqa: F811
    page = opens(size=size, locale=f"{code}-IN", wait="[data-press=begin]")
    settle(page)
    for one in (".lean", ".stands"):
        assert page.locator(one).evaluate("one => one.getBoundingClientRect().height") > 80, one
