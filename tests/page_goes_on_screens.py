"""Where a book has been read as far as it is here: its end by ear and by eye, and the first screen, of either book; and where another milestone of it waits. How a page is brought there: for the tests, and for
the pictures.

    PICTURES=1 python -m tests.page_goes_on_screens <folder> [a part of a name, or =name ...]
"""

import sys
from pathlib import Path

from tests.page_alone_book import called_as_in_the_book
from tests.page_alone_photographs import photograph
from tests.page_alone_screens import _tap, a_book
from tests.page_alone_texts import a_second
from tests.page_back_screens import LATER, chose, hers, on_this_phone
from tests.page_browser import settle
from tests.page_cards_server import NIGHT, NIGHT_TWO, OF_THE_SECOND
from tests.page_second_book import CALLED_LATER, FIRST_BOOK, SECOND_BOOK, a_night_of_the_second
from tests.page_server import a_sound

MANY = 48  # lines of each night of the second book here: seven minutes
WAYS = ("ear", "eye")


def stands(server, book, code="en", way="ear", two=False, at=-1, cards=LATER, lines=MANY, **how):
    """She stands at the last line of the last milestone of this book that is here, or at another one of its lines. `two`: whether two are here; `at`: which of them she has open, from the end."""
    server.read(a_book(), a_second() if two else None)
    if two:
        called_as_in_the_book(server)  # what the book calls it is what has to have room
    first = a_night_of_the_second(lines=lines, seconds_a_line=9)
    later = a_night_of_the_second(lines=lines, seconds_a_line=9, number=2, first=first["en"]["last"] + 1, called=CALLED_LATER) if two else None
    server.read_second(first, a_sound, later)
    nights = server.books_here()[book].nights
    server.be(code, **{"line": nights[at].last, "way": way, "book": book, **how})
    if cards is not None:
        server.hold(*(OF_THE_SECOND if book == SECOND_BOOK else (*NIGHT, *(NIGHT_TWO if two and at == -1 else ()))), **cards)
    return nights


def the_end(page, way):
    """She goes on from her first screen, and the last line comes to its end. Where the next milestone is here the book goes on by itself: by ear she stops it at the end, by eye it stands under the text."""
    _tap(page, "go_on")
    page.wait_for_selector(".phone.the-end, .the-turn" if way == "ear" else ".at-the-last-line .wall h1, .goes-over", timeout=15000)
    if page.locator(".the-turn").count():
        page.wait_for_timeout(850)
        page.locator("button[data-press=pause]").click()
        page.wait_for_selector(".phone.the-end")


def _an_end(book, way, club=None, her_club=None, **how):
    """`her_club`: of which kind the club is whose name stands there."""
    def screen(server, code):
        stands(server, book, code, way, finished=False, **how)
        server.club_light = club is not None
        return {"club": hers(her_club, code) if her_club else club}, lambda page: the_end(page, way)

    return screen


def _first(book, over=False, her_club=None, **how):
    def screen(server, code):
        server.goes_on = not over
        stands(server, book, code, **how)
        return {"hour": chose("sleep", 1), "club": her_club and hers(her_club, code)}, lambda page: None

    return screen


ENDS = {
    "": (SECOND_BOOK, {}),
    "_with_cards_today": (SECOND_BOOK, {"cards": {}}),
    "_and_two_waits": (SECOND_BOOK, {"two": True, "at": 0}),
    "_and_two_waits_with_cards": (SECOND_BOOK, {"two": True, "at": 0, "cards": {}}),
    "_of_two_of_the_first": (FIRST_BOOK, {"two": True}),
    "_and_her_club_writes": (FIRST_BOOK, {"two": True, "club": "letters"}),
    "_with_cards_and_her_club": (FIRST_BOOK, {"two": True, "club": "letters", "cards": {}}),
    "_and_the_name_of_her_club": (FIRST_BOOK, {"two": True, "her_club": "apart"}),
    "_with_everything_that_can_stand_there": (FIRST_BOOK, {"two": True, "her_club": "letters", "cards": {}}),
}
HOMES = {
    "home_after_two_of_the_first": _first(FIRST_BOOK, two=True),
    "home_after_two_with_cards_today": _first(FIRST_BOOK, two=True, cards={}),
    "home_after_one_of_the_second": _first(SECOND_BOOK),
    "home_after_two_of_the_second": _first(SECOND_BOOK, two=True),
    "home_with_two_of_the_second_waiting": _first(SECOND_BOOK, two=True, at=0),
    "home_and_the_name_of_her_club": _first(FIRST_BOOK, two=True, cards={}, her_club="apart"),
    "home_without_a_card": _first(SECOND_BOOK, cards=None),
    "home_of_a_book_that_is_over": _first(SECOND_BOOK, over=True, two=True),
}
BY = {way: {f"end_by_{way}{name}": _an_end(book, way, **how) for name, (book, how) in ENDS.items()} for way in WAYS}
SCREENS = {**BY["ear"], **BY["eye"], **HOMES}


def bring(name, server, code, opens, **phone):
    server.speaks(code)
    held, then = SCREENS[name](server, code)
    page = opens(locale=f"{code}-IN", known=False, script=on_this_phone(**held), **phone)
    page.wait_for_selector(".phone.home")
    settle(page)
    then(page)
    page.wait_for_timeout(500)
    return page


if __name__ == "__main__":
    photograph(Path(sys.argv[1]), sys.argv[2:], SCREENS, bring)
