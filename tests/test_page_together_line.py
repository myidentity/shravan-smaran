"""The line to the server, on the page of a club: it is lost and comes back, it only looks alive, and a newer page takes the place of an older one."""

import pytest

from tests.page_server import FIRST
from tests.page_browser import settle
from tests.page_together_browser import box, browser, club, friend, friends, live, phone, press, until, wait_for, words  # noqa: F401

pytestmark = pytest.mark.browser


@pytest.fixture
def reader(club, phone):
    club.be("en", "paused", "Amma", line=FIRST + 2)
    page = phone()
    press(page, "go_on")
    until(page, "!book().paused && book().currentTime > 2.1")
    return page


@pytest.fixture
def in_the_room(club, phone):
    club.be("en", "room", "Amma")
    page = phone(clock=True)
    page.wait_for_selector("main.gather")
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


def test_a_stop_that_the_server_did_not_hear_is_told_when_the_line_is_back(reader, club):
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
    reader.wait_for_selector("main.door")
    reader.wait_for_selector("text=That did not work. Press again.")
    assert reader.evaluate("book().paused")
    assert reader.locator("main.sheet").count() == 1


def test_a_press_made_while_the_line_comes_back_is_not_lost(reader, club):
    club.drop()
    reader.wait_for_timeout(850)
    press(reader, "pause")
    wait_for(reader, lambda: club.you["place"] == "paused")


def test_a_line_that_only_looks_alive_is_made_anew(club, phone):
    club.be("en", "room", "Amma")
    page = phone()
    club.silent.add("start")
    live(page)
    press(page, "start")
    wait_for(page, lambda: len(club.said("hello")) == 2)
    assert club.said("hello")[1]["fresh"] is False


def test_the_page_that_a_newer_one_replaced_falls_silent_and_stays_away(reader, club):
    club.tell_state(people=friends(1))
    live(reader)
    press(reader, "ask")
    until(reader, "window.call?.published.length")
    club.say({"t": "replaced"})
    reader.wait_for_selector("main.door")
    assert reader.evaluate("book().paused")
    assert reader.evaluate("phone.tracks.every((track) => track.readyState === 'ended')")
    until(reader, "!call.room")
    club.drop()
    reader.wait_for_timeout(1300)
    assert len(club.said("hello")) == 1
    assert reader.locator(".notice").inner_text() == ""
    club.you = {**club.you, "place": "paused"}
    press(reader, "come_in")
    reader.wait_for_selector("button[data-press=go_on]")
    assert club.said("hello")[1]["fresh"] is True


def test_the_replaced_page_goes_from_the_door_into_the_room_with_one_press(club, phone):
    club.be("en", "room", "Amma")
    page = phone()
    page.wait_for_selector("main.gather")
    club.say({"t": "replaced"})
    page.wait_for_selector("main.door")
    club.you = {**club.you, "place": "door"}
    live(page)
    press(page, "come_in")
    page.wait_for_selector("main.gather")
    assert len(club.said("come_in")) == 1


def test_a_language_chosen_on_the_replaced_page_goes_in_with_them(club, phone):
    club.be("en", "room", "Amma")
    page = phone()
    page.wait_for_selector("main.gather")
    club.say({"t": "replaced"})
    page.wait_for_selector("main.door")
    club.you = {**club.you, "place": "door"}
    live(page)
    page.locator("button[data-value=kn]").click()
    page.wait_for_selector("main.door:lang(kn)")
    live(page)
    press(page, "come_in")
    page.wait_for_selector("main.gather")
    assert club.you["language"] == "kn" and page.evaluate("document.documentElement.lang") == "kn"


def test_a_message_that_makes_no_sense_changes_nothing(club, phone):
    club.be("en", "room", "Amma")
    page = phone()
    page.wait_for_selector("main.gather")
    for nonsense in ({"t": "a new kind"}, [], {"t": "ok", "n": 999}):
        club.say(nonsense)
    page.wait_for_timeout(100)
    assert page.locator("main.gather").count() == 1


def dead(club, page):
    """The line looks open, and nothing passes any more."""
    club.deaf = True
    page.wait_for_timeout(100)


def test_a_page_that_has_heard_nothing_for_long_connects_anew(in_the_room, club):
    dead(club, in_the_room)
    in_the_room.clock.fast_forward(24_000)
    in_the_room.wait_for_timeout(400)
    assert len(club.said("hello")) == 1
    club.deaf = False
    in_the_room.clock.fast_forward(2_000)
    wait_for(in_the_room, lambda: len(club.said("hello")) == 2)
    assert club.said("hello")[1]["fresh"] is False


def test_a_word_from_the_server_now_and_then_is_enough(in_the_room, club):
    for _ in range(4):
        in_the_room.clock.fast_forward(20_000)
        club.say({"t": "here"})
        in_the_room.wait_for_timeout(100)
    assert len(club.said("hello")) == 1


@pytest.mark.parametrize("sign", ["online", "seen"])
@pytest.mark.parametrize("alive", [True, False])
def test_when_the_network_or_the_eye_is_back_the_line_is_asked_and_not_trusted(in_the_room, club, sign, alive):
    if not alive:
        dead(club, in_the_room)
    in_the_room.evaluate(
        "(sign) => sign === 'online' ? dispatchEvent(new Event('online')) : document.dispatchEvent(new Event('visibilitychange'))", sign
    )
    wait_for(in_the_room, lambda: len(club.asked) == 1)
    club.deaf = False
    in_the_room.wait_for_timeout(300)
    in_the_room.clock.fast_forward(3_000)
    if alive:
        in_the_room.wait_for_timeout(500)
        assert len(club.said("hello")) == 1
    else:
        wait_for(in_the_room, lambda: len(club.said("hello")) == 2)


def test_a_line_that_is_only_being_made_when_the_network_comes_is_made_anew(in_the_room, club):
    club.drop(stay_away=True)
    in_the_room.wait_for_timeout(100)
    club.open = True
    in_the_room.evaluate("dispatchEvent(new Event('online'))")
    wait_for(in_the_room, lambda: len(club.said("hello")) == 2, seconds=0.4)


@pytest.mark.parametrize(("place", "main"), [("room", "start"), ("paused", "go_on"), ("ended", "come_in"), ("door", "come_in")])
def test_while_the_line_is_dark_the_screen_says_that_it_is_looking_for_it(club, phone, place, main):
    club.be("en", place, "Amma", line=FIRST + 1).people = friends(1)
    page = phone(clock=True)
    page.wait_for_selector(f"button[data-press={main}]")
    settle(page)  # with the page's own letters two presses may share a row that did not before
    club.say({"t": "here"})  # and the page has heard from the server just now, however long the letters took
    dead(club, page)
    club.open = False
    before = box(page, main)
    page.clock.fast_forward(24_000)
    page.wait_for_timeout(300)
    assert "Looking for the connection" not in words(page)
    page.clock.fast_forward(2_000)
    page.wait_for_selector("text=Looking for the connection")
    assert box(page, main) == before, "and the main press stays under the finger"
    club.deaf, club.open = False, True
    page.clock.fast_forward(6_000)
    page.wait_for_selector("text=Looking for the connection", state="detached")


def test_a_page_whose_line_never_was_open_says_so_too(club, phone):
    club.open = False
    page = phone(clock=True, wait="main.awaited")
    page.clock.fast_forward(26_000)
    page.wait_for_selector("text=Looking for the connection")
