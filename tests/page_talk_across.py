"""What one of the others said aloud, as it stands on the screen of whoever reads in another language: the message as Svaram's place in the call sends it, and every screen of a talk with it.
The tests go through all of them; so do the pictures.

    PICTURES=1 python -m tests.page_talk_across <folder> [a part of a name, or =name ...]
"""

import sys
import tempfile
from pathlib import Path

from tests.page_alone_browser import tap
from tests.page_alone_screens import ALOUD_ANSWER, a_book
from tests.page_browser import settle
from tests.page_hindi import OF_PICTURES
from tests.page_talk_browser import Phones, into_the_talk, svaram, text
from tests.page_talk_screens import a_fact, in_two, says
from tests.page_talk_server import ME, TalkServer

RAJESH, MEERA, KAVYA = 1, 3, 5
OTHER = {"en": "kn", "kn": "en", "hi": "en"}  # for a page in Hindi it may be Kannada too: FROM_KANNADA
CAPTION, TOLD = ".across", ".put-across [role=status]"  # what is seen, and what is read out
WHO = "[data-key=who-svaram]"
SIZES = ((390, 844), (390, 664), (360, 640), (320, 568))

# By the language of the page that is told it: (in this language, as it was said in the other one).
SHORT = {
    "en": ("My mother used to say just this too.", "ನನ್ನ ಅಮ್ಮನೂ ಹೀಗೇ ಹೇಳುತ್ತಿದ್ದರು."),
    "kn": ("ಶ್ಯಾಮ ಅದನ್ನು ಅಮ್ಮನಿಂದ ಯಾಕೆ ಮುಚ್ಚಿಟ್ಟ?", "Why did Shyam hide it from her?"),
    "hi": ("श्याम ने यह बात माँ से क्यों छिपाई?", "Why did Shyam hide it from her?"),
}
NEXT = {"en": ("Same with us!", "ನಮ್ಮಲ್ಲೂ ಹಾಗೇ!"), "kn": ("ನಮ್ಮ ಮನೆಯಲ್ಲೂ ಹಾಗೇ!", "Same with us!"), "hi": ("हमारे यहाँ भी ऐसा ही है!", "Same with us!")}
MIDDLE = {
    "en": ("My grandmother went round a tree like that too, and we laughed at her.", "ನನ್ನ ಅಜ್ಜಿಯೂ ಅಂಥ ಮರ ಸುತ್ತುತ್ತಿದ್ದರು, ನಾವು ಅವರನ್ನು ನೋಡಿ ನಗುತ್ತಿದ್ದೆವು."),
    "kn": ("ನನ್ನ ಅಜ್ಜಿಯೂ ಅಂಥ ಮರ ಸುತ್ತುತ್ತಿದ್ದರು, ನಾವು ಅವರನ್ನು ನೋಡಿ ನಗುತ್ತಿದ್ದೆವು.", "My grandmother went round a tree like that too, and we laughed at her."),
    "hi": ("मेरी दादी भी ऐसे ही पेड़ की परिक्रमा करती थीं, और हम उन्हें देखकर हँसते थे।", "My grandmother went round a tree like that too, and we laughed at her."),
}
LONG = {
    "en": (
        "When I was small we had a banyan tree behind our house too, and my grandmother went round it with a thread every year, and I was always ashamed when my friends saw us there.",
        "ನಾನು ಚಿಕ್ಕವಳಿದ್ದಾಗ ನಮ್ಮ ಮನೆಯ ಹಿಂದೆಯೂ ಒಂದು ಆಲದ ಮರ ಇತ್ತು, ಅಜ್ಜಿ ಪ್ರತಿ ವರ್ಷ ದಾರ ಹಿಡಿದು ಅದನ್ನು ಸುತ್ತುತ್ತಿದ್ದರು, ಗೆಳೆಯರು ನೋಡಿದರೆ ನನಗೆ ಯಾವಾಗಲೂ ನಾಚಿಕೆಯಾಗುತ್ತಿತ್ತು.",
    ),
    "kn": (
        "ನಾನು ಚಿಕ್ಕವನಿದ್ದಾಗ ನಮ್ಮ ಮನೆಯ ಹಿಂದೆಯೂ ಒಂದು ಆಲದ ಮರ ಇತ್ತು, ಅಜ್ಜಿ ಪ್ರತಿ ವರ್ಷ ದಾರ ಹಿಡಿದು ಅದನ್ನು ಸುತ್ತುತ್ತಿದ್ದರು, ಗೆಳೆಯರು ನೋಡಿದರೆ ನನಗೆ ಯಾವಾಗಲೂ ನಾಚಿಕೆಯಾಗುತ್ತಿತ್ತು.",
        "When I was small we had a banyan tree behind our house too, and my grandmother went round it with a thread every year, and I was always ashamed when my friends saw us there.",
    ),
    "hi": (
        "जब मैं छोटी थी, तब हमारे घर के पीछे भी बरगद का एक पेड़ था, और दादी हर साल धागा लेकर उसकी परिक्रमा करती थीं, और जब मेरी सहेलियाँ हमें वहाँ देख लेतीं, तो मुझे हमेशा शर्म आती थी।",
        "When I was small we had a banyan tree behind our house too, and my grandmother went round it with a thread every year, and I was always ashamed when my friends saw us there.",
    ),
}
FROM_KANNADA = {"hi": ("मेरी माँ भी बिल्कुल यही कहती थीं।", "ನನ್ನ ಅಮ್ಮನೂ ಹೀಗೇ ಹೇಳುತ್ತಿದ್ದರು.")}
LONGEST = {code: tuple(" ".join([part] * 3) for part in LONG[code]) for code in LONG}  # somebody who speaks for half a minute without a pause


def across(page, code, line=SHORT, person=MEERA, **more):
    here, said = line[code]
    svaram(page, "put_across", **{"person": person, "language": OTHER[code], "text": here, "said": said, **more})


def is_shown(page):
    return page.locator(CAPTION).count() == 1


def line_on(page):
    return text(page, f"{CAPTION} .line") if is_shown(page) else None


# Each takes the server, what opens a phone, and the language, and gives back the page.


def _speaks(server, opens, code, many, line=SHORT, person=RAJESH, **club):
    page = into_the_talk(server, opens, code, many=many, **club)
    page.evaluate("who => { call.join(who, true); call.speak(who); call.speak(); }", f"p-{person}")
    svaram(page, "hears", people=[person])
    across(page, code, line, person)
    return page


def of_two(server, opens, code):
    return _speaks(server, opens, code, 2)


def of_two_long(server, opens, code):
    return _speaks(server, opens, code, 2, LONG)


def of_two_longest(server, opens, code):
    return _speaks(server, opens, code, 2, LONGEST)


def of_four(server, opens, code):
    return _speaks(server, opens, code, 4, person=MEERA, away=1)


def of_five(server, opens, code):
    return _speaks(server, opens, code, 5, person=KAVYA)


def of_five_long(server, opens, code):
    return _speaks(server, opens, code, 5, LONG, KAVYA)


def of_twelve(server, opens, code):
    return _speaks(server, opens, code, 12, person=9)


def of_twelve_most_with_the_book(server, opens, code):
    return _speaks(server, opens, code, 12, person=MEERA, away=9)


def with_a_fact(server, opens, code):
    page = of_two(server, opens, code)
    a_fact(page, code)
    return page


def with_an_answer(server, opens, code):
    page = of_two(server, opens, code)
    says(page, "answer", in_two(ALOUD_ANSWER[code]))
    return page


def with_an_answer_long(server, opens, code):
    page = with_an_answer(server, opens, code)
    across(page, code, LONG, RAJESH)
    return page


def with_a_fact_among_five(server, opens, code):
    page = of_five(server, opens, code)
    a_fact(page, code)
    return page


def with_a_question(server, opens, code):
    """While this reader asks Svaram, another one goes on talking."""
    page = into_the_talk(server, opens, code, many=2)
    tap(page, "ask_svaram")
    page.wait_for_selector('button[data-press="svaram_done"]')
    svaram(page, "asked", person=ME)
    across(page, code, person=RAJESH)
    return page


def with_a_notice(server, opens, code):
    page = of_two(server, opens, code)
    page.evaluate("phone.answer = 'wait'")
    tap(page, "talk")
    page.wait_for_selector(".notice:not(:empty)")
    return page


SCREENS = {
    name: value for name, value in list(globals().items())
    if callable(value) and getattr(value, "__module__", None) == __name__ and value.__code__.co_varnames[:3] == ("server", "opens", "code") and not name.startswith("_")
}  # fmt: skip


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
                for size, look in ((SIZES[0], "light"), (SIZES[0], "dark"), (SIZES[-1], "light"), (SIZES[-1], "dark")):
                    _picture(browser, folder, name, code, look, size)
        browser.close()


def _picture(browser, folder, name, code, look, size):
    with tempfile.TemporaryDirectory() as made:
        server = TalkServer(Path(made))
        phones = Phones(browser, server)
        try:
            page = bring(name, server, phones.open, code, size=size, look=look)
            page.screenshot(path=folder / f"{name}--{code}--{look}--{size[1]}.png")
            print(name, code, look, size[1], *phones.problems())
        except Exception as problem:
            print("FAILED", name, code, look, size[1], str(problem)[:300], *phones.problems())
        finally:
            phones.close()
            server.stop()


if __name__ == "__main__":
    pictures(Path(sys.argv[1]), sys.argv[2:])
