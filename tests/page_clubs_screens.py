"""Every screen of the shelf of clubs, and how a page is brought to it. The tests go through all of them; so do the pictures.

    PICTURES=1 python -m tests.page_clubs_screens <folder> [a part of a name, or =name ...]
"""

import sys
import tempfile
from pathlib import Path

from tests.page_browser import settle
from tests.page_clubs_browser import OnTheShelf, opens_the_sheet, says, tap
from tests.page_clubs_server import A_SUNDAY, KANNADA, LONGEST, MOTHERS, OWN, SLOW, SUNDAY, THE_APPS, ClubsServer, longest
from tests.page_hindi import OF_PICTURES

REASONS = {
    "en": {SLOW: "You write when you get there, and nobody waits for you at any hour.", OWN: "They write to each other, and each one keeps to the language they think in.",
           MOTHERS: "It is about mothers, and a few lines to each other are enough."},
    "kn": {SLOW: "ನೀವು ತಲುಪಿದಾಗ ಬರೆದರೆ ಸಾಕು, ಇಂಥ ಹೊತ್ತಿಗೇ ಬರಬೇಕು ಅಂತ ಯಾರೂ ಕಾಯುವುದಿಲ್ಲ.", OWN: "ಒಬ್ಬರಿಗೊಬ್ಬರು ಬರೆಯುತ್ತಾರೆ, ಅವರವರ ಭಾಷೆಯಲ್ಲೇ.",
           MOTHERS: "ಇದು ಅಮ್ಮಂದಿರ ಬಗ್ಗೆ, ಒಂದೆರಡು ಸಾಲು ಬರೆದರೂ ಸಾಕು."},
}  # fmt: skip
LONGEST_REASON = 90  # letters
LONG = {code: {club: (f"{why} " * 3)[:LONGEST_REASON].strip() for club, why in reasons.items()} for code, reasons in REASONS.items()}
WISH = {"en": "Somebody to write to, I am slow", "kn": "ಪತ್ರ ಬರೆಯಲು ಯಾರಾದರೂ ಬೇಕು, ನಾನು ನಿಧಾನ"}
NO_SUCH = {"en": "A club that reads crime stories", "kn": "ಪತ್ತೇದಾರಿ ಕಥೆ ಓದುವ ಬಳಗ"}
AT_LENGTH = {code: (f"{text}, " * 12)[:300] for code, text in WISH.items()}


def reasons(code, *clubs, of=REASONS):
    return {"how": "found", "clubs": [{"id": club, "why": of[code][club]} for club in clubs]}


# Each takes the server, what opens a phone, and the language, and gives back the page. Of the clubs that readers started one has the longest name and sentence, in the letters of that language.


def _shelf(server, opens, code):
    server.stands([longest(code), A_SUNDAY, *THE_APPS])
    page = opens(code)
    page.wait_for_selector(".its-club")
    return page


def the_clubs(server, opens, code):
    return _shelf(server, opens, code)


def their_end(server, opens, code):
    page = _shelf(server, opens, code)
    page.evaluate("document.querySelector('.rolls').scrollTop = 99999")
    return page


def the_evening_is_over(server, opens, code):
    server.visit["over"] = True
    return _shelf(server, opens, code)


def cannot_be_asked(server, opens, code):
    server.stands(THE_APPS, asks=False)
    return opens(code)


def one_club_alone(server, opens, code):
    server.stands([A_SUNDAY])
    return opens(code)


def words_at_length(server, opens, code):
    page = _shelf(server, opens, code)
    page.locator(".mood textarea").fill(AT_LENGTH[code])
    page.evaluate("document.activeElement.blur()")
    return page


def a_press_that_did_not_work(server, opens, code):
    server.refused.add("join_now")
    page = _shelf(server, opens, code)
    tap(page, "join_now")
    page.wait_for_selector(".notice:not(:empty)")
    return page


def _asked(server, opens, code, brings, text, then):
    server.brings = brings
    page = _shelf(server, opens, code)
    says(page, text)
    page.wait_for_selector(then)
    return page


def found_three(server, opens, code):
    return _asked(server, opens, code, reasons(code, SLOW, OWN, MOTHERS), WISH[code], ".three-of-them")


def found_three_at_length(server, opens, code):
    return _asked(server, opens, code, reasons(code, SLOW, OWN, MOTHERS, of=LONG), AT_LENGTH[code], ".three-of-them")


def found_with_their_own_words(server, opens, code):
    own = {club["id"]: club["about"] for club in THE_APPS}
    return _asked(server, opens, code, {"how": "found", "clubs": [{"id": KANNADA, "why": own[KANNADA]}, {"id": OWN, "why": own[OWN]}, {"id": SUNDAY, "why": None}]}, WISH[code], ".three-of-them")


def nothing_suits(server, opens, code):
    return _asked(server, opens, code, {"how": "none"}, NO_SUCH[code], "[data-press=ask_anew]")


def looking(server, opens, code):
    return _asked(server, opens, code, None, WISH[code], ".looks")


def too_long(server, opens, code):
    return _asked(server, opens, code, {"how": "failed"}, WISH[code], ".choice [data-press=ask_shelf]")


def too_long_and_no_words(server, opens, code):
    page = too_long(server, opens, code)
    page.locator(".mood textarea").fill("")
    return page


def used_up(server, opens, code):
    server.whys["ask_clubs"] = "all"
    return _asked(server, opens, code, None, WISH[code], ".told-you:not(.looks)")


def after_it_is_used_up(server, opens, code):
    page = used_up(server, opens, code)
    tap(page, "whole_shelf")
    page.wait_for_selector(".phone:not(:has(.told-you))")
    return page


def she_speaks(server, opens, code):
    page = _shelf(server, opens, code)
    tap(page, "speak_shelf")
    page.wait_for_selector(".is-heard [data-press=done_speaking]:not([aria-disabled])")
    return page


def the_phone_asks(server, opens, code):
    page = _shelf(server, opens, code)
    page.evaluate("phone.answer = 'wait'")
    tap(page, "speak_shelf")
    page.wait_for_timeout(500)
    return page


def mic_refused(server, opens, code):
    page = _shelf(server, opens, code)
    page.evaluate("phone.answer = 'no'")
    tap(page, "speak_shelf")
    page.wait_for_selector("[data-press=type_shelf]")
    return page


def nothing_heard(server, opens, code):
    server.hears = ""
    page = she_speaks(server, opens, code)
    page.wait_for_timeout(300)
    tap(page, "done_speaking")
    page.wait_for_selector(".choice [data-press=speak_shelf]")
    return page


def _a_sheet(club):
    def sheet(server, opens, code):
        page = _shelf(server, opens, code)
        opens_the_sheet(page, club)
        return page

    return sheet


def _comes_along(why):
    def comes(server, opens, code):
        page = _a_sheet(LONGEST)(server, opens, code)
        server.whys["come_along"] = why
        tap(page, "come_along")
        page.wait_for_selector(".saying-first, .notice:not(:empty)")
        return page

    return comes


ASKING = [
    she_speaks, the_phone_asks, looking, found_three, found_three_at_length, found_with_their_own_words, nothing_suits, too_long, too_long_and_no_words, used_up, mic_refused, nothing_heard,
]  # fmt: skip
WHOLE = [the_clubs, their_end, the_evening_is_over, cannot_be_asked, one_club_alone, words_at_length, a_press_that_did_not_work, after_it_is_used_up]
SHEETS = {f"the_sheet_of_{name}": _a_sheet(club) for name, club in {"ours": SLOW, "one_in_kannada": KANNADA, "one_in_both": OWN, "one_that_meets": SUNDAY, "the_longest": LONGEST}.items()}
NOT_ALONG = {"not_here_any_more": _comes_along("gone"), "enough_for_today": _comes_along("day"), "in_a_club_already": _comes_along("in_club"), "along_did_not_work": _comes_along("")}
SCREENS = {screen.__name__: screen for screen in [*WHOLE, *ASKING]} | SHEETS | NOT_ALONG


def bring(name, server, opens, code, **phone):
    """The page of a phone that shows this screen."""
    server.speaks(code)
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
        server = ClubsServer(Path(made))
        phones = OnTheShelf(browser, server)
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
