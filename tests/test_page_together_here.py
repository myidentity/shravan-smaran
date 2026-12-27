"""Who is here: everybody with their language, who can be heard, the microphone that only an own press opens, the count that anybody can stop."""

import pytest

from tests.page_server import FIRST, somebody
from tests.page_together_browser import box, browser, club, friend, friends, live, phone, press, until, wait_for, words  # noqa: F401

pytestmark = pytest.mark.browser
RAJESH = friend(0)


@pytest.fixture
def room(club, phone):
    """The page of somebody who is in the room, together with the inviter."""
    club.be("en", "room", "Amma").people = [RAJESH]
    page = phone()
    page.wait_for_selector("main.gather")
    return page


def ended(page):
    return page.evaluate("phone.tracks.length > 0 && phone.tracks.every((track) => track.readyState === 'ended')")


def talk(page):
    press(page, "talk")
    page.wait_for_selector("button[data-press=stop_talking]")
    until(page, "call.published.length")


def labels(page):
    """What is read out of everybody, this reader first."""
    said = page.locator(".wall .bench li").evaluate_all("(all) => all.map((one) => one.getAttribute('aria-label'))")
    return said + page.locator(".riser li").evaluate_all("(all) => all.map((one) => one.getAttribute('aria-label'))")


def headline(page):
    return page.locator("h1").inner_text().replace("\n", " ")


# ---- who


def test_everybody_with_their_language_and_this_reader_first(room, club):
    club.tell_state(people=friends(3))
    assert labels(room) == [
        "You, English. Your microphone is off", "Rajesh, microphone off, English", "Nikhil, microphone off, English", "Meera, microphone off, Kannada",
    ]  # fmt: skip
    assert room.locator(".wall .bench li").first.inner_text().split() == ["You", "English"]


@pytest.mark.parametrize("many", [1, 2, 3, 4, 5, 8, 9, 12])
def test_nobody_is_left_out_however_many_there_are(room, club, many):
    club.tell_state(people=friends(many - 1))
    wait_for(room, lambda: len(labels(room)) == many)  # the page draws a moment after it was told
    assert room.locator(".wall .bench .person, .second-row .person, .riser .person").count() == many


def test_all_is_said_only_where_it_is_so(room, club):
    club.tell_state(people=friends(3))
    wait_for(room, lambda: headline(room) == "Four of you are here.")
    club.tell_state(all_here=True)
    wait_for(room, lambda: headline(room) == "All four of you are here.")
    until(room, "window.call?.room")
    room.evaluate("call.join('p-9')")  # one more, of whom the server says nothing
    assert headline(room) == "Five of you are here."


def test_the_first_is_told_so_but_not_in_the_middle_of_the_book(club, phone):
    club.be("en", "room", "Amma")
    page = phone()
    assert headline(page) == "You are the first."
    club.move("room", in_book=True)
    page.wait_for_selector("text=Your place is kept.")
    assert "first" not in headline(page)


@pytest.mark.parametrize(("place", "sentence"), [("reading", "The others are with the book."), ("paused", "The others are with the book."), ("ended", "You are the first.")])
def test_nor_is_whoever_comes_while_the_others_have_the_book_open(club, phone, place, sentence):
    club.be("en", "room", "Amma")
    club.people = [friend(2, place)]
    page = phone()
    page.wait_for_selector(".bench")
    assert headline(page) == sentence


@pytest.mark.parametrize(("speaks_up", "sentence"), [(True, "speaks up only when a fact slips"), (False, "Ask, and it answers")])
def test_no_more_is_promised_of_svaram_than_it_does_in_this_language(room, club, speaks_up, sentence):
    club.tell_state(speaks_up=speaks_up)
    assert sentence in room.locator(".knows").inner_text().replace("\n", " ")


@pytest.mark.parametrize("speaks_up", [True, False])
def test_nothing_is_promised_of_svaram_when_its_rupees_for_the_club_or_the_day_are_used_up(room, club, speaks_up):
    club.tell_state(speaks_up=speaks_up, svaram_spent=True)
    room.locator(".knows", has_text="Svaram cannot join in any more today.").wait_for()
    said = room.locator(".knows").inner_text().replace("\n", " ")
    assert "speaks up" not in said and "Ask, and it answers" not in said and room.locator(".knows").count() == 1


# ---- who can be heard


def test_nothing_is_promised_of_svaram_on_a_day_whose_talking_is_used_up(room, club):
    assert room.locator(".knows").count() == 1
    club.tell_state(enough=True)
    room.wait_for_selector(".note")
    assert room.locator(".knows").count() == 0


def test_who_can_be_heard_is_read_from_the_call(room):
    until(room, "window.call?.room")
    assert labels(room)[1] == "Rajesh, microphone off, English"
    room.evaluate("call.join('p-1', true)")
    assert labels(room)[1] == "Rajesh, microphone on, English"
    room.evaluate("call.speak('p-1')")
    assert labels(room)[1] == "Rajesh is speaking, English"
    assert room.locator(".speaking").count() == 1
    talk(room)
    assert labels(room)[0] == "You, English. Your microphone is on"


def test_somebody_who_is_in_the_call_is_shown_although_the_state_does_not_name_them(room, club):
    until(room, "window.call?.room")
    club.tell_state(people=[RAJESH, friend(2)])
    room.evaluate("call.join('p-3', true)")
    club.tell_state(people=[RAJESH])
    assert labels(room)[2] == "Nikhil, microphone on, English"
    club.tell_state(people=[RAJESH, friend(2, "reading")])
    assert labels(room)[2] == "Nikhil, microphone on, English"


def test_somebody_in_the_call_whom_this_page_has_never_seen_is_a_guest(club, phone):
    club.be("en", "room", "Rajesh", inviter=True)
    page = phone()
    until(page, "window.call?.room")
    page.evaluate("call.join('p-9')")
    assert labels(page)[1:] == ["Guest, microphone off"]


def test_svaram_is_nobody_of_the_room(club, phone):
    """They come back to the room, and the way out of their own call takes long."""
    club.be("en", "paused", "Amma")
    page = phone()
    until(page, "window.call?.room")
    page.evaluate("() => { call.join('agent-svaram', true); call.room.disconnect = () => new Promise(() => {}) }")
    club.move("room")
    page.wait_for_selector("main.gather")
    assert len(labels(page)) == 1


# ---- the microphone


def test_the_microphone_is_asked_for_in_the_tap_itself(room):
    talk(room)
    asked = room.evaluate("phone.asked")
    assert [one["tap"] for one in asked] == [True]
    assert asked[0]["wanted"]["audio"] == {"echoCancellation": True, "noiseSuppression": True, "autoGainControl": True}


def test_mute_closes_the_browsers_own_track(room):
    talk(room)
    assert not ended(room)
    live(room)
    press(room, "stop_talking")
    assert ended(room)
    until(room, "call.unpublished.length")
    room.wait_for_selector("button[data-press=talk]")


@pytest.mark.parametrize("place", ["reading", "door"])
def test_a_move_by_the_server_closes_it(room, club, place):
    talk(room)
    club.move(place)
    until(room, "phone.tracks.every((track) => track.readyState === 'ended')")


def test_leaving_closes_it_and_the_call(room):
    talk(room)
    press(room, "leave")
    assert ended(room)
    until(room, "!call.room")
    room.wait_for_selector("main.our-club")


def slow(club, phone, **more):
    club.library.clear()
    club.be("en", "room", "Amma").people = [RAJESH]
    page = phone(**more)
    press(page, "talk")
    page.wait_for_selector("button[data-press=stop_talking]")
    return page


def test_the_open_microphone_waits_for_a_library_that_is_slow(club, phone):
    page = slow(club, phone)
    assert page.evaluate("window.call === undefined")
    club.library.set()
    until(page, "window.call?.published.length")
    assert page.evaluate("call.published[0]") == {"name": "talk", "buffer": False, "state": "live"}


def test_an_open_microphone_that_no_call_comes_for_is_closed_and_says_so(club, phone):
    page = slow(club, phone, clock=True)
    page.wait_for_timeout(100)
    page.clock.fast_forward(15_000)
    page.wait_for_selector("text=That did not work. Press again.")
    assert ended(page)


def test_a_microphone_closed_before_the_library_came_is_never_published(club, phone):
    page = slow(club, phone)
    live(page)
    press(page, "stop_talking")
    club.library.set()
    until(page, "window.call?.room")
    page.wait_for_timeout(150)
    assert page.evaluate("call.published") == []
    assert ended(page)


def test_while_the_phone_asks_the_page_says_what_to_press(room):
    room.evaluate("phone.answer = 'wait'")
    press(room, "talk")
    assert "Allow" not in words(room)
    room.wait_for_selector("text=Press “Allow”")
    room.evaluate("phone.decide()")
    room.wait_for_selector("button[data-press=stop_talking]")
    assert "Allow" not in words(room)


def test_an_answer_that_comes_too_late_opens_nothing(room, club):
    room.evaluate("phone.answer = 'wait'")
    press(room, "talk")
    room.wait_for_selector("text=Press “Allow”")
    club.move("reading")
    room.wait_for_selector("main.sheet")
    room.evaluate("phone.decide()")
    until(room, "phone.tracks.length")
    room.wait_for_timeout(50)
    assert ended(room)
    assert room.evaluate("call.published") == []


def test_a_no_leads_back_to_the_room_or_to_another_try(room):
    room.evaluate("phone.answer = 'no'")
    press(room, "talk")
    room.wait_for_selector("text=The microphone is off")
    live(room)
    press(room, "listen_only")
    room.wait_for_selector("main.gather")
    press(room, "talk")
    room.wait_for_selector(".badge")
    room.evaluate("phone.answer = 'yes'")
    live(room)
    press(room, "mic_again")
    room.wait_for_selector("button[data-press=stop_talking]")
    assert [one["tap"] for one in room.evaluate("phone.asked")] == [True, True, True]


def test_one_room_is_left_before_the_next_is_entered(room, club):
    until(room, "window.call?.room")
    club.move("reading")
    wait_for(room, lambda: len(club.said("pass")) == 2)
    until(room, "call.rooms.length === 2")
    assert room.evaluate("call.order") == ["in", "out", "in"]
    assert [message["room"] for message in club.said("pass")] == ["club", "own"]
    assert room.evaluate("call.rooms[0].options.publishDefaults.stopMicTrackOnMute") is True


def test_a_call_that_breaks_closes_the_microphone_and_comes_back(room):
    talk(room)
    room.evaluate("call.breaks()")
    assert ended(room)
    room.wait_for_selector("button[data-press=talk]")
    until(room, "call.rooms.length === 2")


# ---- the count


def test_one_press_starts_the_book_for_all_and_a_double_tap_does_not_stop_it(room, club):
    place = box(room, "start")
    at = place["x"] + place["width"] / 2, place["y"] + place["height"] / 2
    room.mouse.click(*at)
    room.mouse.click(*at)
    room.wait_for_selector("main.counting")
    assert room.locator("[role=timer]").inner_text() == "5"
    assert headline(room) == "You start the book"
    room.wait_for_timeout(100)
    assert club.said("wait") == [] and len(club.said("start")) == 1


def test_everybody_sees_who_started_it_and_the_numbers_go_down(room, club):
    club.tell_state(count={"by": 1, "left_ms": 2900})
    room.wait_for_selector("text=Rajesh starts the book")
    assert room.locator("[role=timer]").inner_text() == "3"
    until(room, "document.querySelector('[role=timer]').innerText === '2'")


def test_not_yet_takes_no_press_in_the_moment_it_appears_under_a_finger_and_then_stops_it_for_all(room, club):
    club.tell_state(count={"by": 1, "left_ms": 5000})
    room.wait_for_selector("main.counting")
    press(room, "wait")
    room.wait_for_timeout(100)
    assert club.said("wait") == []
    live(room)
    press(room, "wait")
    room.wait_for_selector("main.gather:not(.counting)")
    assert len(club.said("wait")) == 1


# ---- presses that do not work


def test_a_press_that_nobody_answers_says_so_and_moves_nothing(room, club):
    club.silent.add("start")
    before = box(room, "start"), box(room, "talk")
    press(room, "start")
    assert room.locator("button[data-press=start]").get_attribute("aria-busy") == "true"
    room.wait_for_selector("text=That did not work. Press again.")
    assert (box(room, "start"), box(room, "talk")) == before
    club.silent.clear()
    press(room, "start")
    room.wait_for_selector("main.counting")


def test_a_press_that_is_refused_says_so_at_once(room, club):
    club.refused.add("start")
    press(room, "start")
    room.wait_for_selector("text=That did not work. Press again.", timeout=1000)


# ---- in the middle of the book


def test_in_the_middle_of_the_book_and_then_goes_on_for_this_reader_alone(club, phone):
    club.be("en", "room", "Amma", line=FIRST + 3).people = [RAJESH]
    club.you["in_book"], club.may_discuss, club.over = True, True, "quiet"
    page = phone()
    page.wait_for_selector("text=It has gone quiet. The talk is over.")
    assert page.locator("button.main").get_attribute("data-press") == "go_on"
    assert page.locator("button[data-press=start]").count() == 0 and page.locator("button[data-press=discuss]").count() == 1
    live(page)
    press(page, "go_on")
    page.wait_for_selector("main.sheet")
    until(page, "!book().paused && book().currentTime >= 3")
    assert club.said("start") == []


def test_after_a_talk_whoever_is_not_in_the_book_can_start_it_and_no_press_stands_there_twice(club, phone):
    club.be("en", "room", "Amma").people = [RAJESH]
    club.may_discuss, club.over = True, "quiet"
    page = phone()
    page.wait_for_selector("text=It has gone quiet. The talk is over.")
    assert page.locator("button.main").get_attribute("data-press") == "start"
    presses = page.locator("button").evaluate_all("(all) => all.map((one) => one.dataset.press)")
    assert len(presses) == len(set(presses))


def test_the_name_of_whoever_started_the_book_stays_when_they_have_left_the_room(room, club):
    club.tell_state(count={"by": 1, "left_ms": 4900}, people=[])
    room.wait_for_selector("text=Rajesh starts the book")


def test_somebody_who_comes_while_the_room_is_open_is_seen_without_loading_anew(club, phone):
    club.be("en", "room", "Amma")
    page = phone()
    assert page.locator("button[data-press=talk]").count() == 0, "there is nobody to talk with"
    club.tell_state(people=[{**somebody(3, "<b>Nikhil</b>", 2), "language": "kn"}])
    wait_for(page, lambda: len(labels(page)) > 1)
    assert labels(page)[1] == "<b>Nikhil</b>, microphone off, Kannada"
    assert page.locator("button[data-press=talk]").count() == 1
