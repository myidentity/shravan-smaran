"""Somebody reads at `/` while they are taken out of their club: the book goes on, and the phone forgets the club. `server/MESSAGES.md`, "Taking somebody out"."""

import pytest

from tests.page_alone_browser import alone, browser, opens, until  # noqa: F401
from tests.page_server import FIRST

pytestmark = pytest.mark.browser
HELD = """() => { const held = JSON.stringify({ secret: "hers", been: true }); localStorage.setItem("club:/", held); localStorage.setItem("club:abc", held); localStorage.setItem("last-club", "abc"); }"""
CLUB = "import('/page/js/keep.js').then((keep) => keep.clubAddress())"


def test_the_book_stays_open_and_club_leads_to_where_there_are_others(alone, opens):  # noqa: F811
    alone.be(line=FIRST + 5)
    alone.club_light = True
    page = opens()
    page.evaluate(HELD)
    page.wait_for_selector(".tabs")
    before = page.locator("main").get_attribute("class")
    assert page.evaluate(CLUB) == "/c/abc"
    alone.say({"t": "left"})
    until(page, "localStorage.getItem('club:abc') === null")
    assert page.evaluate(CLUB) == "/club" and page.evaluate("JSON.parse(localStorage.getItem('club:/')).secret") == "hers"
    assert page.evaluate("location.pathname") == "/" and page.locator("main").get_attribute("class") == before


def test_a_club_of_somebody_else_who_reads_on_this_phone_stays(alone, opens):  # noqa: F811
    alone.be(line=FIRST + 5)
    page = opens()
    page.evaluate(HELD)
    page.evaluate("localStorage.setItem('club:abc', JSON.stringify({ secret: 'his' }))")
    alone.say({"t": "left"})
    page.wait_for_timeout(150)
    assert page.evaluate("JSON.parse(localStorage.getItem('club:abc')).secret") == "his"
