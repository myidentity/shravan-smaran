"""Every screen of a club's evening but the talk, and how a page is brought to it. The tests go through all of them; so do the pictures.

    PICTURES=1 python -m tests.page_together_screens <folder> [a part of a name, or =name ...]
"""

import sys
import tempfile
from pathlib import Path

from tests.page_alone_screens import AHEAD, ALOUD, ALOUD_ANSWER, HELD, LINE, a_book
from tests.page_browser import settle
from tests.page_cards_server import NIGHT
from tests.page_hindi import OF_PICTURES
from tests.page_server import FIRST, a_night
from tests.page_together_browser import TogetherServer, friend, friends
from tests.phone import words_in

CLUB = {"en": "Sunday readers", "kn": "ಭಾನುವಾರದ ಓದುಗರು", "hi": "रविवार के पाठक"}
YOU = "Amma"
LONG_NAME = "Venkatalakshmi Subramaniam Iyengar"
LONGEST_CLUB = {"en": "The Sunday morning readers of our street", "kn": "ನಮ್ಮ ಬೀದಿಯ ಭಾನುವಾರ ಬೆಳಗಿನ ಓದುಗರ ಬಳಗ", "hi": "हमारी गली के रविवार सुबह वाले पाठक"}
TALK = {"number": 8812734551, "line": LINE, "by": 1, "open_ms": 0, "invited_ms": 30_000}
FIVE = [(0, 2), (2, 2), (3, -3), (4, 12), (5, 0)]


def _tap(page, name):
    button = page.locator(f'button[data-press="{name}"]').first
    button.wait_for()
    page.wait_for_timeout(850)
    button.click()


# Each takes the club and the language, says how things stand, and gives back what is left to do on the page.

# ---- the way in


def door(club, code):
    club.you = None
    club.people = friends(1)


def door_nobody_here(club, code):
    club.you = None
    club.hour = {"meeting": False, "days": 0, "weekday": 4, "of_day": 20, "minute": 30, "left_ms": 5_400_000}


def door_with_a_name(club, code):
    door(club, code)
    return lambda page: page.fill("#name", YOU)


def door_typing(club, code):
    door(club, code)
    return lambda page: (page.locator("#name").focus(), page.evaluate(
        "() => { const high = innerHeight - (innerHeight > 740 ? 300 : 270);"
        " Object.defineProperty(visualViewport, 'height', { get: () => high }); visualViewport.dispatchEvent(new Event('resize')); }"
    ), page.fill("#name", YOU))  # fmt: skip


def door_of_the_inviter(club, code):
    club.you, club.secret = None, "only-his"
    club.people = [friend(2)]


def door_long_names(club, code):
    club.you, club.name = None, LONGEST_CLUB[code]
    club.inviter = {**club.inviter, "name": LONG_NAME}
    club.people = [friend(0, name=LONG_NAME)]
    club.hour = {"meeting": False, "days": 0, "weekday": 4, "of_day": 20, "minute": 30, "left_ms": 5_400_000}
    return lambda page: page.fill("#name", LONG_NAME)


def door_of_guests(club, code):
    door(club, code)
    club.inviter = {**club.inviter, "name": ""}


def door_that_does_not_open(club, code):
    door(club, code)
    club.refused.add("be")
    return lambda page: (_tap(page, "be"), page.wait_for_selector(".notice:not(:empty)"))


def club_is_full(club, code):
    club.you = None
    club.whys["be"] = "full"
    return lambda page: (_tap(page, "be"), page.wait_for_selector(".full"))


def no_such_club(club, code):
    club.say_first = {"t": "no_club"}


# ---- who is here


def _here(club, code, *others, **more):
    club.be(code, "room", YOU, **more).people = list(others)


def here_alone(club, code):
    _here(club, code)


def here_two(club, code):
    _here(club, code, *friends(1))


def here_three(club, code):
    _here(club, code, *friends(2))


def here_four(club, code):
    _here(club, code, *friends(3))
    club.all_here = True


def here_five(club, code):
    _here(club, code, *friends(4))


def here_eight(club, code):
    _here(club, code, *friends(7))


def here_twelve(club, code):
    _here(club, code, *friends(11))
    club.all_here = True


def here_four_who_talk(club, code):
    here_four(club, code)

    def go(page):
        page.wait_for_function("window.call?.room")
        page.evaluate("call.join('p-1', true); call.join('p-3', true); call.speak('p-1', 'p-3')")
        _tap(page, "talk")
        page.wait_for_selector('button[data-press="stop_talking"]')

    return go


def here_twelve_who_talk(club, code):
    here_twelve(club, code)

    def go(page):
        page.wait_for_function("window.call?.room")
        page.evaluate("call.join('p-1', true); call.join('p-7', true); call.speak('p-1', 'p-7')")

    return go


def here_long_names_and_guests(club, code):
    _here(club, code, friend(0, name=LONG_NAME), friend(2, name=""), friend(3, name=LONG_NAME))
    club.name = LONGEST_CLUB[code]


def here_when_asked(club, code):
    here_two(club, code)
    club.speaks_up = False


def here_in_the_middle_of_the_book(club, code):
    _here(club, code, *friends(1), line=LINE)
    club.you["in_book"], club.may_discuss = True, True


def here_after_a_talk(club, code):
    here_in_the_middle_of_the_book(club, code)
    club.over, club.people = "one_left", []


def here_talked_enough(club, code):
    here_four(club, code)
    club.enough = True


def here_phone_asks(club, code):
    here_two(club, code)
    return lambda page: (page.evaluate("phone.answer = 'wait'"), _tap(page, "talk"), page.wait_for_timeout(500))


def here_no_microphone(club, code):
    here_two(club, code)
    return lambda page: (page.evaluate("phone.answer = 'no'"), _tap(page, "talk"), page.wait_for_selector(".badge"))


def here_no_connection(club, code):
    here_four(club, code)
    return lambda page: _dark(club, page)


def _dark(club, page):
    club.drop(stay_away=True)
    page.wait_for_timeout(300)  # what was on its way has come
    page.evaluate("() => { const now = Date.now; Date.now = () => now() + 26000; }")
    page.wait_for_selector(".seeking")


def counting_alone(club, code):  # whoever is the first in the room need not wait for anybody
    here_alone(club, code)
    club.count = {"by": 2, "left_ms": 2900}


def counting_two(club, code):
    here_two(club, code)
    club.count = {"by": 1, "left_ms": 2900}


def counting_four(club, code):
    here_four(club, code)
    club.count = {"by": 2, "left_ms": 2900}


def counting_twelve(club, code):
    here_twelve(club, code)
    club.count = {"by": 1, "left_ms": 2900}


# ---- the book that is read to all


def _book(club, code, *others, place="reading"):
    club.be(code, "paused", YOU, line=LINE).people = list(others)
    club.may_discuss = bool(others)
    return (lambda page: (_tap(page, "go_on"), page.wait_for_timeout(200))) if place == "reading" else None


def _apart(*places):
    return [friend(k, "reading", LINE + away) for k, away in places]


def book_alone(club, code):
    return _book(club, code)


def book_two(club, code):
    return _book(club, code, *_apart((0, 5)))


def book_four(club, code):
    return _book(club, code, *_apart((0, 5), (2, 5), (3, -4)))


def book_five(club, code):
    return _book(club, code, *_apart(*FIVE[:4]))


def book_twelve(club, code):
    return _book(club, code, *_apart(*FIVE, (6, -1), (7, 5), (8, -5), (9, 9), (10, 1), (11, 2)))


def book_long_names_and_guests(club, code):
    go = _book(club, code, friend(0, "reading", LINE + 4, LONG_NAME), friend(2, "ended", FIRST + 59, ""), friend(3, "paused", LINE - 5, LONG_NAME))
    club.name = LONGEST_CLUB[code]
    return go


def book_at_a_long_line(club, code):
    club.read(a_book(long=True))
    return book_four(club, code)


def book_nobody_to_talk_with(club, code):
    go = book_two(club, code)
    club.may_discuss = False
    return go


def book_talked_enough(club, code):
    go = book_four(club, code)
    club.enough, club.may_discuss = True, False
    return go


def book_held_back(club, code):
    book_four(club, code)

    def go(page):
        page.evaluate("() => { HTMLMediaElement.prototype.play = async () => { throw new DOMException('no', 'NotAllowedError'); }; }")
        _tap(page, "go_on")
        page.wait_for_selector('button[data-press="listen"]')

    return go


def book_no_connection(club, code):
    go = book_four(club, code)
    return lambda page: (go(page), _dark(club, page))


def book_with_an_invitation(club, code):
    go = book_four(club, code)
    return lambda page: (go(page), club.tell_state(discussion=TALK), page.wait_for_selector('button[data-press="join"]'))


def book_at_a_long_line_with_an_invitation(club, code):
    club.read(a_book(long=True))
    return book_with_an_invitation(club, code)


def stopped_with_an_invitation(club, code):
    book_four(club, code)
    club.discussion = TALK


def stopped_alone(club, code):
    return _book(club, code, place="paused")


def stopped_with_friends(club, code):
    book_four(club, code)


def stopped_with_eleven(club, code):
    book_twelve(club, code)


def stopped_at_a_long_line(club, code):
    club.read(a_book(long=True))
    book_four(club, code)


def stopped_talked_enough(club, code):
    book_talked_enough(club, code)


# ---- a question, just for me


def _asks(club, code, *messages):
    book_four(club, code)

    def go(page):
        _tap(page, "ask")
        page.wait_for_function("window.call?.room")
        page.evaluate("call.join('svaram')")
        page.wait_for_function("window.call.published.length > 0")
        for message in messages:
            page.evaluate("message => call.svaram(message)", {"ask": club.asks, **message})

    return go


def asking(club, code):
    return _asks(club, code, {"t": "heard", "text": ALOUD[code]})


def asking_not_heard(club, code):
    return _asks(club, code, {"t": "nothing"})


def asking_does_not_work(club, code):
    return _asks(club, code, {"t": "heard", "text": ALOUD[code]}, {"t": "failed"})


def asking_phone_asks(club, code):
    book_four(club, code)
    return lambda page: (page.evaluate("phone.answer = 'wait'"), _tap(page, "ask"), page.wait_for_timeout(500))


def asking_no_microphone(club, code):
    book_four(club, code)
    return lambda page: (page.evaluate("phone.answer = 'no'"), _tap(page, "ask"), page.wait_for_selector("text=" + words_in(code)["alone"]["no_mic"]["refused"][0]))


def thinking(club, code):
    return _asks(club, code, {"t": "thinking", "q": 7, "text": ALOUD[code]})


def answered(club, code):
    return _asks(club, code, {"t": "thinking", "q": 7, "text": ALOUD[code]}, {"t": "answer", "q": 7, "text": ALOUD_ANSWER[code], "kind": "answer"})


def not_yet(club, code):
    return _asks(club, code, {"t": "thinking", "q": 7, "text": AHEAD[code]}, {"t": "answer", "q": 7, "text": HELD[code], "kind": "held"})


# ---- the night's end


def _end(club, code, *others):
    club.read(a_night(lines=8))
    club.be(code, "ended", YOU, line=FIRST + 7).people = list(others)


def the_end_alone(club, code):
    _end(club, code)


def the_end_with_one(club, code):
    _end(club, code, *friends(1, "ended", FIRST + 7))


def the_end_with_friends(club, code):
    _end(club, code, *friends(3, "ended", FIRST + 7))


def the_end_talked_enough(club, code):
    the_end_with_friends(club, code)
    club.enough = True


def the_end_alone_and_cards(club, code):
    the_end_alone(club.hold(*NIGHT, new=True), code)


def the_end_with_friends_and_cards(club, code):
    the_end_with_friends(club.hold(*NIGHT, new=True), code)


def the_end_talked_enough_and_cards(club, code):
    the_end_talked_enough(club.hold(*NIGHT, new=True), code)


SCREENS = {
    name: value
    for name, value in list(globals().items())
    if callable(value) and getattr(value, "__module__", None) == __name__ and value.__code__.co_varnames[:2] == ("club", "code") and not name.startswith("_")
}


def bring(name, club, code, phone, screens=SCREENS, **more):
    """The page of a phone that shows this screen."""
    club.speaks(code)
    club.read(a_book())
    club.name = CLUB[code]
    club.speaks_up = code != "hi"  # a reader of Hindi is told that Svaram answers when it is asked, and nothing more (`server/state.py`)
    then = screens[name](club, code)
    page = phone(locale=f"{code}-IN", wait="main", secret=club.secret, **more)
    page.wait_for_selector("main:not(.awaited)")
    settle(page)
    if then:
        then(page)
    page.wait_for_timeout(150)
    return page


def pictures(folder, wanted, screens=SCREENS, server=TogetherServer):
    from playwright.sync_api import sync_playwright

    folder.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as play:
        browser = play.chromium.launch(args=["--use-fake-ui-for-media-stream", "--use-fake-device-for-media-stream"])
        for name in [name for name in screens if not wanted or any(part == f"={name}" or part in name for part in wanted)]:
            for code in OF_PICTURES:
                for look, high in (("light", 844), ("dark", 844), ("light", 664), ("dark", 664)):
                    _picture(browser, folder, name, code, look, high, screens, server)
        browser.close()


def _picture(browser, folder, name, code, look, high, screens, server):
    from tests.page_browser import opener

    with tempfile.TemporaryDirectory() as made:
        club, opened = server(Path(made)), []
        try:
            page = bring(name, club, code, opener(browser, club, opened), screens, size=(390, high), look=look)
            page.screenshot(path=folder / f"{name}--{code}--{look}--{high}.png")
            print(name, code, look, high, *page.problems)
        except Exception as problem:
            print("FAILED", name, code, look, high, str(problem)[:300])
        finally:
            for context in opened:
                context.close()
            club.stop()


if __name__ == "__main__":
    pictures(Path(sys.argv[1]), sys.argv[2:])
