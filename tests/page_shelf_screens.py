"""Every screen of the shelf, and how a page is brought to it. The tests go through all of them; so do the pictures.

    PICTURES=1 python -m tests.page_shelf_screens <folder> [a part of a name, or =name ...]
"""

import sys
from pathlib import Path

from tests.page_alone_screens import _tap, first_screen, pictures
from tests.page_cards_screens import all_done, none_yet
from tests.page_shelf_server import MOST_LETTERS, THIRD_BOOK

REASONS = {
    "en": {"shyamchi_aai": "A boy remembers his mother, one short piece at a time.", "hungry_stones": "A tax collector moves alone into an old white palace that everybody else avoids.",
           "gitanjali": "Short poems and songs to God, full of rain and light."},
    "kn": {"shyamchi_aai": "ಒಬ್ಬ ಹುಡುಗ ತನ್ನ ತಾಯಿಯನ್ನು ನೆನೆಯುತ್ತಾನೆ, ಚಿಕ್ಕ ಚಿಕ್ಕ ಭಾಗಗಳಲ್ಲಿ.", "hungry_stones": "ಎಲ್ಲರೂ ದೂರವಿಡುವ ಹಳೆಯ ಬಿಳಿ ಅರಮನೆಗೆ ಒಬ್ಬ ತೆರಿಗೆ ಅಧಿಕಾರಿ ಒಂಟಿಯಾಗಿ ಬರುತ್ತಾನೆ.",
           "gitanjali": "ದೇವರಿಗೆ ಬರೆದ ಪುಟ್ಟ ಕವಿತೆಗಳು, ಹಾಡುಗಳು; ತುಂಬಾ ಮಳೆ, ಬೆಳಕು."},
}  # fmt: skip
LONGEST_REASON = 90  # letters
LONG = {code: {name: (f"{why} " * 3)[:LONGEST_REASON].strip() for name, why in reasons.items()} for code, reasons in REASONS.items()}
MOOD = {"en": "Something short, for a tired evening", "kn": "ದಣಿದ ಸಂಜೆಗೆ ಏನಾದರೂ ಚಿಕ್ಕದು"}
NO_SUCH = {"en": "A manual for my motorbike", "kn": "ನನ್ನ ಬೈಕ್ ರಿಪೇರಿಯ ಪುಸ್ತಕ"}
AT_LENGTH = {code: (f"{text}, " * 12)[:MOST_LETTERS] for code, text in MOOD.items()}
LONGEST_NAME = "experiments_with_truth"


NOT_HERE = {  # of three books that cannot be read
    "en": {"sherlock_holmes": "It tells of a detective and his friend, Dr. Watson.", "panchatantra": "Animals talk, trick and help each other.", "gitanjali": REASONS["en"]["gitanjali"]},
    "kn": {"sherlock_holmes": "ಒಬ್ಬ ಪತ್ತೇದಾರ ಮತ್ತು ಅವನ ಗೆಳೆಯನ ಹನ್ನೆರಡು ಕಥೆಗಳು.", "panchatantra": "ಇದು ಮಗುವಿಗಾಗಿ ಮಾತನಾಡುವ ಪ್ರಾಣಿಗಳ ಕಥೆಗಳನ್ನು ಹೇಳುತ್ತದೆ.", "gitanjali": REASONS["kn"]["gitanjali"]},
}  # fmt: skip


def books(code, *names, reasons=REASONS, **near):
    return {"how": "found", "books": [{"id": name, "why": reasons[code][name]} for name in names], **near}


def says(page, text):
    """She types it, and sends it."""
    page.locator(".mood textarea").fill(text)
    _tap(page, "ask_shelf")


def to_the_shelf(page):
    _tap(page, "shelf")
    page.wait_for_selector(".books li")


def opens_the_sheet(page, name):
    """She moves the shelf until she sees the book, and presses it. Gives how far she had moved it."""
    book = page.locator(f'[data-press="one_book"][data-value="{name}"]')
    book.scroll_into_view_if_needed()
    page.wait_for_timeout(850)
    place = page.evaluate("document.querySelector('.rolls').scrollTop")
    book.click()
    page.wait_for_selector(".one-book")
    return place


# Each takes the server and the language, says how things stand, and gives back what is left to do on the page.


def the_shelf(server, code):
    return to_the_shelf


def three_examples(server, code):
    """As where all three books can be read."""
    server.here_too = {THIRD_BOOK: 2}
    return to_the_shelf


def its_end(server, code):
    return lambda page: (to_the_shelf(page), page.evaluate("document.querySelector('.rolls').scrollTop = 99999"))


def _asked(server, code, brings, text, then):
    server.brings = brings
    return lambda page: (to_the_shelf(page), says(page, text), page.wait_for_selector(then))


def found_three(server, code):
    return _asked(server, code, books(code, *REASONS[code]), MOOD[code], ".three-found")


def found_three_at_length(server, code):
    return _asked(server, code, books(code, *REASONS[code], reasons=LONG), AT_LENGTH[code], ".three-found")


def found_one(server, code):
    return _asked(server, code, books(code, "hungry_stones"), MOOD[code], ".three-found")


DETECTIVE = {"en": "A detective and his friend", "kn": "ಒಬ್ಬ ಪತ್ತೇದಾರ ಮತ್ತು ಅವನ ಗೆಳೆಯ", "hi": "एक जासूस और उसका दोस्त"}


def found_one_that_is_not_here(server, code):
    """And the nearest that is, before it."""
    return _asked(server, code, books(code, "sherlock_holmes", reasons=NOT_HERE, near="hungry_stones"), DETECTIVE[code], ".three-found")


def found_three_that_are_not_here(server, code):
    return _asked(server, code, books(code, *NOT_HERE[code], reasons=NOT_HERE, near="shyamchi_aai"), AT_LENGTH[code], ".three-found")


def nothing_suits(server, code):
    return _asked(server, code, {"how": "none"}, NO_SUCH[code], "[data-press=ask_anew]")


def looking(server, code):
    return _asked(server, code, None, MOOD[code], ".looks")


def too_long(server, code):
    return _asked(server, code, {"how": "failed"}, MOOD[code], ".choice [data-press=ask_shelf]")


def too_long_and_no_words(server, code):
    go = too_long(server, code)
    return lambda page: (go(page), page.locator(".mood textarea").fill(""))


def used_up(server, code):
    server.why = {"ask_shelf": "all"}
    return _asked(server, code, None, MOOD[code], ".told-you:not(.looks)")


def after_it_is_used_up(server, code):
    go = used_up(server, code)
    return lambda page: (go(page), _tap(page, "whole_shelf"), page.wait_for_selector(".phone:not(:has(.told-you))"))


def cannot_be_asked(server, code):
    server.shelf_asks = False
    return to_the_shelf


def did_not_come(server, code):
    server.shelf_is_away = True
    return lambda page: (_tap(page, "shelf"), page.wait_for_selector("[data-press=shelf_again]"))


def words_at_length(server, code):
    return lambda page: (to_the_shelf(page), page.locator(".mood textarea").fill(AT_LENGTH[code]), page.evaluate("document.activeElement.blur()"))


def she_speaks(server, code):
    return lambda page: (to_the_shelf(page), _tap(page, "speak_shelf"), page.wait_for_selector(".is-heard [data-press=done_speaking]:not([aria-disabled])"))


def the_phone_asks(server, code):
    return lambda page: (to_the_shelf(page), page.evaluate("phone.answer = 'wait'"), _tap(page, "speak_shelf"), page.wait_for_timeout(500))


def mic_refused(server, code):
    return lambda page: (to_the_shelf(page), page.evaluate("phone.answer = 'no'"), _tap(page, "speak_shelf"), page.wait_for_selector("[data-press=type_shelf]"))


def nothing_heard(server, code):
    server.hears = ""
    go = she_speaks(server, code)
    return lambda page: (go(page), page.wait_for_timeout(300), _tap(page, "done_speaking"), page.wait_for_selector(".choice [data-press=speak_shelf]"))


def _a_book(name):
    return lambda server, code: lambda page: (to_the_shelf(page), opens_the_sheet(page, name))


ASKING = [
    she_speaks, the_phone_asks, looking, found_three, found_three_at_length, found_one, found_one_that_is_not_here, found_three_that_are_not_here, nothing_suits, too_long, too_long_and_no_words, used_up, mic_refused, nothing_heard,
]  # fmt: skip
WHOLE = [the_shelf, three_examples, its_end, words_at_length, after_it_is_used_up, cannot_be_asked, did_not_come]
SHEETS = {"the_longest_sheet": _a_book(LONGEST_NAME), "the_sheet_of_an_ancient_one": _a_book("thirukkural"), "a_short_sheet": _a_book("godaan")}
SCREENS = {screen.__name__: screen for screen in [*WHOLE, *ASKING]} | SHEETS
WITH_THE_FOOT = {screen.__name__: screen for screen in (first_screen, all_done, none_yet)}  # built before: they have the fourth place now

if __name__ == "__main__":
    pictures(Path(sys.argv[1]), sys.argv[2:], {**SCREENS, **WITH_THE_FOOT})
