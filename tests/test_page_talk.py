"""Talking in the club's room: the microphone opens in her own tap, waits for the call, and is truly closed after."""

import pytest

from tests.page_browser import box, browser, club, live, phone, press, until, wait_for  # noqa: F401
from tests.page_server import somebody

pytestmark = pytest.mark.browser
RAJESH = somebody(1, "Rajesh", 0, inviter=True)


@pytest.fixture
def room(club, phone):
    """The page of somebody who is in the room, together with the inviter."""
    club.be("en", "room", "Amma").people = [RAJESH]
    page = phone()
    page.wait_for_selector(".room")
    return page


def ended(page):
    return page.evaluate("phone.tracks.length > 0 && phone.tracks.every((track) => track.readyState === 'ended')")


def talk(page):
    press(page, "talk")
    page.wait_for_selector("button[data-press=stop_talking]")
    until(page, "call.published.length")


def test_the_microphone_is_asked_for_in_the_tap_itself(room):
    talk(room)
    asked = room.evaluate("phone.asked")
    assert [one["tap"] for one in asked] == [True]
    assert asked[0]["wanted"]["audio"] == {"echoCancellation": True, "noiseSuppression": True, "autoGainControl": True}


def test_who_can_be_heard_is_read_from_the_call(room):
    until(room, "window.call?.room")
    tile = room.locator(".person").first
    assert tile.get_attribute("aria-label") == "Rajesh, microphone off"
    room.evaluate("call.join('p-1', true)")
    assert tile.get_attribute("aria-label") == "Rajesh, microphone on"
    room.evaluate("call.speak('p-1')")
    assert tile.get_attribute("aria-label") == "Rajesh is speaking"
    talk(room)
    assert room.locator(".person").last.get_attribute("aria-label") == "Rajesh hears you"


def test_stop_closes_the_browsers_own_track(room):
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
    room.wait_for_selector(".door")


def test_the_open_microphone_waits_for_a_library_that_is_slow(club, phone):
    club.library.clear()
    club.be("en", "room", "Amma")
    page = phone()
    press(page, "talk")
    page.wait_for_selector("button[data-press=stop_talking]")
    assert page.evaluate("window.call === undefined")
    club.library.set()
    until(page, "window.call?.published.length")
    assert page.evaluate("call.published[0]") == {"name": "talk", "buffer": False, "state": "live"}


def test_an_open_microphone_that_no_call_comes_for_is_closed_and_says_so(club, phone):
    club.library.clear()
    club.be("en", "room", "Amma")
    page = phone(clock=True)
    press(page, "talk")
    page.wait_for_selector("button[data-press=stop_talking]")
    page.wait_for_timeout(100)
    page.clock.fast_forward(15_000)
    page.wait_for_selector("text=That did not work. Press again.")
    assert ended(page)


def test_a_microphone_closed_before_the_library_came_is_never_published(club, phone):
    club.library.clear()
    club.be("en", "room", "Amma")
    page = phone()
    press(page, "talk")
    page.wait_for_selector("button[data-press=stop_talking]")
    live(page)
    press(page, "stop_talking")
    club.library.set()
    until(page, "window.call?.room")
    page.wait_for_timeout(150)
    assert page.evaluate("call.published") == []
    assert ended(page)


def test_while_the_phone_asks_its_answer_is_pointed_at(room):
    room.evaluate("phone.answer = 'wait'")
    press(room, "talk")
    assert room.locator(".finger").count() == 0
    room.wait_for_selector(".finger")
    room.evaluate("phone.decide()")
    room.wait_for_selector("button[data-press=stop_talking]")


def test_an_answer_that_comes_too_late_opens_nothing(room, club):
    room.evaluate("phone.answer = 'wait'")
    press(room, "talk")
    room.wait_for_selector(".finger")
    club.move("reading")
    room.wait_for_selector(".reading")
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
    room.wait_for_selector(".room")
    press(room, "talk")
    room.wait_for_selector(".phone-no")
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


def test_the_story_starts_and_a_double_tap_does_not_stop_it(room, club):
    place = box(room, "start")
    at = place["x"] + place["width"] / 2, place["y"] + place["height"] / 2
    room.mouse.click(*at)
    room.mouse.click(*at)
    room.wait_for_selector(".count")
    assert room.locator("strong[role=timer]").inner_text() == "5"
    assert "You are starting the story" in room.locator("h1").inner_text()
    room.wait_for_timeout(100)
    assert club.said("wait") == [] and len(club.said("start")) == 1


def test_wait_takes_no_press_in_the_moment_it_appears_under_her_finger(room, club):
    club.tell_state(count={"by": 1, "left_ms": 5000})
    room.wait_for_selector(".count")
    press(room, "wait")
    room.wait_for_timeout(100)
    assert club.said("wait") == []
    live(room)
    press(room, "wait")
    room.wait_for_selector(".room")


def test_a_press_that_nobody_answers_says_so_and_moves_nothing(room, club):
    club.silent.add("start")
    before = box(room, "start"), box(room, "talk")
    press(room, "start")
    assert room.locator("button[data-press=start]").get_attribute("aria-busy") == "true"
    room.wait_for_selector("text=That did not work. Press again.")
    assert (box(room, "start"), box(room, "talk")) == before
    club.silent.clear()
    press(room, "start")
    room.wait_for_selector(".count")


def test_a_press_that_is_refused_says_so_at_once(room, club):
    club.refused.add("start")
    press(room, "start")
    room.wait_for_selector("text=That did not work. Press again.", timeout=1000)


def test_a_call_that_breaks_closes_the_microphone_and_comes_back(room):
    talk(room)
    room.evaluate("call.breaks()")
    assert ended(room)
    room.wait_for_selector("button[data-press=talk]")
    until(room, "call.rooms.length === 2")


def labels(page):
    return page.locator(".person").evaluate_all("(all) => all.map((one) => one.getAttribute('aria-label'))")


def test_somebody_who_is_in_the_call_is_shown_although_the_state_does_not_name_them(room, club):
    until(room, "window.call?.room")
    nikhil = somebody(3, "Nikhil", 2)
    club.tell_state(people=[RAJESH, nikhil])
    room.evaluate("call.join('p-3', true)")
    club.tell_state(people=[RAJESH])
    assert labels(room) == ["Rajesh, microphone off", "Nikhil, microphone on", "Your microphone is off"]
    room.evaluate("call.speak('p-3')")
    assert labels(room)[1] == "Nikhil is speaking"
    club.tell_state(people=[RAJESH, {**nikhil, "place": "reading"}])
    assert labels(room)[1] == "Nikhil is speaking"


def test_somebody_in_the_call_whom_this_page_has_never_seen_is_a_guest(club, phone):
    club.be("en", "room", "Rajesh", inviter=True)
    page = phone()
    until(page, "window.call?.room")
    assert labels(page) == ["An empty place", "Your microphone is off"]
    page.evaluate("call.join('p-9')")
    assert labels(page) == ["Guest, microphone off", "Your microphone is off"]
    talk(page)
    assert labels(page)[1] == "Guest hears you"


def test_svaram_is_nobody_of_the_room(club, phone):
    """She comes back to the room, and the way out of her own call takes long."""
    club.be("en", "paused", "Amma")
    page = phone()
    until(page, "window.call?.room")
    page.evaluate("() => { call.join('agent-svaram', true); call.room.disconnect = () => new Promise(() => {}) }")
    club.move("room")
    page.wait_for_selector(".room")
    assert labels(page) == ["Rajesh has not come yet", "Your microphone is off"]


CROWD = [RAJESH, *(somebody(k, name, k - 1) for k, name in enumerate(("Nikhil", "Farida", "Meera", "Ravi"), 3))]


def test_four_are_shown_as_they_are(room, club):
    club.tell_state(people=CROWD[:3])
    assert [one.split(",")[0] for one in labels(room)] == ["Rajesh", "Nikhil", "Farida", "Your microphone is off"]


def test_of_more_than_four_the_last_tile_counts_the_others_and_names_them(room, club):
    club.tell_state(people=CROWD[:4])
    assert labels(room) == ["Rajesh, microphone off", "Nikhil, microphone off", "Your microphone is off", "Farida, Meera"]
    assert room.locator(".person").last.inner_text().strip() == "+2"
    club.tell_state(people=CROWD)
    assert room.locator(".person").last.inner_text().strip() == "+3"
    assert labels(room)[-1] == "Farida, Meera, Ravi"


def test_whoever_speaks_comes_to_the_front_and_whoever_is_seen_stays(room, club):
    club.tell_state(people=CROWD)
    until(room, "window.call?.room")
    for one in CROWD:
        room.evaluate("(who) => call.join(who, true)", f"p-{one['id']}")

    def seen():
        return [one.split(",")[0].split(" is ")[0] for one in labels(room)[:2]]

    for who, there in (("p-6", ["Ravi", "Rajesh"]), ("p-5", ["Meera", "Ravi"]), ("p-6", ["Meera", "Ravi"]), ("p-1", ["Rajesh", "Meera"])):
        room.evaluate("(who) => call.speak(who)", who)
        assert seen() == there
    assert labels(room)[0] == "Rajesh is speaking" and labels(room)[-1] == "Nikhil, Farida, Ravi"


def test_who_invites_is_not_missed_where_there_is_no_place_for_a_gap(room, club):
    club.tell_state(people=CROWD[1:4])
    assert [one.split(",")[0] for one in labels(room)] == ["Nikhil", "Farida", "Meera", "Your microphone is off"]


def test_the_count_shows_that_more_are_coming_along(room, club):
    club.tell_state(people=CROWD, count={"by": 1, "left_ms": 5000})
    assert [one.split() for one in room.locator(".row li").all_inner_texts()] == [["R", "Rajesh"], ["N", "Nikhil"], ["A", "You"], ["+3"]]
