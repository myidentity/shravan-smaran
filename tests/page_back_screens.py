"""The first screen of whoever has finished the night, and how a page is brought to it: for the tests, and for the pictures.

    PICTURES=1 python -m tests.page_back_screens <folder> [a part of a name, or =name ...]
"""

import json
import sys
import time
from pathlib import Path

from tests.page_alone_browser import KEPT
from tests.page_alone_photographs import photograph
from tests.page_alone_screens import LINE, a_book
from tests.page_alone_server import SECRET
from tests.page_browser import settle
from tests.page_cards_server import NIGHT
from tests.page_letters_end_screens import of_a_club

HALF_AN_HOUR, INDIA_AHEAD, OF_A_DAY = 1800, 11, 48  # seconds; half hours
LATER = {"due": 3}  # days until the night's cards come back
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
    return held + (of_a_club(club) if club else "")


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


def did_not_work(server, code):
    """The longest of the sentences that can come over the presses."""
    return two_on_this_phone(server, code), lambda page: (server.drop(stay_away=True), page.wait_for_timeout(300), _silent(page))


def _silent(page):
    """Nothing has come from the server for so long that the page says it is looking for the connection."""
    page.evaluate("() => { const now = Date.now; Date.now = () => now() + 26000; }")
    page.wait_for_selector(".home .notice:not(:empty)")


SCREENS = {one.__name__: one for one in (
    none_chosen, one_chosen, both_lights, second_reading, later_cards, later_book, no_card, two_on_this_phone, two_in_mid_night, did_not_work,
)}  # fmt: skip


def bring(name, server, code, opens, **phone):
    server.read(a_book())
    held = SCREENS[name](server, code)
    held, then = held if isinstance(held, tuple) else (held, None)
    page = opens(locale=f"{code}-IN", known=False, script=on_this_phone(**(held or {})), **phone)
    page.wait_for_selector(".phone.sunny [data-press=go_on]" if name == "two_in_mid_night" else ".phone.home")
    settle(page)
    if then:
        then(page)
    page.wait_for_timeout(200)
    return page


if __name__ == "__main__":
    photograph(Path(sys.argv[1]), sys.argv[2:], SCREENS, bring)
