"""The screens of the book inside Night Two, and how a page is brought to them: of the book itself, its lines and its pictures.

    PICTURES=1 python -m tests.page_nights_screens <folder> [a part of a name, or =name ...]
"""

import sys
from pathlib import Path

from tests.page_alone_book import the_book
from tests.page_alone_browser import scroll_to
from tests.page_alone_photographs import photograph
from tests.page_browser import settle
from tests.page_cards_server import NIGHT, NIGHT_TWO

LATER = {"due": 3}
THE_LAMP, THE_CHILD, THE_LONGEST = 382, 454, 447  # what the lighthouse does; what his mother did; more words than any other line of it


def _tap(page, name, value=None):
    more = f'[data-value="{value}"]' if value else ""
    button = page.locator(f'button[data-press="{name}"]{more}').first
    button.wait_for()
    page.wait_for_timeout(850)
    button.click()


def _at(server, code, line, way="ear"):
    server.be(code, line=line, way=way).hold(*NIGHT, **LATER)
    return lambda page: _tap(page, "go_on")


def _last(server):
    return server.book.numbered(2).last


def begun(server, code):
    server.be(code, line=server.last).hold(*NIGHT, **LATER)
    return lambda page: _tap(page, "go_on", 2)


def at_the_lamp(server, code):
    return _at(server, code, THE_LAMP)


def at_the_child(server, code):
    return _at(server, code, THE_CHILD)


def at_its_longest_line(server, code):
    return _at(server, code, THE_LONGEST)


def stopped(server, code):
    go = at_the_lamp(server, code)
    return lambda page: (go(page), _tap(page, "pause"))


def where_were_we(server, code):
    _at(server, code, THE_LAMP)


def the_milestones(server, code):
    """Behind the milestone's name on "Where were we?"."""
    where_were_we(server, code)
    return lambda page: (_tap(page, "milestones"), page.wait_for_selector(".milestones"))


def read_by_herself(server, code):
    server.be(code, line=server.last, way="eye").hold(*NIGHT, **LATER)
    return lambda page: (_tap(page, "go_on", 2), page.wait_for_selector(".plate img"))


def read_to_the_lamp(server, code):
    go = _at(server, code, THE_LAMP, "eye")
    return lambda page: (go(page), page.wait_for_selector(".page"), settle(page), scroll_to(page, THE_LAMP - 2), page.wait_for_selector(".plate img"))


def _its_lines_do_not_come(server, code, way):
    server.be(code, line=server.last, way=way).hold(*NIGHT, **LATER)

    def go(page):
        page.context.route("**/night/2/*.json", lambda route: route.fulfill(status=503))
        _tap(page, "go_on", 2)
        page.wait_for_selector(".seeking")

    return go


def its_lines_do_not_come(server, code):
    return _its_lines_do_not_come(server, code, "ear")


def its_lines_do_not_come_by_eye(server, code):
    return _its_lines_do_not_come(server, code, "eye")


def its_end(server, code):
    server.be(code, line=_last(server), finished=False).hold(*NIGHT, *NIGHT_TWO, **LATER)
    return lambda page: (_tap(page, "go_on"), page.wait_for_selector(".phone.the-end"))


def its_end_by_eye(server, code):
    server.be(code, line=_last(server), way="eye", finished=False).hold(*NIGHT, **LATER).hold(*NIGHT_TWO, new=True)
    return lambda page: (_tap(page, "go_on"), page.wait_for_selector(".page"), page.wait_for_selector(".wall [data-press=cards]"))


SCREENS = {one.__name__: one for one in (
    begun, at_the_lamp, at_the_child, at_its_longest_line, stopped, where_were_we, the_milestones, read_by_herself, read_to_the_lamp, its_lines_do_not_come, its_lines_do_not_come_by_eye, its_end,
    its_end_by_eye,
)}  # fmt: skip


def bring(name, server, code, opens, **phone):
    server.speaks(code)
    the_book(server)
    then = SCREENS[name](server, code)
    page = opens(locale=f"{code}-IN", **phone)
    settle(page)
    if then:
        then(page)
    page.wait_for_timeout(400)
    return page


if __name__ == "__main__":
    photograph(Path(sys.argv[1]), sys.argv[2:], SCREENS, bring)
