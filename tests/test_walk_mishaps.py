"""What goes wrong on an evening: the server is stopped, a second page is opened, the phone says no, the microphone is closed early."""

import pytest

from tests.made_night import FIRST, LINES
from tests.walk import INVITER, answered, only_her_language
from tests.walk import browser, walk  # noqa: F401

pytestmark = pytest.mark.browser


def reading(walk, own="kn", link="en"):  # noqa: F811
    """The inviter in one language and a guest without a name in the other, both with the book."""
    raj, guest = walk.phone(own), walk.phone(link)
    raj.open(walk.own)
    raj.tap("language")
    raj.wait_until(lambda: raj.place() == "room", why="in the room")
    guest.open(walk.link)
    guest.tap("language")
    guest.tap("come_in")
    guest.page.get_by_label(guest.words["your_name"]).wait_for()
    guest.tap("come_in")
    guest.wait_until(lambda: guest.place() == "room", why="in the room without a name")
    raj.sees(raj.words["guest"])
    only_her_language(raj)
    guest.tap("start_story")
    raj.sees(raj.words["starting"].format(name=raj.words["guest"]))
    for phone in (raj, guest):
        phone.wait_until(lambda phone=phone: phone.place() == "reading" and phone.book()["playing"], why="the book is heard")
    return raj, guest


def marked(phone):
    return phone.ask_js("() => document.querySelector('[aria-current=\"true\"]')?.innerText.trim() ?? ''")


def test_a_server_that_is_stopped_in_the_middle_of_the_reading_finds_everybody_at_their_line(walk):  # noqa: F811
    raj, guest = reading(walk)
    guest.tap("pause")
    guest.wait_until(lambda: guest.place() == "paused", why="paused")
    stood_at = guest.state()["you"]["line"]
    walk.app.stop()
    raj.page.wait_for_timeout(1500)
    assert raj.book()["playing"], "his book reads on meanwhile"
    told = {phone: len(phone.told) for phone in (raj, guest)}
    walk.app.start()
    for phone in (raj, guest):
        phone.wait_until(lambda phone=phone: len(phone.told) > told[phone], why="the page has come back by itself")
    assert (guest.place(), guest.state()["you"]["line"]) == ("paused", stood_at)
    raj.wait_until(lambda: LINES["kn"][raj.state()["you"]["line"]] == marked(raj), why="the server learns the line he is at")
    assert raj.place() == "reading" and raj.state()["you"]["line"] > FIRST


def test_the_newer_of_two_pages_wins_and_the_older_shows_the_door_for_good(walk):  # noqa: F811
    raj, _ = reading(walk)
    older = raj.page
    newer = raj.context.new_page()
    newer.goto(walk.link)
    newer.get_by_role("button", name=raj.words["and_then"], exact=True).wait_for()  # paused: a new page has no sound yet
    older.get_by_role("button", name=raj.words["come_in"], exact=True).wait_for()
    told = len(raj.told)
    older.wait_for_timeout(2500)
    assert not raj.book()["playing"] and raj.open_microphones() == 0
    assert len(raj.told) == told, "it does not connect again by itself"


def test_when_the_phone_says_no_to_a_question_listening_is_enough(walk):  # noqa: F811
    _, guest = reading(walk)
    guest.ask_js("() => Object.assign(window.__phone, {refuse: true})")
    guest.tap("ask")
    guest.sees(guest.words["mic_is_off"])
    only_her_language(guest)
    line = guest.state()["you"]["line"]
    guest.tap("listening_enough")
    guest.wait_until(lambda: guest.place() == "reading" and guest.book()["playing"], why="the reading goes on")
    assert guest.book()["at"] >= line - FIRST - 0.1


def test_a_microphone_closed_after_the_question_still_gets_the_answer(walk):  # noqa: F811
    raj, guest = reading(walk)
    raj.tap("ask")
    raj.page.get_by_label(raj.words["label"]["svaram_hears"]).first.wait_for()
    raj.wait_until(lambda: raj.ask_js("() => window.madeCall.rooms.size") == 1, why="in his own room")
    check, writing = answered("ಚಾಪೆಯ ಕೆಳಗೆ ಇದೆ.")
    walk.sarvams[1].checks.append((1.5, check))
    walk.sarvams[1].writings.append(writing)
    raj.ask_js("text => window.madeCall.say(text)", "ಕೀಲಿ ಎಲ್ಲಿದೆ?")
    raj.sees("ಕೀಲಿ ಎಲ್ಲಿದೆ?")
    raj.tap("done")
    raj.tap("label.turn_mic_off")
    raj.wait_until(lambda: raj.open_microphones() == 0, why="closed")
    raj.sees("ಚಾಪೆಯ ಕೆಳಗೆ ಇದೆ.", timeout=6000)
    only_her_language(raj)
    svaram = next(iter(room for room in walk.app.call.svarams.values() if room.person == 1))
    raj.wait_until(lambda: "ಇದೆ." in svaram.voice._loudspeaker.text, why="Svaram says it to the end")
    assert INVITER in "".join(guest.told) and not any("ಚಾಪೆ" in text for text in guest.told)
