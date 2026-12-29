"""The first screen of whoever has finished a night, and how a page is brought to it: for the tests, and for the pictures. Those of `OF_TWO` are of a book in which Night Two is
here, all others of one that has Night One alone.

    PICTURES=1 python -m tests.page_back_screens <folder> [a part of a name, or =name ...]
"""

import json
import sys
import time
from pathlib import Path

from tests.page_alone_book import called_as_in_the_book
from tests.page_alone_browser import KEPT
from tests.page_alone_photographs import photograph
from tests.page_alone_screens import LINE, a_book
from tests.page_alone_server import SECRET
from tests.page_alone_texts import a_second
from tests.page_browser import settle
from tests.page_cards_server import NIGHT, NIGHT_TWO
from tests.page_letters_end_screens import of_a_club

HALF_AN_HOUR, INDIA_AHEAD, OF_A_DAY = 1800, 11, 48  # seconds; half hours
LATER = {"due": 3}  # days until the night's cards come back
CLUBS = {"en": "Sunday readers of Laxmi Road", "kn": "ಭಾನುವಾರದ ಓದುಗರು"}
BESIDE = "beside"  # where this phone keeps whoever else has a book on it


def day_in_india(clock=None):
    """The number of the day in India, as the page counts it."""
    return int(((time.time() if clock is None else clock) // HALF_AN_HOUR + INDIA_AHEAD) // OF_A_DAY)


def chose(which, days_ago=0):
    return {"which": which, "day": day_in_india() - days_ago}


def on_this_phone(beside=None, club=None, **hers):
    """What this phone holds of her, and of whoever else reads on it; a page that is loaded again finds what it has left there itself."""
    puts = {KEPT: {"secret": SECRET, **hers}}
    if beside:
        puts[BESIDE] = [beside]
    held = "".join(f"localStorage.getItem({place!r}) || localStorage.setItem({place!r}, {json.dumps(json.dumps(what))});" for place, what in puts.items())
    return held + (of_a_club(**club) if isinstance(club, dict) else of_a_club(club) if club else "")


def hers(way, code):
    """What this phone holds of the club in which she is."""
    return {"way": way, "name": CLUBS[code], "secret": SECRET}


def none_chosen(server, code):
    server.be(code, line=server.last).hold(*NIGHT, **LATER)


def one_chosen(server, code):
    none_chosen(server, code)
    return {"hour": chose("sleep")}


def both_lights(server, code):
    server.be(code, line=server.last).hold(*NIGHT)
    server.club_light = True
    return {"club": "letters"}


def second_reading(server, code):
    server.be(code, line=LINE, furthest=server.last, finished=False).hold(*NIGHT, **LATER)
    return {"hour": chose("sleep")}


def later_cards(server, code):
    server.be(code, line=server.last).hold(*NIGHT)
    return {"hour": chose("sleep", 1)}


def later_book(server, code):
    none_chosen(server, code)
    return {"hour": chose("dinner", 1)}


def no_card(server, code):
    server.be(code, line=server.last)
    return {"hour": chose("sleep")}


def two_on_this_phone(server, code):
    return {**later_cards(server, code), "beside": {"secret": "his"}}


def two_in_mid_night(server, code):
    server.be(code, line=LINE)
    return {"beside": {"secret": "his"}}


def in_mid_night_and_in_a_club(server, code):
    server.be(code, line=LINE)
    return {"club": hers("apart", code)}


def not_begun_and_in_a_club(server, code):
    server.be(code, line=server.night[code]["first"], furthest=server.night[code]["first"] - 1)
    return {"club": hers("letters", code)}


def in_a_club(server, code):
    return {**later_cards(server, code), "club": hers("apart", code)}


def in_a_club_with_two(server, code):
    first, _ = _two(server)
    server.be(code, line=LINE, furthest=first + 20, finished=False).hold(*NIGHT, **LATER)
    return {"hour": chose("sleep", 1), "club": hers("together", code)}


def did_not_work(server, code):
    """The longest of the sentences that can come over the presses."""
    return two_on_this_phone(server, code), lambda page: (server.drop(stay_away=True), page.wait_for_timeout(300), _silent(page))


# ---- with Night Two


def two_waits(server, code):
    """She has finished Night One, and not begun Two."""
    none_chosen(server, code)


def two_waits_the_day_after(server, code):
    return later_cards(server, code)


def two_waits_while_one_is_heard_again(server, code):
    return second_reading(server, code)


def in_two(server, code):
    first, _ = _two(server)
    server.be(code, line=first + 8).hold(*NIGHT, **LATER)


def half_way_in_two_and_one_once_more(server, code):
    first, _ = _two(server)
    server.be(code, line=LINE, furthest=first + 20, finished=False).hold(*NIGHT, **LATER)
    return {"hour": chose("sleep")}


def finished_two(server, code):
    _, last = _two(server)
    server.be(code, line=last).hold(*NIGHT, *NIGHT_TWO, **LATER)
    return {"hour": chose("sleep")}


def finished_two_the_day_after(server, code):
    _, last = _two(server)
    server.be(code, line=last).hold(*NIGHT, *NIGHT_TWO)
    server.club_light = True
    return {"hour": chose("dinner", 1), "club": "letters"}


def two_once_more(server, code):
    first, last = _two(server)
    server.be(code, line=first + 8, furthest=last, finished=False).hold(*NIGHT, *NIGHT_TWO, **LATER)


def one_once_more_after_two(server, code):
    _, last = _two(server)
    server.be(code, line=LINE, furthest=last, finished=False).hold(*NIGHT, *NIGHT_TWO, **LATER)


def two_waits_and_it_did_not_work(server, code):
    return did_not_work(server, code)


def _two(server):
    night = server.book.numbered(2)
    return night.first, night.last


def _silent(page):
    """Nothing has come from the server for so long that the page says it is looking for the connection."""
    page.evaluate("() => { const now = Date.now; Date.now = () => now() + 26000; }")
    page.wait_for_selector(".home .notice:not(:empty)")


OF_ONE = {one.__name__: one for one in (
    none_chosen, one_chosen, both_lights, second_reading, later_cards, later_book, no_card, two_on_this_phone, two_in_mid_night, did_not_work,
    in_mid_night_and_in_a_club, not_begun_and_in_a_club, in_a_club,
)}  # fmt: skip
OF_TWO = {one.__name__: one for one in (
    two_waits, two_waits_the_day_after, two_waits_while_one_is_heard_again, in_two, half_way_in_two_and_one_once_more, finished_two, finished_two_the_day_after, two_once_more,
    one_once_more_after_two, two_waits_and_it_did_not_work, in_a_club_with_two,
)}  # fmt: skip
SCREENS = {**OF_ONE, **OF_TWO}
IN_MID_NIGHT = ("two_in_mid_night", "in_two", "in_mid_night_and_in_a_club")
NOT_BEGUN = ("not_begun_and_in_a_club",)


def bring(name, server, code, opens, **phone):
    server.speaks(code)
    server.read(a_book(), a_second() if name in OF_TWO else None)
    if name in OF_TWO:
        called_as_in_the_book(server)  # what the book calls it is what has to have room
    held = SCREENS[name](server, code)
    held, then = held if isinstance(held, tuple) else (held, None)
    page = opens(locale=f"{code}-IN", known=False, script=on_this_phone(**(held or {})), **phone)
    page.wait_for_selector(".phone.in-mid-night [data-press=go_on]" if name in IN_MID_NIGHT else "[data-press=begin]" if name in NOT_BEGUN else ".phone.home")
    settle(page)
    if then:
        then(page)
    page.wait_for_timeout(200)
    return page


if __name__ == "__main__":
    photograph(Path(sys.argv[1]), sys.argv[2:], SCREENS, bring)
