"""Every screen of the cards of somebody who reads alone, and how a page is brought to it. The tests go through all of them; so do the pictures.

    PICTURES=1 python -m tests.page_cards_screens <folder> [a part of a name, or =name ...]
"""

import sys
from pathlib import Path

from book.cards import GIVEN, LONGEST, cards_file, load_cards
from book.reading import Night
from tests.page_alone_screens import TEXTS, a_book, pictures
from tests.page_browser import settle
from tests.page_cards_server import NIGHT, NIGHT_TWO, OWN, own
from tests.page_hindi import LANGUAGES, hindi_too
from tests.page_server import FIRST, a_night, a_sound, the_night_after

LINE = FIRST + 8
AWAY = "() => { const now = Date.now; Date.now = () => now() + 26000; }"
NO_SENTENCE = own(1, question={"en": "Do women still walk round the banyan tree?", "kn": "ಈಗಲೂ ಹೆಂಗಸರು ಆಲದ ಮರ ಸುತ್ತುತ್ತಾರಾ?"}, quote=None, answer={
    "en": "Yes. In Maharashtra many married women still do it every year, on the full moon in early summer.",
    "kn": "ಹೌದು. ಮಹಾರಾಷ್ಟ್ರದಲ್ಲಿ ಮದುವೆಯಾದ ಅನೇಕ ಹೆಂಗಸರು ಈಗಲೂ ಪ್ರತಿ ವರ್ಷ ಜ್ಯೇಷ್ಠ ಹುಣ್ಣಿಮೆಯಂದು ಸುತ್ತುತ್ತಾರೆ."})  # fmt: skip
ONLY_SENTENCE = own(2, question={"en": "What did they call his father?", "kn": "ಅವನ ತಂದೆಯನ್ನು ಏನೆಂದು ಕರೆಯುತ್ತಿದ್ದರು?"}, answer="", quote={
    "en": "We used to call our father Bhau, and people called him Bhaurao.",
    "kn": "ನಾವು ನಮ್ಮ ತಂದೆಯನ್ನು ಭಾವು ಎಂದು ಕರೆಯುತ್ತಿದ್ದೆವು, ಜನ ಅವರನ್ನು ಭಾವೂರಾವ್ ಎನ್ನುತ್ತಿದ್ದರು."})  # fmt: skip


def letters(code, many, start=0):
    """The book's own words from this one on, as many as have room in so many letters."""
    words, kept = (" ".join(TEXTS[code]) * 5).split()[start:], ""
    for word in words:
        if len(f"{kept} {word}".strip()) > many:
            return kept
        kept = f"{kept} {word}".strip()


def the_longest(*points):
    """A card of the night about as long as `book.cards.LONGEST` lets through; `points`: the letters of each of its points."""
    both = ("en", "kn")
    return hindi_too({
        **NIGHT[0],
        "question": {code: letters(code, LONGEST["question"]) for code in both},
        "title": {code: letters(code, LONGEST["title"], 9) for code in both},
        "points": [{code: letters(code, most, start) for code in both} for start, most in zip((0, 12, 24), points, strict=False)],
        "quote": {code: letters(code, LONGEST["line"], 5) for code in both},
    })  # fmt: skip


def long_question(asked, answered, quote):
    return own(3, asked={"days": 3, "weekday": 4}, question={code: letters(code, asked) for code in TEXTS},
               answer={code: letters(code, answered) for code in TEXTS}, quote={code: letters(code, quote) for code in TEXTS})  # fmt: skip


def _tap(page, name):
    button = page.locator(f'button[data-press="{name}"]').first
    button.wait_for()
    page.wait_for_timeout(850)
    button.click()


def _wait(page, what):
    page.wait_for_selector(what)
    page.wait_for_timeout(120)


# Each takes the server and the language, says how things stand, and gives back what is left to do on the page.


def the_book_again(server, code):
    server.be(code, line=LINE).hold(NIGHT[0])


def the_book_again_and_nothing_has_come(server, code):
    server.be(code, line=LINE)


# ---- by the end of the night


def tonight(server, code, cards=NIGHT):
    server.read(a_night(lines=8, seconds_a_line=0.4), None)  # nothing after Milestone One is here: else the book goes on, and the cards wait under Cards
    server.be(code, line=FIRST + 7, furthest=FIRST + 6).gives = cards
    return lambda page: (_tap(page, "go_on"), _wait(page, ".keep"))


def tonight_one_card(server, code):
    return tonight(server, code, NIGHT[:1])


def _after(go, *presses):
    return lambda page: (go(page), [_tap(page, name) for name in presses], page.wait_for_timeout(120))


def tonight_the_other_side(server, code):
    return _after(tonight(server, code), "show")


def tonight_the_next(server, code):
    return _after(tonight(server, code), "show", "forgot")


def tonight_the_last(server, code):
    return _after(tonight(server, code), "show", "forgot", "show", "remembered")


def tonight_read_aloud(server, code):
    server.card_sound_bytes = a_sound(20)
    go = tonight(server, code)
    return lambda page: (go(page), _tap(page, "say"), page.wait_for_function("sounds.at(-1).currentTime > 0.1"), page.wait_for_timeout(200))


def tonight_without_a_sound(server, code):
    server.card_sound_fails = True
    return lambda page, go=tonight(server, code): (go(page), _tap(page, "say"), _wait(page, ".note"))


def the_longest_of_the_night(server, code):
    return tonight(server, code, [the_longest(60, 60, 60), *NIGHT[1:]])


def the_longest_of_the_night_turned(server, code):
    return _after(the_longest_of_the_night(server, code), "show")


def two_long_points_of_the_night(server, code):
    return _after(tonight(server, code, [the_longest(90, 90), *NIGHT[1:]]), "show")


def the_end_by_eye(server, code):
    server.read(a_book(), None)  # Milestone One alone: where Two is here the book goes on, and there is no end
    server.be(code, line=FIRST + 59, way="eye", finished=False).hold(*NIGHT, new=True)

    def go(page):
        _tap(page, "go_on")
        page.wait_for_selector(".page")
        settle(page)
        page.evaluate("() => { const page = document.querySelector('.page'), last = page.querySelector('.text p:last-child');"
                      " page.scrollTop += last.getBoundingClientRect().bottom - page.getBoundingClientRect().bottom + 40; }")  # fmt: skip
        _wait(page, '.wall button[data-press="cards"]')

    return go


# ---- by the end of Night Two, whose own three come alone though others are due


def _of_the_book(number):
    """The cards of this night, as the book's file has them."""
    night = Night().in_the_making(number)
    given = [card for card in load_cards(cards_file(night.part, night.folder, number)) if not card.dropped][:GIVEN]
    return hindi_too([
        {"number": NIGHT_TWO[k]["number"], "from": "night", "night": number, "drawing": card.drawing, "question": card.question, "title": card.title,
         "points": [{code: point[code] for code in LANGUAGES if code in point} for point in card.points], "quote": {code: night.lines(code)[card.line] for code in LANGUAGES if night.lines(code)}}
        for k, card in enumerate(given)
    ])  # fmt: skip


def two_ends(server, code):
    one = a_night(lines=8, seconds_a_line=0.4)
    server.read(one, the_night_after(one, lines=8, seconds_a_line=0.4))
    last = server.book.numbered(2).last
    server.be(code, line=last, furthest=last - 1).hold(*NIGHT[:2]).gives_two = _of_the_book(2)
    return lambda page: (_tap(page, "go_on"), _wait(page, ".keep"))


def two_ends_the_other_side(server, code):
    return _after(two_ends(server, code), "show")


def two_ends_the_second(server, code):
    return _after(two_ends(server, code), "show", "forgot")


def two_ends_the_second_turned(server, code):
    return _after(two_ends(server, code), "show", "forgot", "show")


def two_ends_the_third(server, code):
    return _after(two_ends(server, code), "show", "forgot", "show", "remembered")


def two_ends_the_third_turned(server, code):
    return _after(two_ends_the_third(server, code), "show")


# ---- a later day


def _later(server, code, *cards, new=False, rung=0):
    server.be(code, line=LINE).hold(*cards, new=new, rung=rung)
    return lambda page: (_tap(page, "cards"), _wait(page, ".tabs [data-press=cards][aria-current]"))


def two_came_back(server, code):
    return _later(server, code, OWN, NIGHT[0])


def three_came_back(server, code):
    return _later(server, code, *NIGHT)


def what_she_asked(server, code):
    return _later(server, code, own(4, asked={"days": 3, "weekday": 4}))


def what_she_asked_is_the_last(server, code):
    return _after(_later(server, code, NIGHT[1], {**ONLY_SENTENCE, "asked": {"days": 8, "weekday": 4}}), "show", "remembered")


def what_she_asked_turned(server, code):
    return _after(_later(server, code, OWN, NIGHT[0]), "show")


def what_she_asked_without_a_sentence(server, code):
    return _after(_later(server, code, NO_SENTENCE, rung=1), "show")


def what_she_asked_and_the_book_says(server, code):
    return _after(_later(server, code, ONLY_SENTENCE, rung=3), "show")


def a_long_question(server, code):
    return _later(server, code, long_question(92, 170, 48))


def a_long_question_turned(server, code):
    return _after(a_long_question(server, code), "show")


def the_longest_question(server, code):
    return _later(server, code, long_question(300, 400, 88))


def the_longest_question_turned(server, code):
    return _after(the_longest_question(server, code), "show")


# ---- read aloud


def the_quiet_seconds(server, code):
    go = two_came_back(server, code)
    return lambda page: (go(page), _tap(page, "say"), _wait(page, ".quiet-now"))


def the_other_side_is_read(server, code):
    server.card_sound_bytes = a_sound(3)
    go = the_quiet_seconds(server, code)
    return lambda page: (go(page), _wait(page, ".turned"))


def the_next_one_is_read(server, code):
    go = the_other_side_is_read(server, code)
    return lambda page: (go(page), _wait(page, ".keep:not(.turned)"))


def later_without_a_sound(server, code):
    server.card_sound_fails = True
    return lambda page, go=two_came_back(server, code): (go(page), _tap(page, "say"), _wait(page, ".note"))


def reading_aloud_is_used_up(server, code):
    server.aloud = False
    return two_came_back(server, code)


def reading_aloud_is_used_up_turned(server, code):
    return _after(reading_aloud_is_used_up(server, code), "show")


# ---- when no card stands there


def all_done(server, code):
    return _after(_later(server, code, *NIGHT[:2], OWN), "show", "forgot", "show", "remembered", "show", "remembered")


def all_done_for_days(server, code):
    return _after(_later(server, code, OWN), "show", "remembered")


def nothing_comes_today(server, code):
    server.be(code, line=LINE).hold(*NIGHT, due=3)
    return lambda page: (_tap(page, "cards"), _wait(page, ".resting"))


def not_today(server, code):
    return _after(two_came_back(server, code), "not_today")


def none_yet(server, code):
    server.be(code, line=LINE)
    return lambda page: (_tap(page, "cards"), _wait(page, ".resting"))


def _lost(page, server):
    server.drop(stay_away=True)
    page.wait_for_timeout(300)


def a_press_without_a_line(server, code):
    go = what_she_asked_turned(server, code)
    return lambda page: (go(page), _lost(page, server), _tap(page, "remembered"), _wait(page, ".wall .seeking"))


def no_connection(server, code):
    server.be(code, line=LINE).hold(OWN)
    return lambda page: (page.wait_for_selector(".tabs"), _lost(page, server), _tap(page, "cards"), _wait(page, "[data-press=try_again]"))


SCREENS = {
    name: value
    for name, value in list(globals().items())
    if callable(value) and getattr(value, "__module__", None) == __name__ and value.__code__.co_varnames[:2] == ("server", "code") and not name.startswith("_")
}

if __name__ == "__main__":
    pictures(Path(sys.argv[1]), sys.argv[2:], SCREENS)
