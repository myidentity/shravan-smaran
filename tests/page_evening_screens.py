"""Every screen of the open evening, and how a page is brought to it. The tests go through all of them; so do the pictures.

    PICTURES=1 python -m tests.page_evening_screens <folder> [a part of a name, or =name ...]
"""

import sys
import tempfile
from pathlib import Path

from tests.page_alone_texts import TEXTS, a_book
from tests.page_browser import settle, until
from tests.page_evening_browser import Phones, into_the_talk, says, tap
from tests.page_evening_server import FROM, IDS, EveningServer
from tests.page_hindi import OF_PICTURES
from tests.page_server import a_sound
from tests.page_talk_screens import LONGEST, QUESTION, THIS_WAY
from tests.page_together_screens import LONGEST_CLUB

ME = 1
ENDLESS = 30.0
DEV, LEELA = 3, 1
ANSWER = {"en": ["He was ashamed of going round the tree.", "He thought that the others would laugh at him."],
          "kn": ["ಮರವನ್ನು ಸುತ್ತಲು ಅವನಿಗೆ ನಾಚಿಕೆಯಾಯಿತು.", "ಬೇರೆಯವರು ತನ್ನನ್ನು ನೋಡಿ ನಗುತ್ತಾರೆ ಎಂದು ಅವನು ಅಂದುಕೊಂಡ."],
          "hi": ["उसे पेड़ की परिक्रमा करने में शर्म आ रही थी।", "उसे लगा कि दूसरे उस पर हँसेंगे।"]}  # fmt: skip
HELD, HER_CLUB = "her-club", {"en": "Sunday readers", "kn": "ಭಾನುವಾರದ ಓದುಗರು", "hi": "रविवार के पाठक"}
NO_LINE = "window.WebSocket = class { constructor() { this.readyState = 0; } close() {} send() {} };"


def a_fact(page, code, quote=None, whose=IDS[DEV]):
    says(page, "says", q=7, kind="fact", text=THIS_WAY[code], sentences=[THIS_WAY[code]], line=256, quote=quote or TEXTS[code][1], person=whose)


def speaks(server, page, number):
    """This turn is heard, and goes on for long."""
    says(page, "turn", number=number)
    page.wait_for_selector(".speaking .of-wood")


def holds(link=HELD, secret="hers"):
    """What a phone keeps that has been in a club."""
    return f"localStorage.setItem('club:{link}', JSON.stringify({{ secret: '{secret}', been: true }}));"


# Each takes the server, what opens a phone, and the language, and gives back the page.


def nobody_to_read_with(server, opens, code):
    return opens(code)


def where_clubs_can_be_started(server, opens, code):
    return opens(code, starts=True)


def hers_is_open(server, opens, code):
    server.visit = {"you": {"language": code}, "open": True, "over": False}
    return opens(code)


def a_press_that_did_not_work(server, opens, code):
    server.refused.add("join_now")
    page = opens(code)
    tap(page, "join_now")
    page.wait_for_selector(".notice:not(:empty)")
    return page


def over_for_today(server, opens, code):
    server.visit["over"] = True
    return opens(code)


def in_a_club_already(server, opens, code):
    server.visit |= {"you": {"language": code}, "club": {"name": HER_CLUB[code]}}
    return opens(code, starts=True, known="hers", script=holds())


def in_a_club_with_a_long_name(server, opens, code):
    server.visit |= {"you": {"language": code}, "club": {"name": LONGEST_CLUB[code]}}
    return opens(code, starts=True, known="hers", script=holds())


def over_for_today_and_in_a_club(server, opens, code):
    server.visit["over"] = True
    return in_a_club_already(server, opens, code)


def not_yet_known(server, opens, code):
    return opens(code, script=NO_LINE)


def the_count(server, opens, code):
    server.visits(code, "room").count = {"by": ME, "left_ms": 4900}
    return opens(code)


def the_book_reads(server, opens, code):
    server.visits(code, "paused")
    page = opens(code)
    tap(page, "go_on")
    page.wait_for_selector("[data-press=pause]")
    return page


def the_book_is_held_back(server, opens, code):
    """The page was loaded in the count: the phone lets nothing sound before a tap."""
    server.visits(code, "room").count = {"by": ME, "left_ms": 4000}
    no = "HTMLMediaElement.prototype.play = () => Promise.reject(new DOMException('no', 'NotAllowedError'));"
    page = opens(code, script=no, wait=".counted")
    server.loop.call_soon_threadsafe(server._begin)
    page.wait_for_selector("[data-press=listen]")
    return page


def stopped(server, opens, code):
    server.visits(code, "paused", line=FROM + 3)
    return opens(code)


def stopped_without_a_connection(server, opens, code):
    server.visits(code, "paused", line=FROM + 3)
    page = opens(code, clock=True)
    server.drop(stay_away=True)
    page.clock.run_for(27_000)
    page.wait_for_timeout(200)
    return page


def the_talk_begins(server, opens, code):
    return into_the_talk(server, opens, code, svaram_is_there=False)


def _turn(number):
    def turn(server, opens, code):
        server.seconds, server.sounds[number] = ENDLESS, a_sound(ENDLESS)
        page = into_the_talk(server, opens, code, turn=number - 1)
        speaks(server, page, number)
        return page

    return turn


def a_turn_without_its_sound(server, opens, code):
    server.seconds, server.sounds = ENDLESS, {}
    page = into_the_talk(server, opens, code)
    speaks(server, page, 1)
    return page


def after_a_turn(server, opens, code):
    page = into_the_talk(server, opens, code, turn=1)
    says(page, "turn", number=2)
    until(page, "call.told.some(({ t }) => t === 'turn_over')")
    return page


def svaram_thinks(server, opens, code):
    page = after_a_turn(server, opens, code)
    says(page, "thinking")
    page.wait_for_selector(".thinking")
    return page


def put_right(server, opens, code):
    page = into_the_talk(server, opens, code, turn=3)
    a_fact(page, code)
    page.evaluate("call.speak('svaram')")
    page.wait_for_selector(".board")
    return page


def put_right_with_the_longest_line(server, opens, code):
    page = into_the_talk(server, opens, code, turn=3)
    a_fact(page, code, quote=LONGEST[code])
    page.wait_for_selector(".board")
    return page


def hers_put_right(server, opens, code):
    page = into_the_talk(server, opens, code, turn=4)
    says(page, "turn", number=None)
    a_fact(page, code, whose=ME)
    page.wait_for_selector(".board")
    return page


def now_you(server, opens, code):
    page = into_the_talk(server, opens, code, turn=4)
    says(page, "turn", number=None)
    page.wait_for_selector(".promise-box")
    return page


def she_talks(server, opens, code):
    page = now_you(server, opens, code)
    tap(page, "talk")
    page.wait_for_selector("[data-press=stop_talking]")
    page.evaluate("call.speak('p-2')")
    return page


def she_talks_between_two_turns(server, opens, code):
    page = into_the_talk(server, opens, code, turn=1)
    tap(page, "talk")
    page.wait_for_selector("[data-press=stop_talking]")
    return page


def she_talks_while_one_speaks(server, opens, code):
    page = _turn(LEELA)(server, opens, code)
    tap(page, "talk")
    page.wait_for_selector("[data-press=stop_talking]")
    return page


def she_asks(server, opens, code):
    page = now_you(server, opens, code)
    tap(page, "ask_svaram")
    says(page, "asked", person=ME)
    says(page, "hears", people=[ME])
    page.wait_for_selector("[data-press=svaram_done]")
    return page


def an_answer(server, opens, code):
    page = now_you(server, opens, code)
    says(page, "says", q=9, kind="answer", text=" ".join(ANSWER[code]), sentences=ANSWER[code])
    page.wait_for_selector(".board .answer")
    return page


def svaram_did_not_hear(server, opens, code):
    page = she_asks(server, opens, code)
    says(page, "nothing")
    page.wait_for_selector(".notice:not(:empty)")
    return page


def svaram_can_no_more(server, opens, code):
    page = into_the_talk(server, opens, code, turn=2)
    server.svaram_spent = True
    server.tell_state()
    says(page, "cannot")
    page.wait_for_timeout(100)
    return page


def the_calls_are_used_up(server, opens, code):
    page = into_the_talk(server, opens, code, turn=2)
    server.enough = True
    server.tell_state()
    page.wait_for_timeout(100)
    return page


def the_phone_asks(server, opens, code):
    page = now_you(server, opens, code)
    page.evaluate("phone.answer = 'wait'")
    tap(page, "talk")
    page.wait_for_selector(".notice:not(:empty)")
    return page


def the_phone_says_no(server, opens, code):
    page = now_you(server, opens, code)
    page.evaluate("phone.answer = 'no'")
    tap(page, "talk")
    page.wait_for_selector(".evening-talk textarea")
    return page


def she_types(server, opens, code):
    page = the_phone_says_no(server, opens, code)
    page.locator("textarea").fill(QUESTION[code])
    return page


def she_would_rather_type(server, opens, code):
    page = she_asks(server, opens, code)
    tap(page, "type_svaram")
    page.wait_for_selector(".evening-talk textarea")
    return page


def a_talk_without_a_connection(server, opens, code):
    page = into_the_talk(server, opens, code, turn=1, clock=True)
    server.drop(stay_away=True)
    page.clock.run_for(27_000)
    page.wait_for_selector(".seeking")
    return page


def a_talk_that_is_loaded_anew(server, opens, code):
    server.in_the_talk(code, turn=4)
    page = opens(code)
    until(page, "window.call?.room")
    page.evaluate("call.join('svaram')")
    return page


def the_end(server, opens, code):
    page = now_you(server, opens, code)
    server.is_over()
    page.wait_for_selector("[data-press=cards]")
    return page


def over_where_clubs_can_be_started(server, opens, code):
    server.visit["over"] = True
    return opens(code, starts=True)


def the_end_where_clubs_can_be_started(server, opens, code):
    return the_end(server, lambda code, **more: opens(code, starts=True, **more), code)


def the_end_at_a_top(server, opens, code):
    page = into_the_talk(server, opens, code, turn=2)
    server.is_over("top")
    page.wait_for_selector("[data-press=cards]")
    return page


def another_tab_has_it(server, opens, code):
    server.visits(code, "paused")
    page = opens(code)
    server.say({"t": "replaced"})
    page.wait_for_selector("[data-press=join_now]")
    return page


SCREENS = {
    name: value
    for name, value in list(globals().items())
    if callable(value) and getattr(value, "__module__", None) == __name__ and value.__code__.co_varnames[:3] == ("server", "opens", "code") and not name.startswith("_")
} | {f"turn_{number}": _turn(number) for number in (1, 2, 3, 4)}  # fmt: skip


def bring(name, server, opens, code, **phone):
    """The page of a phone that shows this screen."""
    server.speaks(code)
    server.read(a_book())
    page = SCREENS[name](server, lambda code, **more: opens(code, **phone, **more), code)
    settle(page)
    page.wait_for_timeout(200)
    return page


def pictures(folder, wanted):
    from playwright.sync_api import sync_playwright

    folder.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as play:
        browser = play.chromium.launch(args=["--use-fake-ui-for-media-stream", "--use-fake-device-for-media-stream"])
        for name in [name for name in SCREENS if not wanted or any(part == f"={name}" or part in name for part in wanted)]:
            for code in OF_PICTURES:
                for look, high in (("light", 844), ("dark", 844), ("light", 664), ("dark", 664)):
                    _picture(browser, folder, name, code, look, high)
        browser.close()


def _picture(browser, folder, name, code, look, high):
    with tempfile.TemporaryDirectory() as made:
        server = EveningServer(Path(made))
        phones = Phones(browser, server)
        try:
            page = bring(name, server, phones.open, code, size=(390, high), look=look)
            page.screenshot(path=folder / f"{name}--{code}--{look}--{high}.png")
            print(name, code, look, high, *phones.problems())
        except Exception as problem:
            print("FAILED", name, code, look, high, str(problem)[:300], *phones.problems())
        finally:
            phones.close()
            server.stop()


if __name__ == "__main__":
    pictures(Path(sys.argv[1]), sys.argv[2:])
