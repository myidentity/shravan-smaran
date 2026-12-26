"""In a club: a part was recorded anew while the page of one of them lay open, and the server refuses the address that this page was given. Whoever hears goes on at her line, in the new sound."""

import re

import pytest

from tests.page_server import FIRST
from tests.page_together_browser import browser, club, friend, phone, press, until, wait_for  # noqa: F401
from tests.test_page_together_book import line, numbered

pytestmark = pytest.mark.browser


def a_night_with(word, seconds_a_line):
    night = numbered(seconds_a_line=seconds_a_line)
    for part in night.values():
        part["sound"] += f"?v={word}"
    return night


def test_a_club_goes_on_in_the_new_sound_at_her_line(club, phone):
    club.read(a_night_with("old", 1.0))
    club.be("en", "paused", "Amma", line=FIRST + 2).people = [friend(0, "reading", FIRST + 6)]
    page = phone()
    press(page, "go_on")
    until(page, "!book().paused && book().currentTime > 3.2")
    club.read(a_night_with("new", 3.0))
    page.route(re.compile(r"/sound/en\.m4a\?v=old"), lambda route: route.fulfill(status=410))
    page.evaluate("book().load()")  # the phone has let go of what it held
    until(page, "book().src.endsWith('?v=new') && !book().paused && book().currentTime > 0.2")
    assert 3.0 * 3 <= page.evaluate("book().currentTime") < 3.0 * 5, "her line, the fourth or the fifth, begins later in the new sound"
    assert line(page) in (f"Line {FIRST + 3}.", f"Line {FIRST + 4}.")
    wait_for(page, lambda: club.you["place"] == "reading")
