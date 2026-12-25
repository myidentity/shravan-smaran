"""The line to the server dies and comes back: the book goes on, and the server is told what it has missed."""

import pytest

from tests.page_alone_browser import STILL, alone, browser, has, opens, scroll_to, seen, settle, tap  # noqa: F401
from tests.page_browser import until, wait_for
from tests.page_server import FIRST, a_night

pytestmark = pytest.mark.browser


def reads(page):
    until(page, "!book().paused && book().currentTime > 0.2")


def test_the_book_plays_on_and_its_line_is_told_when_the_line_is_back(alone, opens):
    page = opens()
    tap(page, "begin", "ear")
    reads(page)
    alone.drop(stay_away=True)
    until(page, "book().currentTime > 3.3")
    assert alone.you["line"] < FIRST + 3
    alone.open = True
    wait_for(page, lambda: alone.you["line"] >= FIRST + 3, seconds=8)
    assert alone.said("hello")[1]["fresh"] is False and not page.evaluate("book().paused")
    assert alone.made == 1


def test_a_book_that_begins_without_a_line_makes_her_a_person_when_it_is_back(alone, opens):
    page = opens()
    page.wait_for_timeout(300)
    alone.drop(stay_away=True)
    tap(page, "begin", "ear")
    reads(page)
    page.wait_for_timeout(3300)  # the press has given up
    assert alone.made == 0 and not page.evaluate("book().paused")
    alone.open = True
    wait_for(page, lambda: alone.you and alone.you["line"] >= FIRST + 3, seconds=8)
    assert alone.made == 1


def test_a_stop_that_the_server_did_not_hear_is_told_when_the_line_is_back(alone, opens):
    alone.be(line=FIRST + 2)
    page = opens()
    tap(page, "go_on")
    reads(page)
    alone.drop(stay_away=True)
    tap(page, "pause")
    assert page.evaluate("book().paused")
    page.wait_for_selector("text=Your place is kept.")
    alone.open = True
    wait_for(page, lambda: alone.you["place"] == "paused", seconds=8)
    assert page.evaluate("book().paused")


def test_changing_over_without_a_line_works_and_is_told(alone, opens):
    alone.read(a_night(lines=60))
    alone.be(line=FIRST + 2)
    page = opens()
    settle(page)
    tap(page, "go_on")
    reads(page)
    alone.drop(stay_away=True)
    tap(page, "read")
    page.wait_for_selector(".page")
    page.wait_for_timeout(STILL)
    many = len(seen(page))
    scroll_to(page, seen(page)[-1])  # she reads on for two screens
    page.wait_for_timeout(STILL)
    scroll_to(page, seen(page)[-1])
    page.wait_for_timeout(STILL)
    here = seen(page)
    assert here[0] > FIRST + 2 + many
    alone.open = True
    wait_for(page, lambda: alone.you["place"] == "text", seconds=8)
    wait_for(page, lambda: (alone.you["line"], alone.you["furthest"]) == (here[0], here[-1]))


def test_leaving_without_a_line_is_told_and_the_book_does_not_begin_again(alone, opens):
    alone.be(line=FIRST + 2)
    page = opens()
    tap(page, "go_on")
    reads(page)
    alone.drop(stay_away=True)
    tap(page, "leave")
    page.wait_for_selector("text=Where were we?")
    alone.open = True
    wait_for(page, lambda: alone.you["place"] == "door", seconds=8)
    assert page.evaluate("book().paused")
