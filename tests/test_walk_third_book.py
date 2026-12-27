"""From the first book into the one that was read from a scan, and back, through the real page, the real server and the real Svaram, with a made-up Sarvam: she is inside the first book, goes along the shelf,
opens the third, reads where it comes from, presses "Begin", opens the printed page and puts it away, asks what its part has told and what comes later, comes to its end, turns its cards, and finds the first book where she left it. By ear in English and by eye in Kannada,
every step pressed and the page never loaded again."""

import re
import sqlite3

import pytest

from book.shelf import load_shelf
from tests.hand import REMEMBERED, Hand
from tests.made_night import FIRST, LINES
from tests.made_third import KEY, NUMBER, THIRDS_FIRST, THIRDS_LAST, called, three_books_in, together
from tests.page_alone_browser import everything, scroll_to, seen, tap
from tests.page_browser import browser, wait_for  # noqa: F401
from tests.phone import words_in
from tests.test_walk_cards import AtNoon
from tests.test_walk_night_two import RestsOn, asks_in_writing, everything_given
from tests.test_walk_second_book import AtTheShelf
from tests.test_walk_shelf import Asked

pytestmark = pytest.mark.browser
ROW = next(book for book in load_shelf().books if book.id == KEY)
FIRST_ROW = load_shelf().books[0]
TOLD = {"en": "What pierced his foot?", "kn": "ಅವನ ಪಾದಕ್ಕೆ ಏನು ಚುಚ್ಚಿತು?"}
LATER = {"en": "Who comes to heal him?", "kn": "ಅವನನ್ನು ಗುಣಪಡಿಸಲು ಯಾರು ಬರುತ್ತಾರೆ?"}
A_LINE = 0.15  # seconds: the part takes some thirteen


class InThree(AtTheShelf):
    def in_the_third(self):
        """Her row in the table of places, or None: (line, furthest)."""
        with sqlite3.connect(self.folder / "club.db") as db:
            return db.execute("SELECT line, furthest FROM places WHERE person = ? AND book = ?", (self.her["id"], NUMBER)).fetchone()


@pytest.fixture
def nights():
    """So many milestones of the third book are here."""
    return 1


@pytest.fixture
def opens(tmp_path, browser, monkeypatch, nights):  # noqa: F811
    monkeypatch.setattr("tests.test_walk_alone.Clock", AtNoon)
    monkeypatch.setattr("tests.test_walk_alone.Sarvams", RestsOn)
    first, second, third = three_books_in(tmp_path / "books", A_LINE, nights)
    for file in first.nights[0].missing(first.ready()):  # the voices that its cards lack
        file.touch()
    there = []

    def begin(code):
        there.append(InThree(tmp_path, together(first, second, third), browser, code).__enter__())
        there[0].context.route_web_socket(re.compile(r"/ws$"), Asked(code))
        return there[0]

    yield begin
    there[0].__exit__(None, None, None)


def pictures_on(page):
    return page.locator(".pic img, .plate img").count(), page.evaluate("[...document.querySelectorAll('[data-key]')].map((one) => one.dataset.key).filter((key) => key.includes('/picture/'))")


def reads_down_to(page, last):
    """Screen by screen: the first line that does not stand there whole comes to the top. On the first screen that is the second line already, for the page of the printing stands between the two."""
    page.wait_for_selector(".page [data-line]")
    page.wait_for_timeout(1100)
    while (now := seen(page)[-1]) < last:
        scroll_to(page, now + 1)
        page.wait_for_timeout(1100)


def opens_the_old_page(app, page, book):
    """And puts it away: it is a picture of the milestone, and her place is what it was."""
    before = app.in_the_third()
    tap(page, "piece")
    page.wait_for_selector(".piece img")
    folder, name = page.locator(".piece").get_attribute("data-of").removesuffix(".webp").split("/")[-2:]
    assert (folder, name in book.nights[0].pictures().by_ear.values()) == ("night-01", True) and page.evaluate("document.querySelector('.piece img').getBoundingClientRect().width") == 780
    page.wait_for_timeout(1300)
    tap(page, "put_away")
    page.wait_for_selector(".piece", state="detached")
    assert app.in_the_third() == before


def asks_once_more(page, words):
    """On the leaf of the answer: there she types the next one."""
    tap(page, "type")
    page.locator("textarea").fill(words)
    tap(page, "send")


@pytest.mark.parametrize(("code", "way"), [("en", "ear"), ("kn", "eye")])
def test_from_the_first_book_into_the_third_to_its_end_and_back(opens, code, way):
    app = opens(code)
    page, words, third = app.open(), words_in(code), app.night.book_at(THIRDS_FIRST)
    its = third.lines(code)
    loaded = []
    page.on("domcontentloaded", lambda page: loaded.append(page.url))
    assert third.book.key == KEY and third.lines("kn")[THIRDS_FIRST].startswith("ಬಹು ಕಾಲದ ಹಿಂದೆ")

    # Inside the first book.
    tap(page, "begin", way)
    if way == "ear":
        wait_for(page, lambda: app.her and app.her["line"] >= FIRST + 2)
        tap(page, "pause")
        wait_for(page, lambda: app.her["place"] == "paused")
    else:
        page.wait_for_timeout(1300)
        wait_for(page, lambda: app.her and app.her["furthest"] > FIRST)
    tap(page, "leave")
    wait_for(page, lambda: app.her["place"] == "door")
    here = app.in_the_first()

    # The shelf: it stands there as the third, it can be opened, and "Begin" leads into it.
    tap(page, "shelf")
    page.wait_for_selector(".books li")
    assert page.locator(".books .its-book").nth(2).get_attribute("data-value") == KEY and page.locator(".books .its-book").nth(2).get_attribute("data-press") == "open_book"
    tap(page, "open_book", KEY)
    page.wait_for_selector("[data-press=begin]")
    first_screen = everything(page)
    assert ROW.says[code] in first_screen and called()[code] in first_screen and app.in_the_third() is None
    app.is_hers(page)
    tap(page, "comes_from")
    page.wait_for_selector(".whence")
    assert all(one in everything(page) for one in ROW.comes_from[code]["says"])
    tap(page, "put_away")
    page.wait_for_selector("[data-press=begin]")
    tap(page, "begin", way)
    wait_for(page, lambda: app.in_the_third() and app.in_the_third()[1] >= THIRDS_FIRST)
    assert app.her["book"] == NUMBER and app.in_the_first() == here
    if way == "ear":
        page.wait_for_selector(".pic.in img")
        wait_for(page, lambda: app.in_the_third()[0] >= THIRDS_FIRST + 8, seconds=15)
        tap(page, "pause")
        wait_for(page, lambda: app.her["place"] == "paused")
        opens_the_old_page(app, page, third)
    else:
        page.wait_for_timeout(1300)  # what stands there has counted
        opens_the_old_page(app, page, third)
        reads_down_to(page, THIRDS_FIRST + 8)
        wait_for(page, lambda: app.in_the_third()[1] >= THIRDS_FIRST + 8)
    _, keys = pictures_on(page)
    assert all(f"/book/{KEY}/picture/night-01/" in key for key in keys) and not [line for line in LINES[code].values() if line in everything(page)]

    # What the part has told, and what comes later.
    app.typed.line = 20008
    asks_in_writing(page, TOLD[code])
    page.wait_for_selector(".answer")
    assert its[20008] in page.locator(".rests, .leaf").first.inner_text(), "the book's own sentence stands under it"
    given = everything_given(app.typed)
    assert third.lines("en")[20008] in given and third.lines("en")[20050] not in given
    assert "It was written in Kannada." in given and "Shyam" not in given and "Marathi" not in given, "its own sheet goes along, and nothing of another book"
    app.typed.later = True
    asks_once_more(page, LATER[code])
    page.locator("#app").get_by_text(words["svaram"]["held"].split(".")[0]).first.wait_for()
    app.is_hers(page)

    # Its end, and its three cards.
    tap(page, "go_on")
    if way == "ear":
        wait_for(page, lambda: app.her["place"] == "ended", seconds=45)
    else:
        reads_down_to(page, THIRDS_LAST)
        wait_for(page, lambda: app.in_the_third()[1] == THIRDS_LAST)
        tap(page, "cards")
    one = words["alone"]["nights"][0]
    hand = Hand(page, code, third)
    hand.sees(hand.words["finished_night"].format(night=one))
    for card in third.numbered(1).cards():
        hand.turns_the_nights(card, 3, REMEMBERED)
    app.is_hers(page)

    # Back into the first: it stands where she left it.
    if page.locator(".phone.home").count() == 0:
        tap(page, "leave")
    page.wait_for_selector(".phone.home")
    tap(page, "shelf")
    page.wait_for_selector(".books li")
    assert page.locator(f'[data-value="{KEY}"] .lamp-on.read').count() == 1
    tap(page, "open_book", FIRST_ROW.id)
    page.wait_for_selector(".in-mid-night")
    assert LINES[code][here[0]] in everything(page) and not [line for line in its.values() if line in everything(page)]
    assert app.in_the_first() == here and app.in_the_third()[1] == THIRDS_LAST and app.her["book"] == 1 and loaded == []
    app.is_hers(page)
