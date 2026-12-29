"""What the server hears when the line is back, however long it was gone; and a newer page that takes the place of an older one."""

import pytest

from tests.page_alone_browser import asks_aloud, alone, browser, has, opens, tap  # noqa: F401
from tests.page_browser import until, wait_for
from tests.page_server import FIRST

pytestmark = pytest.mark.browser


def reads(page):
    until(page, "!book().paused && book().currentTime > 0.2")


def test_what_she_heard_without_a_line_is_not_lost_when_she_leaves(alone, opens):
    alone.be(line=FIRST + 2)
    page = opens()
    tap(page, "go_on")
    reads(page)
    alone.drop(stay_away=True)
    until(page, "book().currentTime > 5.2")
    tap(page, "leave")
    alone.open = True
    wait_for(page, lambda: alone.you["place"] == "door" and alone.you["line"] >= FIRST + 5, seconds=8)


def test_from_the_beginning_without_a_line_is_told_too(alone, opens):
    alone.be(line=FIRST + 12)
    page = opens()
    page.wait_for_selector("text=Where were we?")
    alone.drop(stay_away=True)
    tap(page, "restart")
    reads(page)
    page.wait_for_timeout(3300)  # the press has given up
    alone.open = True
    wait_for(page, lambda: alone.you["place"] == "reading" and alone.you["line"] < FIRST + 9, seconds=8)
    assert alone.you["furthest"] == FIRST + 12


def test_a_language_chosen_without_a_line_is_told_too(alone, opens):
    alone.be(line=FIRST + 2)
    page = opens()
    page.wait_for_selector("text=Where were we?")
    alone.drop(stay_away=True)
    tap(page, "language", "kn")
    tap(page, "go_on")
    page.wait_for_timeout(3300)  # the press has given up
    alone.open = True
    wait_for(page, lambda: alone.you["place"] == "reading" and alone.you["language"] == "kn", seconds=8)
    assert page.evaluate("document.documentElement.lang") == "kn"


def test_a_call_that_opens_after_she_has_given_up_is_closed_again(alone, opens):
    alone.be(line=FIRST + 2)
    page = opens()
    tap(page, "go_on")
    alone.silent = {"ask"}
    asks_aloud(page, opens=False)
    page.wait_for_selector("text=That did not work.", timeout=6000)
    alone.silent = set()
    page.wait_for_timeout(1000)
    alone.move("asking", ask=77)
    wait_for(page, lambda: alone.you["place"] == "paused")


def test_a_newer_page_takes_over_and_this_one_comes_back_on_a_press(alone, opens):
    alone.be(line=FIRST + 2)
    page = opens()
    tap(page, "go_on")
    reads(page)
    alone.say({"t": "replaced"})
    page.wait_for_selector("text=Where were we?")
    assert page.evaluate("book().paused")
    page.wait_for_timeout(800)
    assert len(alone.said("hello")) == 1
    alone.be(line=FIRST + 9)  # the newer page has read on
    tap(page, "go_on")
    wait_for(page, lambda: alone.you["place"] == "reading" and alone.said("hello")[-1]["fresh"])
    until(page, "!book().paused && book().currentTime >= 9")


def test_a_microphone_that_is_open_when_the_line_dies_does_not_stay_open(alone, opens):
    alone.be(line=FIRST + 2)
    page = opens()
    tap(page, "go_on")
    asks_aloud(page)
    until(page, "window.call?.published.length > 0")
    alone.drop(stay_away=True)
    alone.move("paused")
    alone.open = True
    until(page, "phone.tracks.every((track) => track.readyState === 'ended')")
    page.wait_for_selector('button[data-press="go_on"]')
