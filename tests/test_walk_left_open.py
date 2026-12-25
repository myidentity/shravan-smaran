"""Pages that are left open, or that do not leave: LiveKit's minutes are not used up by them, and the next press works as if nothing had been."""

import pytest

from server.live import Times
from server.settings import club_room, own_room
from tests.walk import answered, in_the_room, reading
from tests.walk import browser, walk  # noqa: F401

pytestmark = pytest.mark.browser
SOON = Times(count=2.0, rest=3.0, look_again=0.5)  # the server's six minutes, for pages whose own clock stands
GUEST = 2


def link_of(walk):  # noqa: F811
    return walk.link.rsplit("/", 1)[1]


def turn_the_clock(phone, minutes):
    phone.page.clock.fast_forward(minutes * 60_000)


def asks_and_is_answered(walk, guest):  # noqa: F811
    guest.tap("ask")
    guest.page.get_by_label(guest.words["label"]["svaram_hears"]).first.wait_for()
    check, writing = answered("It is under the mat.")
    sarvam = walk.sarvams[GUEST]
    sarvam.checks.append(check)
    sarvam.writings.append(writing)
    guest.wait_until(lambda: guest.ask_js("() => window.madeCall.rooms.size") == 1, why="in the call again")
    guest.ask_js("text => window.madeCall.say(text)", "Where is the key?")
    guest.sees("It is under the mat.", timeout=8000)


def test_a_paused_page_leaves_its_call_after_five_minutes_and_a_question_enters_again(walk):  # noqa: F811
    _, guest = reading(walk)
    room, call = own_room(link_of(walk), GUEST), walk.app.call
    guest.tap("pause")
    guest.wait_until(lambda: guest.place() == "paused", why="paused")
    assert "p-2" in call.people_in(room)
    guest.page.clock.install()
    turn_the_clock(guest, 6)
    guest.wait_until(lambda: "p-2" not in call.people_in(room), why="she has left the call")
    asks_and_is_answered(walk, guest)


@pytest.mark.parametrize("walk", [SOON], indirect=True)
def test_the_server_empties_the_room_of_a_paused_page_that_does_not_leave(walk):  # noqa: F811
    _, guest = reading(walk)
    room, call = own_room(link_of(walk), GUEST), walk.app.call
    guest.tap("pause")
    guest.wait_until(lambda: guest.place() == "paused", why="paused")
    assert len(call.people_in(room)) == 2
    guest.wait_until(lambda: call.people_in(room) == [], why="the room is empty at LiveKit")
    guest.page.wait_for_timeout(4000)  # the page tries to come back
    assert call.people_in(room) == []
    asks_and_is_answered(walk, guest)


@pytest.mark.parametrize("walk", [SOON], indirect=True)
def test_the_clubs_room_is_emptied_and_one_who_talks_is_heard_by_the_other(walk):  # noqa: F811
    raj, guest = in_the_room(walk)
    room, call = club_room(link_of(walk)), walk.app.call
    raj.wait_until(lambda: call.people_in(room) == ["p-1", "p-2"], why="both are in the call")
    raj.wait_until(lambda: call.people_in(room) == [], why="the room is empty at LiveKit")
    raj.page.wait_for_timeout(2500)
    assert call.people_in(room) == []
    raj.tap("talk")
    raj.wait_until(lambda: call.people_in(room) == ["p-1", "p-2"], why="his press brings both back")
    raj.wait_until(lambda: guest.page.get_by_label(guest.words["label"]["mic_on"].format(name="Rajesh")).count(), why="she sees his microphone")
    raj.ask_js("() => window.madeCall.say('are you there?')")
    guest.wait_until(lambda: guest.ask_js("() => window.madeCall.heard.map((one) => one.text)") == ["are you there?"], why="she hears him")
    raj.page.wait_for_timeout(4500)
    assert call.people_in(room) == ["p-1", "p-2"], "his open microphone holds the call"


def test_a_page_that_leaves_the_room_but_not_its_call_is_put_out(walk):  # noqa: F811
    raj, guest = in_the_room(walk)
    room, call = club_room(link_of(walk)), walk.app.call
    raj.wait_until(lambda: call.people_in(room) == ["p-1", "p-2"], why="both are in the call")
    guest.ask_js("() => window.madeCall.rooms.forEach((room) => { room.disconnect = async () => {}; })")
    guest.tap("leave")
    guest.wait_until(lambda: guest.place() == "door", why="at the door")
    raj.wait_until(lambda: call.people_in(room) == ["p-1"], why="nobody listens who is not in the room")
    raj.wait_until(lambda: not raj.page.get_by_label(raj.words["label"]["mic_off"].format(name=raj.words["guest"])).count(), why="nor is shown")
