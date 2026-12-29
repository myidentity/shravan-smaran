"""An answer that says "not yet", wherever it can stand: by ear and by eye, in the middle of a milestone and at its end, with the next one here or not. How a page is brought there: for the tests, and for the pictures.

    PICTURES=1 python -m tests.page_not_yet_screens <folder> [a part of a name, or =name ...]
"""

import sys
from pathlib import Path

from tests.page_alone_photographs import photograph
from tests.page_alone_screens import LINE, _tap
from tests.page_alone_texts import AHEAD
from tests.page_browser import settle
from tests.page_goes_on_screens import stands, the_end
from tests.page_second_book import FIRST_BOOK, SECOND_BOOK
from tests.phone import words_in

LATER = {"due": 3}


def sentence(code, which, night=2):
    """What Svaram says: "held", "held_here", "held_in" that milestone, or "held_nowhere"."""
    words = words_in(code)
    return words["svaram"][which].format(night=words["alone"]["nights"][night - 1])


def types(page, question):
    """She asks in writing, whichever way "Ask the book" leads first; and a phone that gives no microphone brings the field by itself, while "Type instead" is still looked at."""
    _tap(page, "ask")
    page.wait_for_selector("textarea, .wall [data-press=type]")
    page.wait_for_timeout(850)
    if not page.locator("textarea").count():
        page.locator(".wall [data-press=type]").click()
    page.locator("textarea").fill(question)
    _tap(page, "send")
    page.wait_for_selector(".quoted")


def answers(server, code, which, tells_at=None, night=2):
    server.answer = {"kind": "held", "text": sentence(code, which, night), "book": None, "sound": None, **({} if tells_at is None else {"tells_at": tells_at})}


def _inside(way, which, further=None, book=FIRST_BOOK, two=True):
    """In the middle of the first milestone. `further`: so many lines after hers it is told."""

    def screen(server, code):
        nights = stands(server, book, code, way, two=two, at=0, line=LINE)
        answers(server, code, which, further and (LINE + further if further > 0 else nights[1].first + 3))
        return lambda page: (_tap(page, "go_on"), types(page, AHEAD[code]))

    return screen


def _at_the_end(way, which, two, book=FIRST_BOOK, cards=LATER):
    def screen(server, code):
        nights = stands(server, book, code, way, two=two, at=0, finished=False, cards=cards)
        answers(server, code, which, nights[1].first + 3 if which == "held_in" else None)
        return lambda page: (the_end(page, way), types(page, AHEAD[code]))

    return screen


IN_TWO = -1  # it is told in the next milestone
SCREENS = {
    f"{name}_by_{way}": make(way)
    for way in ("ear", "eye")
    for name, make in {
        "further_on": lambda way: _inside(way, "held_here", 40),
        "further_on_and_soon": lambda way: _inside(way, "held_here", 2),
        "in_milestone_two": lambda way: _inside(way, "held_in", IN_TWO),
        "nowhere_here": lambda way: _inside(way, "held_nowhere"),
        "nobody_could_look": lambda way: _inside(way, "held"),
        "the_end_and_two_is_here": lambda way: _at_the_end(way, "held_in", True),
        "the_end_and_two_is_not_here": lambda way: _at_the_end(way, "held_nowhere", False),
        "the_end_and_two_is_not_here_and_cards": lambda way: _at_the_end(way, "held_nowhere", False, cards={}),
        "the_end_of_one_of_the_second_book": lambda way: _at_the_end(way, "held_in", True, SECOND_BOOK),
    }.items()
}


def bring(name, server, code, opens, **phone):
    server.speaks(code)
    then = SCREENS[name](server, code)
    page = opens(locale=f"{code}-IN", **phone)
    settle(page)
    then(page)
    page.wait_for_timeout(500)
    return page


if __name__ == "__main__":
    photograph(Path(sys.argv[1]), sys.argv[2:], SCREENS, bring)
