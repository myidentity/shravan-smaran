"""Every screen of the app, and how a page is brought to it. The tests go through all of them; so do the pictures.

    PICTURES=1 python -m tests.page_screens <folder> [a part of a name ...]
"""

import sys
import tempfile
from pathlib import Path

from tests.page_browser import settle
from tests.page_server import FIRST, StandInServer, a_night, somebody

HOUR = {"text": "8:30", "left_ms": 3_000_000}
SHE, LINE = "Amma", FIRST + 8
HE, HE_READS = somebody(1, "Rajesh", 0, inviter=True), somebody(1, "Rajesh", 0, "reading", LINE + 4, True)
MORE = somebody(5, "Meera", 4), somebody(6, "Ravi", 5)
NIKHIL, FARIDA = somebody(3, "Nikhil", 2), somebody(4, "", 3)

LINES = {
    "en": {LINE - 1: "I love her!", LINE: "From childhood everybody had been fond of her.", LINE + 1: "Bayo!"},
    "kn": {LINE - 1: "ಆವಡಿ!", LINE: "ಬಾಲ್ಯದಿಂದಲೂ ಅವಳು ಎಲ್ಲರಿಗೂ ಇಷ್ಟವಾಗುತ್ತಿದ್ದಳು.", LINE + 1: "ಬಯೋ !"},
}
LONG_LINE = {
    "en": "But we feel no shame in reading bad books, watching bad films, taking snuff, smoking beedis and cigarettes, "
    "chewing betel nut, or indulging in luxuries.",
    "kn": "ಆದರೆ ಕೆಟ್ಟ ಪುಸ್ತಕಗಳನ್ನು ಓದುವುದು, ಕೆಟ್ಟ ಸಿನಿಮಾಗಳನ್ನು ನೋಡುವುದು, ತಂಬಾಕು ಎಳೆಯುವುದು, ಬೀಡಿ-ಸಿಗರೇಟು ಸೇದುವುದು, "
    "ಸುಪಾರಿ ಜಗಿಯುವುದು, ಐಷಾರಾಮದಲ್ಲಿ ತೊಡಗುವುದು ಮಾಡಲು ನಮಗೆ ನಾಚಿಕೆಯಾಗುವುದಿಲ್ಲ.",
}
QUESTION = {"en": "What does Bayo mean?", "kn": "ಬಯೋ ಅಂದರೆ ಏನು?"}
ANSWER = {
    "en": "Bayo is a fond name for a girl. In Shyam’s mother’s house everybody called her that when she was small.",
    "kn": "ಬಯೋ ಎಂದರೆ ಹುಡುಗಿಯನ್ನು ಪ್ರೀತಿಯಿಂದ ಕರೆಯುವ ಹೆಸರು. ಶ್ಯಾಮನ ತಾಯಿ ಚಿಕ್ಕವಳಿದ್ದಾಗ ಮನೆಯವರೆಲ್ಲ ಅವಳನ್ನು ಹಾಗೆ ಕರೆಯುತ್ತಿದ್ದರು.",
}


def screens_night(long=False):
    """Twenty-six minutes on the screens; the sound itself stands still long enough for a picture."""
    texts = {code: {**LINES[code], **({LINE: LONG_LINE[code]} if long else {})} for code in LINES}
    night = a_night(lines=30, seconds_a_line=12.0, texts=texts, seconds=26 * 60)
    return night


def _tap(page, name):
    page.locator(f'button[data-press="{name}"]').first.click()


# Each takes the club and the language, says how things stand, and gives back what is left to do on the page.


def which_language(club, code):
    club.you = None


def door(club, code):
    club.be(code)
    club.people = [HE]


def door_nobody_here(club, code):
    club.be(code)


def door_of_the_inviter(club, code):
    club.be(code, inviter=True, name="Rajesh")
    club.people = [NIKHIL]


def her_name(club, code):
    club.be(code)

    def go(page):
        _tap(page, "come_in")
        page.fill("#name", SHE)

    return go


def _in_the_room(club, code, *people):
    club.be(code, "room", SHE)
    club.people = list(people)


def room(club, code):
    _in_the_room(club, code, HE)
    return lambda page: _he_speaks(page)


def _he_speaks(page):
    page.wait_for_function("window.call?.room")
    page.evaluate("call.join('p-1', true); call.speak('p-1')")


def room_nobody_here(club, code):
    _in_the_room(club, code)


def room_alone_without_an_hour(club, code):
    _in_the_room(club, code)
    club.hour = None


def room_of_the_inviter_alone(club, code):
    club.be(code, "room", "Rajesh", inviter=True)


def room_of_four(club, code):
    _in_the_room(club, code, HE, NIKHIL, FARIDA)


def room_of_six(club, code):
    _in_the_room(club, code, HE, NIKHIL, FARIDA, *MORE)


def starting_with_six(club, code):
    room_of_six(club, code)
    club.count = {"by": 1, "left_ms": 3900}


def talked_enough(club, code):
    room(club, code)
    club.enough = True


def paused_talked_enough(club, code):
    paused(club, code)
    club.enough = True


def club_is_full(club, code):
    club.you = None
    club.refused.add("language")
    club.before_sorry = {"t": "full"}
    return lambda page: page.locator(f'button[data-value="{code}"]').click()


def he_hears_her(club, code):
    _in_the_room(club, code, HE)

    def go(page):
        _he_speaks(page)
        _tap(page, "talk")
        page.wait_for_selector("button[data-press=stop_talking]")
        page.wait_for_function("call.published.length")

    return go


def phone_asks(club, code):
    _in_the_room(club, code, HE)

    def go(page):
        page.evaluate("phone.answer = 'wait'")
        _tap(page, "talk")
        page.wait_for_selector(".finger")

    return go


def phone_said_no(club, code):
    _in_the_room(club, code, HE)

    def go(page):
        page.evaluate("phone.answer = 'no'")
        _tap(page, "talk")
        page.wait_for_selector(".phone-no")

    return go


def starting(club, code):
    _in_the_room(club, code, HE, NIKHIL)
    club.count = {"by": 1, "left_ms": 3900}


def starting_herself(club, code):
    _in_the_room(club, code)
    club.count = {"by": 2, "left_ms": 3900}


def paused(club, code):
    club.be(code, "paused", SHE, line=LINE)
    club.people = [HE_READS]


def reading(club, code):
    paused(club, code)

    def go(page):
        _tap(page, "go_on")
        page.wait_for_selector("button[data-press=pause]")

    return go


def reading_a_long_line(club, code):
    club.read(screens_night(long=True))
    return reading(club, code)


def held_back(club, code):
    paused(club, code)

    def go(page):
        page.evaluate("() => { HTMLMediaElement.prototype.play = () => Promise.reject(new DOMException('', 'NotAllowedError')) }")
        club.move("reading")
        page.wait_for_selector("button[data-press=listen]")

    return go


def _asking(club, code, *messages):
    paused(club, code)

    def go(page):
        page.wait_for_function("window.call?.room")
        page.evaluate("call.join('svaram')")
        _tap(page, "ask")
        page.wait_for_function("call.published.length")
        for message in messages:
            page.evaluate("(message) => call.svaram(message)", {"ask": club.you["ask"], "q": 7, **message})

    return go


def she_asks(club, code):
    return _asking(club, code, {"t": "heard", "text": QUESTION[code]})


def nothing_heard(club, code):
    return _asking(club, code, {"t": "nothing"})


def thinking(club, code):
    return _asking(club, code, {"t": "thinking", "text": QUESTION[code]})


def no_answer_yet(club, code):
    ask = _asking(club, code, {"t": "thinking", "text": QUESTION[code]})

    def go(page):
        ask(page)
        page.evaluate("(() => { const now = Date.now; Date.now = () => now() + 11000; })()")
        page.wait_for_selector("button[data-press=retry]")

    return go


def answer(club, code):
    return _asking(club, code, {"t": "thinking", "text": QUESTION[code]}, {"t": "answer", "text": ANSWER[code], "kind": "answer"})


def answer_microphone_off(club, code):
    ask = answer(club, code)

    def go(page):
        ask(page)
        page.wait_for_timeout(850)
        _tap(page, "mic_off")
        page.wait_for_selector(".answer")
        page.wait_for_selector("button[data-press=ask]")

    return go


def asking_a_long_line(club, code):
    club.read(screens_night(long=True))
    return she_asks(club, code)


SCREENS = {
    one.__name__: one
    for one in (
        which_language, door, door_nobody_here, door_of_the_inviter, her_name, room, room_nobody_here,
        room_alone_without_an_hour, room_of_the_inviter_alone, room_of_four, room_of_six, talked_enough, club_is_full, he_hears_her,
        phone_asks, phone_said_no, starting, starting_with_six, starting_herself, reading, reading_a_long_line, held_back,
        paused, paused_talked_enough, she_asks, nothing_heard, thinking, no_answer_yet, answer, answer_microphone_off, asking_a_long_line,
    )
}  # fmt: skip


def bring(name, club, code, open_page, **how):
    """Opens a page and brings it to the screen."""
    club.read(screens_night())
    club.hour = dict(HOUR)
    go = SCREENS[name](club, code)
    page = open_page(locale={"en": "en-IN", "kn": "kn-IN"}[code], **how)
    if go:
        go(page)
    settle(page)
    return page


def pictures(folder, wanted):
    from tests import page_browser as phones

    folder.mkdir(parents=True, exist_ok=True)
    make = phones.browser.__wrapped__()
    browser = next(make)
    for name in SCREENS:
        if wanted and not any(part in name for part in wanted):
            continue
        for code in ("en", "kn"):
            for size in (phones.PHONE, phones.LOW, phones.SMALL):
                for look in ("light", "dark"):
                    if size == phones.SMALL and look == "dark":
                        continue
                    with tempfile.TemporaryDirectory() as held:
                        club = StandInServer(Path(held))
                        opened = phones.phone.__wrapped__(browser, club)
                        page = bring(name, club, code, next(opened), size=size, look=look)
                        page.screenshot(path=folder / f"{name}-{code}-{size[0]}x{size[1]}-{look}.png")
                        page.context.close()
                        club.stop()
    next(make, None)


if __name__ == "__main__":
    pictures(Path(sys.argv[1]), sys.argv[2:])
