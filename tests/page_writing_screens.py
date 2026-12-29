"""Every screen on which a letter is written, and how a page is brought to it. The tests go through all of them; so do the pictures.

    PICTURES=1 python -m tests.page_writing_screens <folder> [a part of a name, or =name ...]
"""

import sys
import tempfile
from pathlib import Path

from tests.page_browser import live, settle
from tests.page_hindi import OF_PICTURES
from tests.page_together_screens import CLUB, LONG_NAME
from tests.page_writing_browser import FINISHED, WritingServer, keyboard, reader, to_the_field
from tests.page_writing_browser import YOU as HER

SHORT = {"en": "My grandmother walked round the tree too. I never asked her why.", "kn": "ನನ್ನ ಅಜ್ಜಿಯೂ ಮರವನ್ನು ಸುತ್ತುತ್ತಿದ್ದರು. ಯಾಕೆ ಎಂದು ನಾನು ಕೇಳಲೇ ಇಲ್ಲ."}
NAMES = ("Meera", "Nikhil", "Rajesh", "Anu", "Appa", "Divya", "Kiran", "Savitri", "Farhan", "Lakshmi", "Prakash")
OTHER = {"en": "kn", "kn": "en"}


def _long(code, many):
    return (f"{SHORT[code]} " * 12)[:many]


def _writes(club, code, words="", *then, readers=None, keys=True, left=20):
    club.be(code, name=HER, line=FINISHED)
    club.readers = readers if readers is not None else [reader("Meera", OTHER[code]), reader("Nikhil", OTHER[code], 3)]
    club.left = left

    def go(page):
        to_the_field(page)
        page.wait_for_selector(".read-by:not(:empty)")
        page.evaluate("(text) => { document.getElementById('letter').focus(); document.execCommand('insertText', false, text); }", words)
        for what in then:
            what(page)
        settle(page)
        if keys:
            keyboard(page, 300 if page.viewport_size["height"] > 740 else 270)

    return go


def _sends(page):
    live(page)
    page.locator("[data-press=letter_send]").click()
    page.wait_for_selector(".notice:not(:empty)")


# Each takes the club and the language, says how things stand, and gives back what is left to do on the page.


def write_nothing_yet(club, code):
    return _writes(club, code)


def write_without_the_keyboard(club, code):
    return _writes(club, code, SHORT[code], keys=False)


def write_a_few_words(club, code):
    return _writes(club, code, SHORT[code])


def write_a_long_one(club, code):
    return _writes(club, code, _long(code, 460))


def write_a_long_one_without_the_keyboard(club, code):
    return _writes(club, code, _long(code, 460), keys=False)


def write_it_is_full(club, code):
    return _writes(club, code, _long(code, 500))


def write_all_for_today(club, code):
    club.whys["send_letter"] = "day"
    return _writes(club, code, SHORT[code], _sends, keys=False)


def write_not_sent(club, code):
    club.whys["send_letter"] = "long"
    return _writes(club, code, SHORT[code], _sends)


def write_nobody_yet(club, code):
    return _writes(club, code, readers=[])


def write_to_two_languages(club, code):
    return _writes(club, code, readers=[reader("Meera", OTHER[code]), reader("Nikhil", code)])


def write_to_twelve(club, code):
    return _writes(club, code, readers=[reader(name, ("en", "kn")[k % 2]) for k, name in enumerate(NAMES)])


def write_all_have_finished(club, code):
    then = _writes(club, code)
    people = [{"id": k + 41, "name": name, "colour": k + 1, "inviter": False, "in": True, "here": False, "far": "finished", "line": FINISHED, "language": OTHER[code]} for k, name in enumerate(NAMES[:2])]
    club.page = {**club.page, "people": people}
    return then


def write_to_long_names(club, code):
    return _writes(club, code, _long(code, 500), readers=[reader(LONG_NAME, OTHER[code]), reader(LONG_NAME[::-1], code)])


SCREENS = {name: value for name, value in list(globals().items()) if name.startswith("write_")}


def bring(name, club, code, phone, **more):
    """The page of a phone that shows this screen."""
    club.speaks(code)
    club.name = CLUB[code]
    then = SCREENS[name](club, code)
    page = phone(locale=f"{code}-IN", wait="main", **more)
    page.wait_for_selector("main:not(.awaited)")
    settle(page)
    then(page)
    page.wait_for_timeout(150)
    return page


def pictures(folder, wanted):
    from playwright.sync_api import sync_playwright

    folder.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as play:
        browser = play.chromium.launch()
        for name in [name for name in SCREENS if not wanted or any(part == f"={name}" or part in name for part in wanted)]:
            for code in OF_PICTURES:
                for look, high in (("light", 844), ("dark", 844), ("light", 664), ("dark", 664)):
                    _picture(browser, folder, name, code, look, high)
        browser.close()


def _picture(browser, folder, name, code, look, high):
    from tests.page_browser import opener

    with tempfile.TemporaryDirectory() as made:
        club, opened = WritingServer(Path(made)), []
        try:
            page = bring(name, club, code, opener(browser, club, opened), size=(390, high), look=look)
            seen = page.evaluate("visualViewport.height")  # without what lies under the keyboard
            page.screenshot(path=folder / f"{name}--{code}--{look}--{high}.png", clip={"x": 0, "y": 0, "width": 390, "height": seen})
            print(name, code, look, high, *page.problems)
        except Exception as problem:
            print("FAILED", name, code, look, high, str(problem)[:300])
        finally:
            for context in opened:
                context.close()
            club.stop()


if __name__ == "__main__":
    pictures(Path(sys.argv[1]), sys.argv[2:])
