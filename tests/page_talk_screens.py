"""Every screen of a club's talk, and how a page is brought to it. The tests go through all of them; so do the pictures.

    PICTURES=1 python -m tests.page_talk_screens <folder> [a part of a name, or =name ...]
"""

import re
import sys
import tempfile
from pathlib import Path

from tests.page_alone_browser import tap
from tests.page_alone_screens import ALOUD_ANSWER, HELD, TEXTS, a_book
from tests.page_browser import settle, until
from tests.page_hindi import OF_PICTURES
from tests.page_server import FIRST
from tests.page_talk_browser import Phones, into_the_talk, svaram
from tests.page_talk_server import ME, TalkServer, a_club
from tests.phone import words_in

LINE = FIRST + 8
QUOTE = {code: TEXTS[code][1] for code in TEXTS}
THIS_WAY = {"en": "The book has it this way:", "kn": "ಪುಸ್ತಕದಲ್ಲಿ ಅದು ಹೀಗಿದೆ:", "hi": "किताब में यह ऐसे है:"}

LONGEST = {  # as long as the longest lines of the part, and made of its words
    "en": "The household members told him not to go to the village today, saying it was the night of no moon and all, but he said, “What kind of night of no moon, "
    "what kind of Saturday!”",
    "kn": "ಹಳ್ಳಿಯ ಶ್ರಮಜೀವಿಗಳಾದ ಗಂಡಸರು ಮತ್ತು ಹೆಂಗಸರು ಬದನೆಕಾಯಿಗಳನ್ನು ನೆಡಬೇಕಿತ್ತು, ಮೆಣಸಿನಕಾಯಿಗಳನ್ನು ಬೆಳೆಯಬೇಕಿತ್ತು; ಜೋಳ, ಕರಿಂದೆ, ರತಾಳಿಯನ್ನು ನೆಡಬೇಕಿತ್ತು; "
    "ಸೋರೆಕಾಯಿ ಮತ್ತು ಕಲ್ಲಂಗಡಿಗಳ ಬಳ್ಳಿಗಳನ್ನು ಹರಡಬೇಕಿತ್ತು.",
    "hi": "‘इस बिगड़े को किस बात का रोना है?’, ‘यह तो रोज़ ही रोता है’ जैसी बातें माँ के कानों में पड़ती हैं और उनका मन करता है कि वह बच्चे समेत धरती में समा जाए।",
}


def in_two(answer):
    """The first sentence of it, and the rest."""
    first, rest = re.split(r"(?<=[.।]) ", answer, maxsplit=1)
    return [first, rest]


def says(page, kind, sentences, q=7, **more):
    svaram(page, "says", q=q, kind=kind, text=" ".join(sentences), sentences=sentences, **more)


def a_fact(page, code, quote=None, q=7):
    says(page, "fact", [THIS_WAY[code]], q, line=FIRST + 1, quote=quote or QUOTE[code])


def _long(code, letters):
    return (" ".join(TEXTS[code]) * 5)[:letters].strip()


# Each takes the server, what opens a phone, and the language, and gives back the page.


def _invited(server, opens, code, ahead):
    server.be(code, "paused", line=LINE).people = a_club(4, 2)
    server.opens(by=3, line=LINE + (6 if ahead else -3), invited_ms=29_000)
    page = opens(code)
    page.wait_for_selector(".asks-you")
    return page


def invited(server, opens, code):
    return _invited(server, opens, code, ahead=False)


def invited_ahead(server, opens, code):
    return _invited(server, opens, code, ahead=True)


def just_in(server, opens, code):
    return into_the_talk(server, opens, code, many=4, away=1)


def two(server, opens, code):
    page = into_the_talk(server, opens, code)
    tap(page, "talk")
    page.evaluate("call.join('p-1', true); call.speak('p-1')")
    return page


def heard(server, opens, code):
    page = into_the_talk(server, opens, code, many=4, away=1)
    tap(page, "talk")
    page.evaluate("call.join('p-3', true); call.speak('p-3')")
    svaram(page, "hears", people=[ME, 3])
    return page


def twelve(server, opens, code):
    page = into_the_talk(server, opens, code, many=12, away=5)
    page.evaluate("call.join('p-1', true); call.join('p-5', true); call.speak('p-5')")
    return page


def twelve_all_talk(server, opens, code):
    page = into_the_talk(server, opens, code, many=12)
    page.evaluate("[1, 3, 5, 9, 12].forEach((id) => call.join(`p-${id}`, true)); call.speak('p-9', 'p-12')")
    svaram(page, "hears", people=[5, 9])
    return page


def twelve_mostly_with_the_book(server, opens, code):
    return into_the_talk(server, opens, code, many=12, away=9)


def five(server, opens, code):
    page = into_the_talk(server, opens, code, many=5)
    page.evaluate("call.join('p-1', true); call.join('p-5', true); call.speak('p-5')")
    svaram(page, "hears", people=[1, 5])
    return page


def fact_among_five(server, opens, code):
    page = five(server, opens, code)
    a_fact(page, code)
    return page


def asking(server, opens, code):
    page = into_the_talk(server, opens, code, many=4, away=1)
    tap(page, "ask_svaram")
    svaram(page, "asked", person=ME)
    svaram(page, "hears", people=[ME])
    page.evaluate("call.speak('p-2')")
    return page


def meera_asks(server, opens, code):
    page = into_the_talk(server, opens, code, many=4, away=1)
    page.evaluate("call.join('p-3', true); call.speak('p-3')")
    svaram(page, "hears", people=[3])
    svaram(page, "asked", person=3)
    return page


def thinking(server, opens, code):
    page = into_the_talk(server, opens, code, many=4, away=1)
    svaram(page, "thinking")
    return page


def answer(server, opens, code):
    page = into_the_talk(server, opens, code, many=4, away=1)
    says(page, "answer", in_two(ALOUD_ANSWER[code]))
    return page


def held(server, opens, code):
    page = into_the_talk(server, opens, code, many=4)
    says(page, "held", [HELD[code]])
    return page


def fact(server, opens, code):
    page = into_the_talk(server, opens, code, many=4, away=1)
    tap(page, "talk")
    page.evaluate("call.speak('svaram')")
    a_fact(page, code)
    return page


def fact_with_the_longest_line(server, opens, code):
    page = into_the_talk(server, opens, code, many=4, away=1)
    a_fact(page, code, LONGEST[code])
    return page


def a_long_answer(server, opens, code):
    page = into_the_talk(server, opens, code, many=4, away=1)
    says(page, "answer", [_long(code, 80), _long(code, 230)])
    return page


def a_very_long_answer(server, opens, code):
    page = into_the_talk(server, opens, code, many=4, away=1)
    says(page, "answer", [_long(code, 200), _long(code, 700)])
    return page


def fact_among_twelve(server, opens, code):
    page = into_the_talk(server, opens, code, many=12, away=5)
    page.evaluate("call.join('p-1', true); call.join('p-5', true); call.speak('p-1'); call.speak('p-5')")
    a_fact(page, code)
    return page


def asking_again_under_a_fact(server, opens, code):
    page = into_the_talk(server, opens, code, many=4, away=1)
    a_fact(page, code)
    page.evaluate("call.join('p-3', true); call.speak('p-3')")
    svaram(page, "asked", person=3)
    return page


def no_svaram(server, opens, code):
    page = into_the_talk(server, opens, code, many=4, away=1)
    tap(page, "talk")
    page.evaluate("call.join('p-3', true); call.speak('p-2')")
    svaram(page, "cannot")
    return page


def not_heard(server, opens, code):
    page = into_the_talk(server, opens, code, many=4, away=1)
    tap(page, "ask_svaram")
    until(page, "call.told.length")
    svaram(page, "nothing")
    return page


def phone_asks(server, opens, code):
    page = into_the_talk(server, opens, code, many=4, away=1)
    page.evaluate("phone.answer = 'wait'")
    tap(page, "talk")
    page.wait_for_timeout(400)
    return page


QUESTION = {"en": "Why was the boy ashamed to go round the banyan tree?", "kn": "ಆಲದ ಮರವನ್ನು ಸುತ್ತಲು ಹುಡುಗನಿಗೆ ಏಕೆ ನಾಚಿಕೆಯಾಯಿತು?", "hi": "लड़के को बरगद की परिक्रमा करने में शर्म क्यों आ रही थी?"}


def _no_microphone(server, opens, code, press, words="", why=None, **club):
    page = into_the_talk(server, opens, code, **({"many": 4, "away": 1} | club))
    page.evaluate("why => (phone.answer = why)", why or "no")
    tap(page, press)
    page.wait_for_selector(".talk textarea.ask")
    page.locator("textarea").fill(words)
    return page


def no_microphone(server, opens, code):
    return _no_microphone(server, opens, code, "ask_svaram")


def no_microphone_to_talk_with(server, opens, code):
    return _no_microphone(server, opens, code, "talk", QUESTION[code])


def no_microphone_in_this_phone(server, opens, code):
    return _no_microphone(server, opens, code, "ask_svaram", why="none", many=2, away=0)


def no_microphone_among_twelve(server, opens, code):
    return _no_microphone(server, opens, code, "talk", QUESTION[code], many=12, away=5)


def she_types_much(server, opens, code):
    return _no_microphone(server, opens, code, "talk", _long(code, 300))


def she_would_rather_type(server, opens, code):
    page = asking(server, opens, code)
    tap(page, "type_svaram")
    page.wait_for_selector(".talk textarea.ask")
    return page


def not_begun(server, opens, code):
    """A long name, a guest, a club with a long name, and a reader who has not begun the book."""
    server.name = "The Sunday evening readers of the banyan tree at the end of Laxmi Road"
    server.be(code, "door", "Asha").people = a_club(3)
    page = opens(code)
    server.people = [{**server.people[0], "name": "Venkatalakshmi Subramaniam"}, {**server.people[1], "name": ""}]
    server.opens()
    tap(page, "come_in")
    page.wait_for_selector(".talk")
    return page


def opened_anew(server, opens, code):
    """The page is loaded in the middle of a talk."""
    server.be(code, "room", "Asha").people = a_club(3)
    server.opens()
    return opens(code)


def _over(why):
    def over(server, opens, code):
        server.may_discuss = True
        page = into_the_talk(server, opens, code, many=3)
        if why in ("one_left", "nobody_came"):
            server.people = [{**one, "place": "reading"} for one in server.people]
            page.evaluate("['p-1', 'p-3'].forEach((id) => call.part(id))")
        server.ends(why)
        page.wait_for_selector(".note")
        return page

    return over


SCREENS = {
    name: value
    for name, value in list(globals().items())
    if callable(value) and getattr(value, "__module__", None) == __name__ and value.__code__.co_varnames[:3] == ("server", "opens", "code") and not name.startswith("_")
} | {f"over_{why}": _over(why) for why in ("one_left", "nobody_came", "quiet", "too_long")}  # fmt: skip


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
        server = TalkServer(Path(made))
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
