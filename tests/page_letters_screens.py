"""Every screen on which a club that writes reads: its page, and what they wrote. How a page is brought to it. The tests go through all of them; so do the pictures.

    PICTURES=1 python -m tests.page_letters_screens <folder> [a part of a name, or =name ...]
"""

import sys
from pathlib import Path

from tests.page_club_screens import FOUR, TWELVE, of_the_club, stands
from tests.page_letters_server import LettersServer
from tests.page_server import FIRST
from tests.page_together_browser import NAMES
from tests.page_together_screens import LONG_NAME, LONGEST_CLUB, YOU, _dark, _tap, pictures

LONG_FRIEND = "Balasubrahmanyam Chandrasekhar"
OTHER = {"en": "kn", "kn": "en"}
MOTHER = {"en": "My mother was just like this too.", "kn": "ನನ್ನ ಅಮ್ಮನೂ ಹೀಗೆಯೇ ಇದ್ದರು."}
SHY = {"en": "I would have been too shy as well.", "kn": "ನನಗೂ ನಾಚಿಕೆ ಆಗುತ್ತಿತ್ತು."}
WENT = {"en": "He went back for her. That stayed with me.", "kn": "ಅವನು ಅವಳಿಗಾಗಿ ಮತ್ತೆ ಹೋದ. ಅದು ನನ್ನ ಮನಸ್ಸಿನಲ್ಲಿ ಉಳಿಯಿತು."}
TREE = {"en": "My grandmother walked round the tree too. I never asked her why.", "kn": "ನನ್ನ ಅಜ್ಜಿಯೂ ಮರವನ್ನು ಸುತ್ತುತ್ತಿದ್ದರು. ಯಾಕೆ ಎಂದು ನಾನು ಕೇಳಲೇ ಇಲ್ಲ."}
LONG = {code: (" ".join([MOTHER[code], TREE[code], WENT[code], SHY[code]]) + "\n\n") * 5 for code in ("en", "kn")}
LONG = {code: text[:500].strip() for code, text in LONG.items()}
SAID = [MOTHER, SHY, WENT, TREE, LONG]


def theirs(club, k, text, code, **more):
    """Written in the other language, and it has come in hers."""
    return club.has(k, text[OTHER[code]], OTHER[code], put={code: text[code]}, **more)


def at_the_page(club, code, people=FOUR, mine="finished", **more):
    stands(club, code, [{**one, "language": "kn" if one["colour"] % 2 else "en"} for one in people], mine=mine, hour=None, kind="letters", **more)


# Each takes the club and the language, says how things stand, and gives back what is left to do on the page.


def closed(club, code):
    at_the_page(club, code, mine="begun")
    theirs(club, 0, MOTHER, code)
    theirs(club, 2, SHY, code)


def closed_who_started_it(club, code):
    at_the_page(club, code, mine="begun", started=True)
    theirs(club, 1, MOTHER, code)
    theirs(club, 2, SHY, code)


def not_begun(club, code, **more):
    at_the_page(club, code, [of_the_club(k, "not_begun") for k in (0, 2, 3)], mine="not_begun", **more)
    club.you["line"] = FIRST


def not_begun_who_started_it(club, code):
    not_begun(club, code, started=True)


def closed_not_begun_who_started_it(club, code):
    at_the_page(club, code, mine="not_begun", started=True)
    club.you["line"] = FIRST
    theirs(club, 2, SHY, code)


def begun_nobody_has_written(club, code):
    at_the_page(club, code, mine="begun", started=True)


def nobody_has_written(club, code):
    at_the_page(club, code)


def nobody_has_written_who_started_it(club, code):
    at_the_page(club, code, started=True)


def they_have_written(club, code):
    at_the_page(club, code, [of_the_club(k, "finished") for k in (0, 2, 4, 5)] + [of_the_club(3, "behind")])
    for k, text in ((0, MOTHER), (2, SHY), (4, WENT), (5, TREE)):
        theirs(club, k, text, code)


def she_and_another(club, code):
    at_the_page(club, code)
    theirs(club, 0, MOTHER, code)
    club.has(1, TREE[code], code, you=True, name=YOU)


def only_she(club, code):
    at_the_page(club, code, [of_the_club(k, "behind") for k in (0, 2, 3)])
    club.has(1, TREE[code], code, you=True, name=YOU)


def _seven(club, code):
    for k in (0, 2, 3, 4, 5, 8, 9):
        theirs(club, k, MOTHER, code)


def closed_of_twelve(club, code):
    at_the_page(club, code, TWELVE, mine="begun")
    _seven(club, code)


def twelve_who_started_it(club, code):
    at_the_page(club, code, TWELVE, started=True)
    _seven(club, code)


def closed_of_twelve_who_started_it(club, code):
    at_the_page(club, code, TWELVE, mine="begun", started=True)
    _seven(club, code)


def closed_no_connection(club, code):
    closed(club, code)
    return lambda page: _dark(club, page)


def closed_long_names(club, code):
    at_the_page(club, code, [of_the_club(0, "finished", name=LONG_NAME), of_the_club(2, "finished", name=LONG_FRIEND), of_the_club(3, "behind", name="")], mine="begun")
    theirs(club, 0, MOTHER, code, name=LONG_NAME)
    theirs(club, 2, SHY, code, name=LONG_FRIEND)
    club.name = LONGEST_CLUB[code]


# ---- what they wrote


def _open(page):
    _tap(page, "letters")
    page.wait_for_selector(".reading-letters")


def one_letter(club, code):
    at_the_page(club, code)
    theirs(club, 0, MOTHER, code)
    return _open


def three_letters(club, code):
    at_the_page(club, code)
    theirs(club, 2, SHY, code)
    theirs(club, 0, MOTHER, code)
    club.has(3, WENT[code], code)
    return _open


def twelve_letters(club, code):
    at_the_page(club, code, TWELVE)
    for k, text in enumerate([SHY, MOTHER, WENT, TREE] * 3):
        club.has(1, text[code], code, you=True, name=YOU) if k == 1 else theirs(club, k, text, code)
    return _open


def twelve_letters_the_last(club, code):
    go = twelve_letters(club, code)
    return lambda page: (go(page), page.evaluate("() => document.querySelector('.letters').scrollTo(0, 1e6)"))


def a_long_letter(club, code):
    at_the_page(club, code)
    theirs(club, 0, LONG, code)
    theirs(club, 2, SHY, code)
    return _open


def waits_for_her_language(club, code):
    at_the_page(club, code)
    theirs(club, 2, SHY, code)
    club.has(0, MOTHER[OTHER[code]], OTHER[code], comes=True)
    return lambda page: (_open(page), page.wait_for_selector(".whose-words + .reads"))


def her_language_never_came(club, code):
    at_the_page(club, code)
    theirs(club, 2, SHY, code)
    club.has(0, MOTHER[OTHER[code]], OTHER[code])
    return _open


def her_own_among_them(club, code):
    at_the_page(club, code)
    theirs(club, 0, MOTHER, code)
    club.has(1, TREE[code], code, you=True, name=YOU)
    return _open


def does_she_take_it_back(club, code):
    go = her_own_among_them(club, code)
    return lambda page: (go(page), _tap(page, "take_back"), page.wait_for_selector(".is-asking"))


def all_were_taken_back(club, code):
    go = one_letter(club, code)
    return lambda page: (go(page), club.goes(club.letters[0]["number"]), page.wait_for_selector(".to-come"))


def letters_of_long_names(club, code):
    at_the_page(club, code)
    theirs(club, 2, SHY, code, name=LONG_FRIEND)
    club.has(0, MOTHER[OTHER[code]], OTHER[code], comes=True, name=LONG_NAME)
    return lambda page: (_open(page), page.wait_for_selector(".whose-words + .reads"))


def letters_no_connection(club, code):
    go = her_own_among_them(club, code)
    return lambda page: (go(page), _dark(club, page))


SCREENS = {
    name: value
    for name, value in list(globals().items())
    if callable(value) and getattr(value, "__module__", None) == __name__ and value.__code__.co_varnames[:2] == ("club", "code") and not name.startswith(("_", "at_the_page"))
}
TYPED = {*NAMES, YOU, LONG_NAME, LONG_FRIEND}

if __name__ == "__main__":
    pictures(Path(sys.argv[1]), sys.argv[2:], SCREENS, LettersServer)
