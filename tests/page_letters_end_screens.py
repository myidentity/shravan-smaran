"""The night's end at "/" for somebody whose club writes, and the light at Club: how a page is brought there, for the pictures.

    PICTURES=1 python -m tests.page_letters_end_screens <folder> [a part of a name, or =name ...]
"""

import sys
from pathlib import Path

from tests.page_alone_photographs import photograph
from tests.page_alone_screens import LINE, _tap, a_book
from tests.page_browser import settle
from tests.page_cards_server import NIGHT


def of_a_club(way="letters", wrote=False):
    """What the club's page has kept on this phone (`letters/read/her_book.js`)."""
    kept = f"{{ secret: 'a-secret', way: '{way}', wrote: {str(wrote).lower()} }}"
    return f"localStorage.setItem('club:abc', JSON.stringify({kept})); localStorage.setItem('last-club', 'abc')"


def the_light(server, code):
    server.be(code, line=LINE)
    server.club_light = True


def the_end_they_have_written(server, code):
    server.be(code, line=server.last).hold(*NIGHT)
    server.club_light = True


def the_end_nobody_has(server, code):
    server.be(code, line=server.last).hold(*NIGHT)


def the_end_by_ear(server, code):
    server.be(code, line=server.last, finished=False)
    server.club_light = True
    return lambda page: (_tap(page, "go_on"), page.wait_for_selector(".phone.the-end"))


def the_end_by_eye(server, code):
    server.be(code, line=server.last, way="eye", finished=False).hold(*NIGHT, new=True)
    server.club_light = True
    return lambda page: (_tap(page, "go_on"), page.wait_for_selector(".wall [data-press=to_letters]"))


SCREENS = {one.__name__: one for one in (the_light, the_end_they_have_written, the_end_nobody_has, the_end_by_ear, the_end_by_eye)}


def bring(name, server, code, opens, **phone):
    server.read(a_book())
    then = SCREENS[name](server, code)
    page = opens(locale=f"{code}-IN", script=of_a_club(), **phone)
    settle(page)
    if then:
        then(page)
    page.wait_for_timeout(200)
    return page


if __name__ == "__main__":
    photograph(Path(sys.argv[1]), sys.argv[2:], SCREENS, bring)
