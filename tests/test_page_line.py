"""The line to the server: it is lost and comes back, and a newer page takes the place of an older one."""

import pytest

from tests.page_browser import browser, club, live, phone, press, until, wait_for  # noqa: F401
from tests.page_server import FIRST, somebody

pytestmark = pytest.mark.browser


@pytest.fixture
def reader(club, phone):
    club.be("en", "paused", "Amma", line=FIRST + 2)
    page = phone()
    press(page, "go_on")
    until(page, "!book().paused && book().currentTime > 2.1")
    return page


def test_the_book_reads_on_while_the_line_is_lost_and_the_server_hears_the_new_line_after(reader, club):
    club.drop(stay_away=True)
    until(reader, "book().currentTime > 3.2")
    assert not reader.evaluate("book().paused")
    club.open = True
    wait_for(reader, lambda: len(club.said("hello")) == 2)
    wait_for(reader, lambda: club.heard[-1]["t"] == "at" and club.heard[-2]["t"] == "hello")
    assert club.said("hello")[1]["fresh"] is False
    assert club.said("hello")[0]["page"] == club.said("hello")[1]["page"]
    assert club.you["line"] >= FIRST + 3
    assert not reader.evaluate("book().paused")


def test_a_pause_that_the_server_did_not_hear_is_told_when_the_line_is_back(reader, club):
    club.drop(stay_away=True)
    live(reader)
    press(reader, "pause")
    assert reader.evaluate("book().paused")
    reader.wait_for_selector("text=That did not work. Press again.")
    assert reader.evaluate("book().paused")
    club.open = True
    wait_for(reader, lambda: club.you["place"] == "paused", seconds=9)
    reader.wait_for_selector("button[data-press=go_on]")
    assert reader.evaluate("book().paused")


def test_leaving_without_a_line_never_starts_the_book_again(reader, club):
    club.drop(stay_away=True)
    live(reader)
    press(reader, "leave")
    reader.wait_for_selector(".door")
    reader.wait_for_selector("text=That did not work. Press again.")
    assert reader.evaluate("book().paused")
    assert reader.locator(".reading").count() == 1


def test_a_press_made_while_the_line_comes_back_is_not_lost(reader, club):
    club.drop()
    reader.wait_for_timeout(850)
    press(reader, "pause")
    wait_for(reader, lambda: club.you["place"] == "paused")


def test_a_line_that_only_looks_alive_is_made_anew(club, phone):
    club.be("en", "room", "Amma")
    page = phone()
    page.wait_for_selector(".room")
    club.silent.add("start")
    press(page, "start")
    wait_for(page, lambda: len(club.said("hello")) == 2)
    assert club.said("hello")[1]["fresh"] is False


def test_the_page_that_a_newer_one_replaced_falls_silent_and_stays_away(reader, club):
    club.tell_state(people=[somebody(1, "Rajesh", 0, inviter=True)])
    press(reader, "ask")
    until(reader, "window.call?.published.length")
    club.say({"t": "replaced"})
    reader.wait_for_selector(".door")
    assert reader.evaluate("book().paused")
    assert reader.evaluate("phone.tracks.every((track) => track.readyState === 'ended')")
    until(reader, "!call.room")
    club.drop()
    reader.wait_for_timeout(1300)
    assert len(club.said("hello")) == 1
    assert reader.locator(".trouble").inner_text() == ""
    club.you = {**club.you, "place": "paused"}
    press(reader, "come_in")
    reader.wait_for_selector("button[data-press=go_on]")
    assert club.said("hello")[1]["fresh"] is True


def test_the_replaced_page_goes_from_the_door_into_the_room_with_one_press(club, phone):
    club.be("en", "room", "Amma")
    page = phone()
    page.wait_for_selector(".room")
    club.say({"t": "replaced"})
    page.wait_for_selector(".door")
    club.you = {**club.you, "place": "door"}
    live(page)
    press(page, "come_in")
    page.wait_for_selector(".room")
    assert len(club.said("come_in")) == 1


def test_a_message_that_makes_no_sense_changes_nothing(club, phone):
    club.be("en", "room", "Amma")
    page = phone()
    page.wait_for_selector(".room")
    club.say({"t": "a new kind"})
    club.say([])
    club.say({"t": "ok", "n": 999})
    page.wait_for_timeout(100)
    assert page.locator(".room").count() == 1
