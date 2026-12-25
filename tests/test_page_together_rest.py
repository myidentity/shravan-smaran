"""A club's page that is left open lets its call go by itself, and the next press enters again; and the day's talking that is used up."""

import pytest

from tests.page_server import FIRST, a_night
from tests.page_together_browser import browser, club, friend, live, phone, press, until, wait_for  # noqa: F401

pytestmark = pytest.mark.browser
RAJESH = friend(0)
MINUTE = 60_000


def opened(club, phone, place, *people, line=FIRST + 2):
    """A page whose clock a test turns, in its call."""
    club.be("en", place, "Amma", line=line).people = list(people)
    page = phone(clock=True)
    until(page, "window.call?.room")
    return page


def later(page, minutes):
    page.clock.fast_forward(minutes * MINUTE)
    page.wait_for_timeout(300)


def in_the_call(page):
    return page.evaluate("Boolean(call.room)")


def test_a_paused_book_keeps_its_call_for_five_minutes_and_a_question_enters_again(club, phone):
    page = opened(club, phone, "paused")
    page.evaluate("call.join('svaram', true)")  # Svaram's own open track is no sign of life
    later(page, 4.5)
    assert in_the_call(page)
    later(page, 1)
    until(page, "!call.room")
    assert page.locator("main.evening").count() == 1
    passes = len(club.said("pass"))
    later(page, 3)
    assert len(club.said("pass")) == passes, "it does not come back by itself"
    press(page, "ask")
    until(page, "call.room && call.published.length")
    assert page.evaluate("call.published[0]") == {"name": "ask-41", "buffer": True, "state": "live"}


def test_alone_in_the_room_the_call_is_let_go_and_talk_enters_again(club, phone):
    page = opened(club, phone, "room")
    later(page, 5.5)
    until(page, "!call.room")
    club.tell_state(people=[RAJESH])
    page.wait_for_selector("button[data-press=talk]")
    live(page)
    press(page, "talk")
    until(page, "call.room && call.published.length")
    assert page.evaluate("call.published[0].name") == "talk"


def test_two_quiet_people_let_it_go_too(club, phone):
    page = opened(club, phone, "room", RAJESH)
    page.evaluate("call.join('p-1')")
    later(page, 5.5)
    until(page, "!call.room")


@pytest.mark.parametrize("whose", ["hers", "his"])
def test_an_open_microphone_that_is_heard_holds_the_call_but_not_for_ever(club, phone, whose):
    page = opened(club, phone, "room", RAJESH)
    page.evaluate("(mic) => call.join('p-1', mic)", whose == "his")
    if whose == "hers":
        press(page, "talk")
        until(page, "call.published.length")
    for _ in range(11):
        later(page, 5)
        assert in_the_call(page)
    later(page, 6)
    until(page, "!call.room")
    assert page.evaluate("phone.tracks.every((track) => track.readyState === 'ended')")


def test_a_microphone_that_nobody_hears_is_closed(club, phone):
    page = opened(club, phone, "room", RAJESH)
    press(page, "talk")
    until(page, "call.published.length")
    later(page, 5.5)
    until(page, "!call.room")
    assert page.evaluate("phone.tracks.every((track) => track.readyState === 'ended')")
    page.wait_for_selector("button[data-press=talk]")


def test_every_press_begins_the_five_minutes_anew_and_the_server_hears_of_it(club, phone):
    club.read(a_night(3, 60.0))  # no line begins meanwhile: only the presses count
    page = opened(club, phone, "paused", line=FIRST)
    for name in ("go_on", "pause", "go_on", "pause"):
        later(page, 4)
        stirs = club.stirs
        press(page, name)
        wait_for(page, lambda before=stirs: club.stirs == before + 1)
        page.wait_for_timeout(500)  # the sound has begun, or ended
    assert in_the_call(page)
    later(page, 5.5)
    until(page, "!call.room")


def test_the_book_that_is_read_holds_the_call(club, phone):
    page = opened(club, phone, "paused")
    later(page, 4.5)
    press(page, "go_on")
    line = club.you["line"]
    wait_for(page, lambda: club.you["line"] > line + 1)
    later(page, 4)
    assert in_the_call(page)


def test_a_sound_that_the_phone_holds_back_does_not(club, phone):
    page = opened(club, phone, "paused")
    page.evaluate("() => { HTMLMediaElement.prototype.play = () => Promise.reject(new DOMException('no', 'NotAllowedError')) }")
    press(page, "go_on")
    page.wait_for_selector("text=Tap to listen")
    wait_for(page, lambda: club.you["place"] == "reading")
    page.wait_for_selector("button[data-press=listen]:not([aria-busy])")
    page.wait_for_timeout(200)
    later(page, 5.5)
    until(page, "!call.room")


def test_whoever_presses_in_the_room_brings_the_others_back_to_the_call(club, phone):
    page = opened(club, phone, "room", RAJESH)
    later(page, 5.5)
    until(page, "!call.room")
    club.tell_state(stirred="another word")
    until(page, "call.room")
    club.tell_state(name="A new name")
    later(page, 5.5)
    until(page, "!call.room")  # the same word a second time is no press


def test_a_start_by_another_takes_a_resting_page_along_into_its_own_call(club, phone):
    page = opened(club, phone, "room", RAJESH)
    later(page, 5.5)
    club.move("reading")
    until(page, "call.room")
    assert club.said("pass")[-1]["room"] == "own"


def test_a_question_that_nobody_ever_hears_ends_as_a_paused_book(club, phone):
    page = opened(club, phone, "paused")
    press(page, "ask")
    until(page, "call.published.length")
    later(page, 5.5)
    wait_for(page, lambda: club.you["place"] == "paused")
    page.wait_for_selector("button[data-press=go_on]")
    until(page, "!call.room")
    assert page.evaluate("phone.tracks.every((track) => track.readyState === 'ended')")


def test_an_answer_whose_call_has_gone_leaves_the_screen_with_it(club, phone):
    """ "Again" under it could not be said any more."""
    page = opened(club, phone, "paused")
    page.evaluate("call.join('svaram')")
    press(page, "ask")
    until(page, "call.published.length")
    page.evaluate("(message) => call.svaram(message)", {"t": "answer", "ask": 41, "q": 7, "text": "A fond name.", "kind": "answer"})
    live(page)
    press(page, "mic_off")
    wait_for(page, lambda: club.you["place"] == "paused")
    assert page.locator(".answer").count() == 1
    later(page, 5.5)
    assert page.locator(".answer").count() == 0 and page.locator("button[data-press=ask]").count() == 1


def test_a_press_while_the_line_is_lost_is_told_when_it_is_back(club, phone):
    page = opened(club, phone, "room", RAJESH)
    club.drop(stay_away=True)
    page.wait_for_timeout(200)
    stirs = club.stirs
    press(page, "talk")
    page.wait_for_timeout(300)
    assert club.stirs == stirs
    club.open = True
    wait_for(page, lambda: club.stirs == stirs + 1, seconds=8)


ENOUGH = "That is all the talking for today. The book reads on."


def test_when_the_day_has_had_its_most_the_room_says_so_and_offers_no_talk(club, phone):
    page = opened(club, phone, "room", RAJESH)
    press(page, "talk")
    until(page, "call.published.length")
    club.tell_state(enough=True)
    until(page, "!call.room")
    assert page.evaluate("phone.tracks.every((track) => track.readyState === 'ended')")
    page.wait_for_selector(f"text={ENOUGH}")
    assert page.locator("button[data-press=talk]").count() == 0 and page.locator("button[data-press=start]").count() == 1
    club.tell_state(enough=False)
    page.wait_for_selector("button[data-press=talk]")
    until(page, "call.room")


def test_the_book_reads_on_without_a_call_and_without_a_question(club, phone):
    page = opened(club, phone, "paused")
    press(page, "ask")
    until(page, "call.published.length")
    club.tell_state(enough=True)
    wait_for(page, lambda: club.you["place"] == "paused")
    until(page, "!call.room")
    page.wait_for_selector(f"text={ENOUGH}")
    assert page.locator("button[data-press=ask]").count() == 0
    live(page)
    press(page, "go_on")
    line = club.you["line"]
    wait_for(page, lambda: club.you["line"] > line)
    assert page.evaluate("!call.room && phone.tracks.every((track) => track.readyState === 'ended')")


LONG = "The microphone was open for long, and has closed."


def test_words_that_svaram_hears_count_like_a_press(club, phone):
    page = opened(club, phone, "paused")
    page.evaluate("call.join('svaram')")
    press(page, "ask")
    until(page, "call.published.length")
    for number in range(9):
        later(page, 4.5)
        page.evaluate("(message) => call.svaram(message)", {"t": "heard", "ask": 41, "text": f"And {number}?"})
        page.wait_for_selector(f"text=And {number}?")
    assert in_the_call(page), "forty minutes of talk without a press"
    assert page.evaluate("phone.tracks.at(-1).readyState") == "live"


def test_when_the_longest_time_is_over_the_screen_says_so_until_the_next_press(club, phone):
    page = opened(club, phone, "room", RAJESH)
    page.evaluate("call.join('p-1')")
    press(page, "talk")
    until(page, "call.published.length")
    for _ in range(11):
        later(page, 5)
    assert page.locator(f"text={LONG}").count() == 0
    later(page, 6)
    until(page, "!call.room")
    page.wait_for_selector(f"text={LONG}")
    live(page)
    press(page, "talk")
    page.wait_for_selector(f"text={LONG}", state="detached")


def test_a_quiet_call_that_is_let_go_needs_no_sentence(club, phone):
    page = opened(club, phone, "room")
    later(page, 5.5)
    until(page, "!call.room")
    assert page.locator(f"text={LONG}").count() == 0
