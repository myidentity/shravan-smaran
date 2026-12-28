"""The room of a club that reads apart, and its talk: one alone is in no call, the talk stands there when somebody comes, and no press starts the book."""

import pytest

from tests.page_club_screens import apart, apart_after_a_talk, apart_after_a_talk_not_begun, apart_alone_not_begun, apart_before_anybody_has_begun, apart_finished, apart_talk, apart_talk_of_two
from tests.page_talk_across import OTHER, SHORT, SIZES
from tests.page_together_browser import browser, club, friend, phone, until, wait_for, words  # noqa: F401
from tests.page_together_screens import TALK
from tests.test_page_club_page import presses, tap

pytestmark = pytest.mark.browser
OPEN = {**TALK, "invited_ms": 0}


def alone_in_the_room(club, phone, make=apart):
    make(club, "en")
    page = phone(wait="main.our-club")
    tap(page, "come_in")
    page.wait_for_selector(".only-talk")
    return page


def test_the_page_leads_to_the_talk_and_to_her_own_book_and_not_to_the_start_of_one(club, phone):
    apart(club, "en")
    page = phone(wait="main.our-club")
    assert presses(page) == ["read_on", "come_in"]
    assert "we talk." in words(page) and "Not finished? Come as you are." in words(page) and "Go to the talk" in words(page) and "Start the book" not in words(page)
    page.route(f"{club.address}/", lambda route: route.fulfill(content_type="text/html", body="<title>her own book</title>"))
    tap(page, "read_on")
    page.wait_for_url("**/#go-on")
    assert page.url == f"{club.address}/#go-on"


def test_who_has_finished_has_nothing_to_go_on_with(club, phone):
    apart_finished(club, "en")
    page = phone(wait="main.our-club")
    assert presses(page) == ["come_in"]
    tap(page, "come_in")
    page.wait_for_selector(".not-here")
    assert presses(page) == []


def test_one_alone_is_the_first_and_no_call_is_even_asked_for(club, phone):
    page = alone_in_the_room(club, phone)
    page.wait_for_selector("text=You are the first.")
    page.wait_for_timeout(700)
    assert "The talk begins when somebody comes." in words(page) and presses(page) == ["read_on"]
    assert club.said("pass") == [] and page.evaluate("window.call?.rooms?.length ?? 0") == 0


def test_when_somebody_comes_the_call_and_the_talk_are_there(club, phone):
    page = alone_in_the_room(club, phone)
    club.tell_state(people=[friend(0)], discussion=OPEN)
    page.wait_for_selector(".talk")
    until(page, "window.call?.room")
    assert presses(page) == ["talk", "ask_svaram"] and "Svaram is the book’s helper." in words(page)
    assert page.evaluate("phone.asked") == [], "whoever comes in is muted"


def test_when_the_other_goes_the_microphone_is_closed_and_the_call_is_let_go(club, phone):
    page = alone_in_the_room(club, phone)
    club.tell_state(people=[friend(0)], discussion=OPEN)
    until(page, "window.call?.room")
    tap(page, "talk")
    until(page, "phone.tracks.some((track) => track.readyState === 'live')")
    club.tell_state(people=[], discussion=None, over="one_left")
    page.wait_for_selector("text=The others have gone. The talk is over.")
    until(page, "phone.tracks.every((track) => track.readyState === 'ended') && call.room === null")
    asked = len(club.said("pass"))
    page.wait_for_timeout(700)
    assert len(club.said("pass")) == asked
    club.tell_state(over=None)
    page.wait_for_selector("text=Nobody else is here now.")
    assert "You are the first" not in words(page), "somebody was here"


def test_after_a_talk_a_press_begins_the_next(club, phone):
    go = apart_after_a_talk(club, "en")
    page = phone(wait="main.our-club")
    go(page)
    assert presses(page) == ["read_on", "discuss"] and page.locator("button.main").inner_text() == "Talk"
    tap(page, "discuss")
    page.wait_for_selector(".talk")
    assert len(club.said("discuss")) == 1


READS = {"en": ("Read to Milestone One", "Read on"), "kn": ("ಮೈಲಿಗಲ್ಲು 1ರವರೆಗೆ ಓದಿ", "ಮುಂದೆ ಓದಿ")}


@pytest.mark.parametrize("make", [apart_alone_not_begun, apart_before_anybody_has_begun, apart_after_a_talk_not_begun])
@pytest.mark.parametrize("code", ["en", "kn"])
def test_who_has_not_begun_is_asked_to_read_the_night_and_not_what_comes_then(club, phone, make, code):
    """The same words as on the club's page: "Read on" is for who stands in the middle of it."""
    go = make(club, code)
    page = phone(wait="main.our-club", locale=f"{code}-IN")
    go(page)
    reads, then = READS[code]
    assert page.locator("[data-press=read_on]").inner_text() == reads and then not in words(page)


@pytest.mark.parametrize("code", ["en", "kn"])
def test_who_has_begun_goes_on_from_the_room(club, phone, code):
    go = apart_after_a_talk(club, code)
    page = phone(wait="main.our-club", locale=f"{code}-IN")
    go(page)
    assert page.locator("[data-press=read_on]").inner_text() == READS[code][1]


def test_two_of_whom_none_has_begun_can_speak_and_go_on_reading(club, phone):
    page = alone_in_the_room(club, phone)
    club.tell_state(people=[friend(0)])
    page.wait_for_selector(".gather")
    assert presses(page) == ["talk", "read_on"] and "Start the book" not in words(page)


def test_while_svaram_cannot_help_no_screen_says_that_it_does(club, phone):
    go = apart_talk(club, "en")
    club.svaram_spent = True
    page = phone(wait="main.our-club")
    go(page)
    assert "Lost the thread" not in words(page)


@pytest.mark.parametrize("code", ["en", "kn"])
def test_what_the_other_of_two_says_stands_under_their_name_in_her_language(club, phone, code):
    go = apart_talk_of_two(club, code)
    page = phone(wait="main.our-club", locale=f"{code}-IN")
    go(page)
    text, said = SHORT[code]
    page.evaluate("message => call.svaram(message)", {"t": "put_across", "discussion": OPEN["number"], "person": 1, "language": OTHER[code], "text": text, "said": said})
    page.wait_for_selector(".across")
    assert page.locator(".across .line").inner_text() == text and page.locator(".across .own").inner_text() == said and page.locator(".points").count() == 1
    assert page.locator(".lost, .who-svaram").count() == 0, "one thing at a time stands over the presses"
    for size in SIZES:
        page.set_viewport_size({"width": size[0], "height": size[1]})
        page.wait_for_timeout(100)
        leaf, presses, names = (page.locator(one).first.bounding_box() for one in (".across", ".talking", ".bench"))
        assert names["y"] + names["height"] < leaf["y"] and leaf["y"] + leaf["height"] <= presses["y"], size
        assert page.locator(".wall .person").first.is_visible() and page.locator(".by-ai").count() == 1
    page.evaluate("call.part('p-1')")
    page.wait_for_selector(".across", state="detached")


def test_a_newer_page_of_hers_has_the_call(club, phone):
    go = apart_talk(club, "en")
    page = phone(wait="main.our-club")
    go(page)
    club.say({"t": "replaced"})
    page.wait_for_selector("main.our-club")
    until(page, "call.room === null")
    wait_for(page, lambda: club.said("pass"))
