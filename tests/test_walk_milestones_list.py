"""From the middle of a second milestone back to the first and on again where she was, in each of the three books, through the real page and the real server with a made-up Sarvam: she reads the first to its end
and on into the second, stops, presses the milestone's name, opens the first once more, and finds the second where she left it. Every step pressed and the page never loaded again."""

import sqlite3

import pytest

from tests.back_key import back_key
from tests.made_night import FIRST, LAST, TWO_FIRST
from tests.made_stones import KEY as STONES
from tests.made_stones import ONES_FIRST, ONES_LAST
from tests.made_stones import TWOS_FIRST as STONES_TWO
from tests.made_third import KEY as KOTI
from tests.made_third import THIRDS_FIRST, THIRDS_LAST, TWOS_FIRST
from tests.page_alone_browser import STILL, scroll_to, tap
from tests.page_browser import browser, wait_for  # noqa: F401
from tests.phone import words_in
from tests.test_page_milestones_list import LIST, rows
from tests.test_walk_stones_two import opens as opens_the_stones  # noqa: F401
from tests.test_walk_third_book import opens, reads_down_to  # noqa: F401

pytestmark = pytest.mark.browser
BOOKS = {"shyam": (FIRST, LAST, TWO_FIRST), STONES: (ONES_FIRST, ONES_LAST, STONES_TWO), KOTI: (THIRDS_FIRST, THIRDS_LAST, TWOS_FIRST)}


@pytest.fixture
def nights():
    return 2


def hers(app, book):
    """(line, furthest) in this book, and all that she has: the rows of her cards, and of what she asked."""
    first = BOOKS[book][0]
    with sqlite3.connect(app.folder / "club.db") as db:
        place = db.execute("SELECT line, furthest FROM people WHERE id = ?" if book == "shyam" else f"SELECT line, furthest FROM places WHERE book = {first // 10000 + 1} AND person = ?", (app.her["id"],)).fetchone()
        return place, [db.execute(f"SELECT * FROM {table}").fetchall() for table in ("my_cards", "questions")]


def walks(app, book, way):
    code, (first, last, twos), loaded = app.code, BOOKS[book], []
    page, words = app.open(), words_in(code)
    page.set_viewport_size({"width": 390, "height": 844})
    page.on("domcontentloaded", lambda page: loaded.append(page.url))
    reached = lambda: hers(app, book)[0][1]  # noqa: E731

    # Through the first milestone and into the second.
    if book != "shyam":
        tap(page, "shelf")
        page.wait_for_selector(".books li")
        tap(page, "open_book", book)
        page.wait_for_selector("[data-press=begin]")
    tap(page, "begin", way)
    if way == "eye":
        page.wait_for_selector(".page [data-line]")
        page.wait_for_timeout(STILL)
        if last - first > 20:
            scroll_to(page, last)
            tap(page, "read_far")
        else:
            reads_down_to(page, last)
        page.wait_for_selector(f'[data-line="{twos}"]', timeout=15000)
        reads_down_to(page, twos + 2)
    wait_for(page, lambda: app.her and hers(app, book)[0] and reached() >= twos + 2, seconds=40)
    tap(page, "leave")
    page.wait_for_selector(".in-mid-night")

    # The list, closed once by the phone's own key, and nothing has changed.
    (line, furthest), hers_before = hers(app, book)
    assert line >= twos and page.locator("button[data-press=milestones]").inner_text().strip() == words["alone"]["nights"][1]
    tap(page, "milestones")
    page.wait_for_selector(LIST)
    assert [(press, value) for _, press, value in rows(page)] == [("restart", "1"), ("go_on", None), (None, None)]
    back_key(page)
    page.wait_for_selector(".in-mid-night")
    assert hers(app, book) == ((line, furthest), hers_before)

    # The first one once more, from its first line.
    tap(page, "milestones")
    tap(page, "restart", 1)
    wait_for(page, lambda: app.her["place"] == ("reading" if way == "ear" else "text") and hers(app, book)[0][0] < twos)
    page.wait_for_selector(".phone.sheet" if way == "ear" else f'.page [data-line="{first}"]')
    tap(page, "leave")
    page.wait_for_selector(".phone.home")
    place, now = hers(app, book)
    assert place[0] <= last and place[1] == furthest and now == hers_before, "what she has reached, her cards and her questions stay"

    # And on in the second, where she was.
    assert page.locator(".nights li:nth-child(2) .does").inner_text() == (words["alone"]["and_then"] if way == "ear" else words["letters"]["read_on"])
    tap(page, "go_on", 2)
    wait_for(page, lambda: hers(app, book)[0][0] >= furthest)
    page.wait_for_selector(".sheet .now" if way == "ear" else f'.page [data-line="{furthest}"]')
    assert app.her["place"] == ("reading" if way == "ear" else "text") and loaded == []


@pytest.mark.parametrize(("book", "code", "way"), [("shyam", "en", "ear"), ("shyam", "kn", "eye"), (KOTI, "kn", "ear"), (KOTI, "en", "eye")])
def test_from_the_middle_of_two_back_to_one_and_on_again(opens, book, code, way):  # noqa: F811
    walks(opens(code), book, way)


@pytest.mark.parametrize(("code", "way"), [("en", "ear"), ("kn", "eye")])
def test_the_same_in_the_hungry_stones(opens_the_stones, code, way):  # noqa: F811
    walks(opens_the_stones(code), STONES, way)
