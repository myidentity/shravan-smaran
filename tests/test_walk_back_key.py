"""The phone's own back key, through the real pages and the real server and without a reload: from a club that is started on the page, by its page and its room and her own book, back to where she
began, in both languages."""

import pytest

from server.live import Times
from tests.back_key import back_key, entries
from tests.made_call import running
from tests.starting_walk import Phone
from tests.test_walk_starting import GUEST, HOST, READER, she_starts_it
from tests.walk import browser  # noqa: F401
from tests.worker_stand_ins import Sarvam

pytestmark = pytest.mark.browser


@pytest.fixture(params=["en", "kn"])
def asha(request, tmp_path, made_night, browser):  # noqa: F811
    with running(tmp_path, made_night, lambda person: Sarvam(), times=Times(count=1.5)) as app:
        phone = Phone(browser, request.param, [HOST, GUEST, READER, "Our street"])
        phone.app = app
        yield phone
        errors = phone.errors
        phone.close()
    assert errors == []


def test_from_her_clubs_room_and_from_her_own_book_back_to_where_she_began(asha):
    page = asha.page
    asha.open(f"{asha.app.address}/")
    page.locator(".with-others").wait_for()
    asha.press("club")
    page.wait_for_url("**/club")
    link = she_starts_it_here(asha).removeprefix(asha.app.address)
    asha.press("to_our_club")
    asha.at_the_clubs_page()

    # Her room, and the key: her club's page again.
    asha.tap("come_in")
    asha.wait_until(lambda: asha.place() == "room", why="in the room")
    back_key(page)
    asha.at_the_clubs_page()
    assert page.url == asha.app.address + link
    asha.clean()

    # Her own book, a question in it, and the key, twice: the book, and its first screen.
    asha.tap_place("tab_book")
    page.wait_for_url(asha.app.address + "/")
    asha.press("begin", "eye")
    asha.wait_until(lambda: asha.place() == "text", why="the text")
    asha.press("ask")
    page.locator("textarea").wait_for()
    back_key(page)
    page.locator(".page").wait_for()
    back_key(page)
    page.locator("[data-press=go_on], [data-press=begin]").first.wait_for()
    asha.wait_until(lambda: asha.place() == "door", why="out of the book")

    # From there on it goes the way she came, one page a press.
    pages = []
    for _ in range(3):
        back_key(page)
        page.locator("button").first.wait_for()
        pages.append(page.url.removeprefix(asha.app.address))
    assert pages == [link, "/club", "/"]
    assert not [one for one in entries(page) if "#" in one]


def she_starts_it_here(asha):
    """`she_starts_it` on the page that stands there: this phone does not open it anew."""
    opened, asha.open = asha.open, lambda _: None
    try:
        return she_starts_it(asha.app, asha)
    finally:
        asha.open = opened
