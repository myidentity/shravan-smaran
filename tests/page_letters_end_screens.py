"""The night's end at "/" for somebody whose club writes, and the light at Club: how a page is brought there, for the pictures.

    PICTURES=1 python -m tests.page_letters_end_screens <folder> [a part of a name, or =name ...]
"""

import sys
from pathlib import Path

from tests.page_alone_photographs import photograph
from tests.page_alone_screens import LINE, _tap, a_book
from tests.page_browser import settle
from tests.page_cards_server import NIGHT
from tests.page_server import FIRST

PUT = """(under) => { const page = document.querySelector(".page"), last = [...page.querySelectorAll("[data-line]")].at(-1);
  page.scrollTop -= page.getBoundingClientRect().bottom - last.getBoundingClientRect().bottom - under; }"""


def of_a_club(way="letters", wrote=False, later=None, name=None, secret="a-secret"):
    """What the club's page has kept on this phone (`letters/read/her_book.js`). `later`: the numbers of the nights after the first after which somebody had written; None: a page of before. `name`: what the
    club is called, where its page has kept that too; it is said to whoever has the book at "/" only if theirs is the `secret`."""
    kept = f"{{ secret: '{secret}', {'' if name is None else f'name: {name!r}, '}way: '{way}', wrote: {str(wrote).lower()}{'' if later is None else f', wrote_later: {later}'} }}"
    return f"localStorage.setItem('club:abc', JSON.stringify({kept})); localStorage.setItem('last-club', 'abc')"


def the_light(server, code):
    server.be(code, line=LINE)
    server.club_light = True


def the_end_nobody_has(server, code):
    """By ear, with something of the night to share: the presses stand in three rows."""
    server.be(code, line=server.last, finished=False).hold(*NIGHT, due=3)
    return _hears_the_last_line


def the_end_they_have_written(server, code):
    server.club_light = True
    return the_end_nobody_has(server, code)


def the_end_by_ear(server, code):
    server.be(code, line=server.last, finished=False)
    server.club_light = True
    return _hears_the_last_line


def _hears_the_last_line(page):
    _tap(page, "go_on")
    page.wait_for_selector(".phone.the-end")


def the_end_by_eye(server, code):
    server.be(code, line=server.last, way="eye", finished=False).hold(*NIGHT, new=True)
    server.club_light = True
    return lambda page: (_tap(page, "go_on"), page.wait_for_selector(".wall [data-press=to_letters]"))


def the_end_come_to_by_eye(server, code):
    """She has read on, and the last line has just come up."""
    server.be(code, line=server.last - 14, way="eye", finished=False)

    def go(page):
        _tap(page, "go_on")
        page.wait_for_selector(".page")
        for under in (-40, 10):  # px of the page under the last line
            page.wait_for_timeout(1150)
            page.evaluate(PUT, under)
        page.wait_for_selector(".wall [data-press=to_letters]")

    return go


def jumped_to_the_end(server, code):
    server.be(code, line=FIRST, way="eye", finished=False)

    def go(page):
        _tap(page, "go_on")
        page.wait_for_selector(".page")
        page.wait_for_timeout(1150)
        page.evaluate("document.querySelector('.page').scrollTo(0, 1e6)")
        page.wait_for_selector(".wall [data-press=read_far]")

    return go


SCREENS = {one.__name__: one for one in (
    the_light, the_end_they_have_written, the_end_nobody_has, the_end_by_ear, the_end_by_eye, the_end_come_to_by_eye, jumped_to_the_end,
)}  # fmt: skip


def bring(name, server, code, opens, **phone):
    server.speaks(code)
    server.read(a_book(), None)  # Milestone One alone: where Two is here the book goes on, and there is no end
    then = SCREENS[name](server, code)
    page = opens(locale=f"{code}-IN", script=of_a_club(), **phone)
    settle(page)
    if then:
        then(page)
    page.wait_for_timeout(200)
    return page


if __name__ == "__main__":
    photograph(Path(sys.argv[1]), sys.argv[2:], SCREENS, bring)
