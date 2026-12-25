"""One evening on two phones, from the command that makes the club to a second start, without one reload."""

import pytest

from tests.made_night import FIRST, LAST, LINES
from tests.walk import GUEST, INVITER, answered, only_her_language
from tests.walk import browser, walk  # noqa: F401

pytestmark = pytest.mark.browser
SECRET = "zibbledorf"


def test_a_whole_evening(walk):  # noqa: F811
    raj, amma = walk.phone("en"), walk.phone("kn", library_held=True)
    both = (raj, amma)
    the_way_in(walk, raj, amma)
    they_talk(raj, amma)
    the_story_starts(raj, amma)
    she_pauses(amma)
    he_asks(walk, raj, amma)
    she_asks(walk, amma, raj)
    the_last_line_and_a_second_start(both)
    out_and_in_again(raj)
    nothing_private_has_travelled(walk, raj, amma)


def the_way_in(walk, raj, amma):  # noqa: F811
    raj.open(walk.own)
    assert "#" not in raj.page.url, "the inviter's secret does not stay in the address bar"
    raj.tap("language")
    raj.wait_until(lambda: raj.place() == "room", why="the inviter goes from the language to the room")
    raj.sees(raj.words["start_story"])
    only_her_language(raj)
    amma.open(walk.link)
    amma.tap("language")
    amma.sees(amma.words["invited"].format(name=INVITER))
    only_her_language(amma)
    amma.tap("come_in")
    amma.page.get_by_label(amma.words["your_name"]).fill(GUEST)
    only_her_language(amma)
    amma.tap("come_in")
    amma.wait_until(lambda: amma.place() == "room", why="the guest is in the room")
    raj.sees(GUEST)
    only_her_language(amma)


def they_talk(raj, amma):
    """The phone asks and she says no, then yes; the call's library comes only after that, and she is still heard."""
    amma.ask_js("() => Object.assign(window.__phone, {held: true, refuse: true})")
    amma.tap("talk")
    assert amma.ask_js("() => window.__phone.asked.at(-1).inTap")
    amma.sees("Allow")
    only_her_language(amma)
    amma.ask_js("() => window.__phone.release()")
    amma.sees(amma.words["mic_is_off"])
    only_her_language(amma)
    amma.ask_js("() => Object.assign(window.__phone, {held: false, refuse: false})")
    amma.tap("again")
    amma.button("stop").wait_for()
    assert not raj.page.get_by_label(raj.words["label"]["mic_on"].format(name=GUEST)).count()
    amma.ask_js("() => window.madeCall.bring()")
    raj.wait_until(lambda: raj.page.get_by_label(raj.words["label"]["mic_on"].format(name=GUEST)).count(), why="he sees her microphone")
    amma.ask_js("() => window.madeCall.say('namaskara')")
    raj.wait_until(lambda: raj.page.get_by_label(raj.words["label"]["speaking"].format(name=GUEST)).count(), why="he sees her speak")
    assert raj.ask_js("() => window.madeCall.heard.map((one) => one.text)") == ["namaskara"]
    assert amma.open_microphones() == 1


def the_story_starts(raj, amma):
    raj.tap("start_story")
    raj.sees(raj.words["starting_you"])
    amma.sees(amma.words["starting"].format(name=INVITER))
    only_her_language(raj)
    only_her_language(amma)
    for phone in (raj, amma):
        phone.wait_until(lambda phone=phone: (phone.book() or {}).get("playing"), why="the book is heard, on another's press too")
        assert phone.book()["src"] == f"/sound/{phone.language}.m4a"
        assert phone.open_microphones() == 0, "the move has closed every microphone"
        only_her_language(phone)
    seen = marked(amma)
    amma.wait_until(lambda: marked(amma) != seen, why="the mark moves on")
    amma.wait_until(lambda: line_of(amma, INVITER) > FIRST, why="his place moves on her page")


def marked(phone):
    return phone.ask_js("() => document.querySelector('[aria-current=\"true\"]')?.innerText.trim() ?? ''")


def line_of(phone, name):
    return next((person["line"] for person in phone.state()["people"] if person["name"] == name), 0)


def she_pauses(amma):
    amma.tap("pause")
    amma.wait_until(lambda: amma.place() == "paused", why="paused")
    silence = amma.ask_js("() => window.__phone.silenced.at(-1).at - window.__phone.taps.at(-1).at")
    assert silence < 100
    only_her_language(amma)
    line = amma.state()["you"]["line"]
    assert marked(amma) == LINES["kn"][line]
    amma.tap("and_then")
    amma.wait_until(lambda: amma.place() == "reading" and amma.book()["playing"], why="it goes on")
    assert line - FIRST - 0.1 <= amma.book()["at"] <= line - FIRST + 1.5, "from the beginning of the line it stopped in"
    amma.tap("pause")  # her book waits here while he asks


def ask(walk, phone, person, text, check, writing):  # noqa: F811
    sarvam = walk.sarvams[person]
    sarvam.checks.append(check)
    sarvam.writings.append(writing)
    assert phone.ask_js("text => window.madeCall.say(text)", text) == 1


def he_asks(walk, raj, amma):  # noqa: F811
    raj.tap("ask")
    raj.page.get_by_label(raj.words["label"]["svaram_hears"]).first.wait_for()
    raj.wait_until(lambda: raj.ask_js("() => window.madeCall.rooms.size") == 1, why="he is in his own room")
    amma.wait_until(lambda: place_of(amma, INVITER) == "paused", why="she sees that he has paused, and no more")
    line = raj.state()["you"]["line"]
    ask(walk, raj, 1, f"What is a {SECRET}?", *answered(f"A {SECRET} is a brass key."))
    raj.sees(f"What is a {SECRET}?")
    raj.sees(f"A {SECRET} is a brass key.", timeout=9000)
    only_her_language(raj)
    assert raj.open_microphones() == 1, "it stays open for a further question"
    raj.page.wait_for_timeout(2600)  # until Svaram has finished
    ask(walk, raj, 1, "Does the well run dry?", *answered("It never does.", later=0.9, told=0.5))
    raj.tap("done")
    raj.sees(raj.words["svaram"]["held"], timeout=9000)
    assert raj.state()["you"]["line"] == line
    raj.tap("and_then")
    raj.wait_until(lambda: raj.place() == "reading" and raj.book()["playing"], why="his book goes on")
    assert raj.open_microphones() == 0


def place_of(phone, name):
    return next((person["place"] for person in phone.state()["people"] if person["name"] == name), None)


def she_asks(walk, amma, raj):  # noqa: F811
    """From the paused book."""
    amma.tap("ask")
    amma.page.get_by_label(amma.words["label"]["svaram_hears"]).first.wait_for()
    amma.wait_until(lambda: amma.ask_js("() => window.madeCall.rooms.size") == 1, why="she is in her own room")
    ask(walk, amma, 2, "ಕೀಲಿ ಎಲ್ಲಿದೆ?", *answered("ಚಾಪೆಯ ಕೆಳಗೆ ಇದೆ."))
    amma.tap("done")
    amma.sees("ಚಾಪೆಯ ಕೆಳಗೆ ಇದೆ.", timeout=9000)
    only_her_language(amma)
    amma.tap("and_then")
    amma.wait_until(lambda: amma.place() == "reading" and amma.book()["playing"], why="her book goes on")


def the_last_line_and_a_second_start(both):
    for phone in both:
        phone.wait_until(lambda phone=phone: phone.place() == "ended", 20, "after the last line, the night's end")
        phone.sees(phone.words["night_ended"])
        only_her_language(phone)
    for phone in both:
        phone.tap("talk")
        phone.wait_until(lambda phone=phone: phone.place() == "room", why="from there into the room")
        assert phone.state()["you"]["line"] == FIRST and phone.open_microphones() == 0
        only_her_language(phone)
    raj, amma = both
    raj.wait_until(lambda: place_of(raj, GUEST) == "room", why="both are in the room again")
    amma.tap("start_story")
    raj.sees(raj.words["starting"].format(name=GUEST))
    for phone in both:
        phone.wait_until(lambda phone=phone: phone.place() == "reading" and phone.book()["playing"], why="a second time")
        assert phone.book()["at"] < 2, "from the first line"


def out_and_in_again(raj):
    raj.tap("leave")
    raj.wait_until(lambda: raj.place() == "door", why="at the door")
    raj.wait_until(lambda: raj.ask_js("() => window.madeCall.rooms.size") == 0, why="the call is closed")
    assert not raj.book()["playing"]
    raj.tap("come_in")
    raj.wait_until(lambda: raj.place() == "room", why="a known person goes straight to the room")


def nothing_private_has_travelled(walk, raj, amma):  # noqa: F811
    """The made-up word: in no log, in nothing her page was ever sent, in nothing a model was given about her."""
    assert any(SECRET in text for _, who, text in walk.app.call.sent if who == "p-1"), "his own page has it"
    assert not any(SECRET in text for _, who, text in walk.app.call.sent if who != "p-1")
    assert not any(SECRET in text for text in amma.told + raj.told + raj.sent), "the server's road carries no words"
    assert not any(SECRET in line for line in walk.log.lines)
    assert SECRET in walk.sarvams[1].everything_asked and SECRET not in walk.sarvams[2].everything_asked
    lines_after_his = [LINES["en"][LAST]]
    assert not any(line in walk.sarvams[1].everything_asked for line in lines_after_his), "no line after his"
