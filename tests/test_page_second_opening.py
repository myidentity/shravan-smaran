"""Opening the second book at "/": its own first screen or "Where were we?", straight into it from a row that was found, and what stands there while only the server knows her place in it."""

import pytest

from tests.page_alone_browser import alone, browser, everything, has, opens, seen, tap  # noqa: F401
from tests.page_alone_texts import a_book, a_second
from tests.page_browser import wait_for
from tests.page_cards_server import NIGHT
from tests.page_letters_end_screens import of_a_club
from tests.page_second_book import FIRST_BOOK, ROW, SECOND_BOOK
from tests.page_second_browser import covers
from tests.page_second_screens import MANY, START, made_up
from tests.page_server import FIRST
from tests.page_shelf_screens import books, says, to_the_shelf
from tests.phone import words_in

pytestmark = pytest.mark.browser
CODES = pytest.mark.parametrize("code", ["en", "kn"])
LAST = START + MANY - 1
STANDS = """() => {
  const [edge, reader, cover] = [".crown .edge", ".wall .lean", ".wall .stands"].map((one) => document.querySelector(one).getBoundingClientRect());
  return { edge: edge.bottom, reader: [reader.top, reader.width], cover: [cover.top, cover.width] };
}"""  # where each begins, and how wide it is


@pytest.fixture(autouse=True)
def long(alone):  # noqa: F811
    alone.read(a_book())
    made_up(alone)


def told(alone, *kinds):  # noqa: F811
    return [{name: value for name, value in message.items() if name != "n"} for message in alone.heard if message["t"] in kinds]


def found(page, server, *names):
    """She asks the shelf, and these are brought."""
    server.brings = books("en", *names)
    to_the_shelf(page)
    says(page, "a ghost")
    page.wait_for_selector(".three-found")


# Its first screen


@CODES
def test_its_first_screen_is_the_books_own(alone, opens, code):  # noqa: F811
    page = opens(locale=f"{code}-IN")
    to_the_shelf(page)
    tap(page, "open_book", SECOND_BOOK)
    page.wait_for_selector("[data-press=begin]")
    title, writer, words = ROW.name[code], ROW.writer[code], words_in(code)
    label = {"en": f"{title}, by {writer}", "kn": f"{title}, {writer}"}[code]
    assert page.locator(".wall .stands").get_attribute("aria-label") == label and covers(page) == ["second"]
    wait_for(page, lambda: alone.of_the_second_asked == [code] and {"en": "The white house", "kn": "ಬಿಳಿ ಮನೆ"}[code] in page.locator(".meta").inner_text())
    meta = page.locator(".meta").inner_text()
    assert words["alone"]["nights"][0] in meta and words["alone"]["minutes"].format(n={"en": 8, "kn": 9}[code]) in meta and page.locator(".about").inner_text() == ROW.says[code]
    assert page.locator("[data-press=begin]").count() == 2 and page.locator(".with-others").count() == 0, "a club reads the first book"


@CODES
def test_whoever_reads_and_the_cover_stand_there_on_every_height_that_a_phone_leaves_a_page(alone, opens, code):  # noqa: F811
    """What another book is takes two rows, and from 741 dots on the headline is larger: there both were drawn too large for what was left, and so not at all."""
    page = opens(locale=f"{code}-IN")
    to_the_shelf(page)
    tap(page, "open_book", SECOND_BOOK)
    page.wait_for_selector("[data-press=begin]")
    wait_for(page, lambda: page.locator(".meta").inner_text().count("\n") >= 2)
    for wide in (390, 412):
        for high in (664, 700, 740, 741, 760, 780, 800, 820, 844, 900):
            page.set_viewport_size({"width": wide, "height": high})
            page.wait_for_timeout(120)
            found = page.evaluate(STANDS)
            assert found["edge"] - 8 <= found["reader"][0] and found["edge"] - 8 <= found["cover"][0], (wide, high, found)
            assert found["reader"][1] >= 55 and found["cover"][1] >= 45, (wide, high, found)


HOW_WIDE = """() => [[".lean", ".stands"].map((one) => { const its = document.querySelector(`.wall ${one}`); return getComputedStyle(its).display === "none" ? null : its.offsetWidth; }),
  document.querySelector("#app").style.getPropertyValue("--smaller")]"""  # as each is drawn, before it is made smaller; and how much smaller


@CODES
def test_the_first_books_screen_keeps_its_two_as_large_as_they_are_or_has_neither(alone, opens, code):  # noqa: F811
    """What another book is takes a row more, and there they are drawn smaller before they go. Of the first one that never holds."""
    page = in_a_club = opens(locale=f"{code}-IN", script=of_a_club())  # there no line to others stands under the presses, which has sizes of its own
    page.wait_for_selector("[data-press=begin]")
    wait_for(page, lambda: page.locator(".meta").inner_text().count("\n") >= 2)

    def found(high):
        page.set_viewport_size({"width": 390, "height": high})
        page.wait_for_timeout(150)
        return page.evaluate(HOW_WIDE)

    assert {high: found(high) for high in (664, 740, 844)} == {664: [[133, 110], ""], 740: [[148, 122], ""], 844: [[164, 122], ""]}
    in_a_club.close()
    page = opens(locale=f"{code}-IN")
    page.wait_for_selector("[data-press=begin]")
    wait_for(page, lambda: page.locator(".meta").inner_text().count("\n") >= 2)
    assert {high: found(high) for high in (640, 664, 740, 844)} == {640: [[None, None], ""], 664: [{"en": [102, 89], "kn": [94, 76]}[code], ""], 740: [[114, 99], ""], 844: [[130, 113], ""]}
    to_the_shelf(page)
    tap(page, "open_book", SECOND_BOOK)
    page.wait_for_selector(".of-another [data-press=begin]")
    wait_for(page, lambda: page.locator(".meta").inner_text().count("\n") >= 2)
    (she, its), smaller = found(640)
    assert she and its and 0.5 <= float(smaller) < 1, "at the same height"


def test_its_name_and_its_cover_stand_there_before_its_lines_have_come(alone, opens):  # noqa: F811
    page = opens()
    page.context.route("**/book/*/night/**", lambda route: None)
    to_the_shelf(page)
    tap(page, "open_book", SECOND_BOOK)
    page.wait_for_selector("[data-press=begin]")
    assert covers(page) == ["second"] and page.locator(".about").inner_text() == ROW.says["en"] and "Tagore" in everything(page)
    page.wait_for_selector("text=Looking for the connection")


def test_another_language_on_it_brings_its_own_night_and_nothing_of_the_first(alone, opens):  # noqa: F811
    page = opens()
    asked = list(alone.nights_asked)
    to_the_shelf(page)
    tap(page, "open_book", SECOND_BOOK)
    tap(page, "language", "kn")
    wait_for(page, lambda: alone.of_the_second_asked == ["en", "kn"] and ROW.says["kn"] in page.locator("#app").inner_text())
    assert alone.nights_asked == asked and covers(page) == ["second"]


def test_and_so_it_is_for_whoever_is_inside_it(alone, opens):  # noqa: F811
    alone.be(line=10024, book=SECOND_BOOK).been(FIRST_BOOK, 258)
    page = opens()
    tap(page, "language", "kn")
    wait_for(page, lambda: alone.you["language"] == "kn" and "ಎಲ್ಲಿಗೆ ಬಂದಿದ್ದೆವು?" in page.locator("#app").inner_text())
    wait_for(page, lambda: alone.of_the_second_asked == ["en", "kn"] and "ಮೆಟ್ಟಿಲ" in page.locator("#app").inner_text())
    assert alone.nights_asked == [] and alone.you["line"] == 10024


def test_who_comes_to_it_from_its_end_or_from_a_text_finds_the_first_screen(alone, opens):  # noqa: F811
    """The shelf can be opened from its end: a book that is pressed there leads to that book's first screen, and the server has her at the door when it opens another."""
    alone.be(line=LAST, book=SECOND_BOOK, finished=False).been(FIRST_BOOK, 258)
    page = opens()
    tap(page, "go_on")
    page.wait_for_selector(".phone.the-end")
    tap(page, "shelf")
    tap(page, "open_book", FIRST_BOOK)
    page.wait_for_selector("text=Where were we?")
    wait_for(page, lambda: alone.you["book"] == FIRST_BOOK and alone.you["place"] == "door")
    assert [message["t"] for message in told(alone, "leave", "open_book")] == ["leave", "open_book"] and alone.you["line"] == 258
    assert alone.elsewhere[SECOND_BOOK]["line"] == LAST


def test_the_same_book_pressed_at_its_end_is_its_first_screen_too(alone, opens):  # noqa: F811
    alone.be(line=LAST, way="eye", book=SECOND_BOOK, finished=False)
    page = opens()
    tap(page, "go_on")
    page.wait_for_selector(".at-the-last-line [data-press=shelf]")
    tap(page, "shelf")
    tap(page, "open_book", SECOND_BOOK)
    page.wait_for_selector(".phone.home")
    wait_for(page, lambda: alone.you["place"] == "door")
    assert told(alone, "open_book") == []


def test_until_the_server_has_said_where_she_is_nothing_says_that_she_has_not_begun(alone, opens):  # noqa: F811
    """She is inside the second, and opens it from the shelf: this page knows only that she is."""
    alone.be(line=258).been(SECOND_BOOK, 10024)
    page = opens()
    to_the_shelf(page)
    alone.silent.add("open_book")
    push, alone._push = alone._push, _nothing
    tap(page, "open_book", SECOND_BOOK)
    wait_for(page, lambda: alone.of_the_second_asked == ["en"])
    page.wait_for_timeout(300)
    assert page.locator(".awaited").count() == 1 and not has(page, "begin") and not has(page, "go_on")
    alone._push = push
    alone.silent.clear()
    alone.tell_state()
    page.wait_for_selector("text=Where were we?")


def test_on_a_page_that_a_newer_one_has_replaced_the_press_opens_it_too(alone, opens):  # noqa: F811
    """The server says first which book she had open before: that takes nothing back."""
    alone.be(line=258)
    page = opens()
    page.wait_for_selector("[data-press=go_on]")
    alone.say({"t": "replaced"})
    page.wait_for_timeout(200)
    to_the_shelf(page)
    tap(page, "open_book", SECOND_BOOK)
    wait_for(page, lambda: alone.you["book"] == SECOND_BOOK)
    page.wait_for_timeout(1500)
    assert covers(page) == ["second"] and alone.you["book"] == SECOND_BOOK and alone.elsewhere[FIRST_BOOK]["line"] == 258
    assert [message["book"] for message in told(alone, "open_book")] == [SECOND_BOOK]


async def _nothing():
    pass


# Straight into it

GOES_ON = {"ear": "And then?", "eye": "Read on"}


@pytest.mark.parametrize("way", ["ear", "eye"])
@pytest.mark.parametrize("been", [None, 10024])
def test_from_its_row_in_an_answer_it_goes_straight_in(alone, opens, way, been):  # noqa: F811
    alone.be(line=258, way=way)
    been and alone.been(SECOND_BOOK, been)
    page = opens()
    found(page, alone, SECOND_BOOK, "gitanjali")
    begin = page.locator("[data-press=read_book]")
    assert begin.all_inner_texts() == [{None: "Begin", 10024: GOES_ON[way]}[been]] and begin.get_attribute("data-value") == SECOND_BOOK
    tap(page, "read_book")
    first = been or START
    wait_for(page, lambda: alone.you["book"] == SECOND_BOOK and alone.you["place"] == {"ear": "reading", "eye": "text"}[way])
    if way == "eye":
        page.wait_for_selector(".page [data-line]")
        page.wait_for_timeout(1300)
        assert seen(page)[0] == first, "the text opens at her line, also where only the server knew it"
    wait_for(page, lambda: alone.you["furthest"] >= first)
    assert alone.you["line"] in (first, first + 1) and told(alone, "open_book") == [] and len(told(alone, "go_on")) == 1
    assert alone.elsewhere[FIRST_BOOK] == {"line": 258, "furthest": 258, "finished": False}


@pytest.mark.parametrize("way", ["ear", "eye"])
def test_from_the_second_back_into_the_first_and_at_the_end_of_a_milestone_into_the_next(alone, opens, way):  # noqa: F811
    """She has finished Milestone One of the first book, and Two waits: the press on the shelf does not read its last line once more."""
    alone.read(a_book(), a_second())
    alone.be(line=10024, way=way, book=SECOND_BOOK).been(FIRST_BOOK, alone.last, finished=True)
    page = opens()
    found(page, alone, FIRST_BOOK)
    assert page.locator("[data-press=read_book]").inner_text() == GOES_ON[way]
    tap(page, "read_book")
    wait_for(page, lambda: alone.you["book"] == FIRST_BOOK and alone.you["line"] == alone.last + 1 and alone.you["furthest"] > alone.last)
    assert alone.elsewhere[SECOND_BOOK]["line"] == 10024


def test_who_has_never_read_here_gets_its_first_screen(alone, opens):  # noqa: F811
    for who in ("nobody", "of a club"):
        if who == "of a club":
            alone.be(line=FIRST, furthest=FIRST - 1, way=None)
        page = opens(wait="button")
        found(page, alone, SECOND_BOOK)
        assert page.locator("[data-press=read_book]").inner_text() == "Begin"
        tap(page, "read_book")
        page.wait_for_selector("[data-press=begin]")
        assert covers(page) == ["second"] and told(alone, "go_on", "begin") == [], who


def test_a_book_that_is_not_here_has_no_begin(alone, opens):  # noqa: F811
    page = opens()
    found(page, alone, "gitanjali", SECOND_BOOK)
    assert page.locator("[data-press=read_book]").evaluate_all("all => all.map((one) => one.dataset.value)") == [SECOND_BOOK]
    assert page.locator('[data-value="gitanjali"]').get_attribute("data-press") == "one_book"


def test_a_finished_one_is_not_begun_from_its_row_but_opens(alone, opens):  # noqa: F811
    alone.be(line=258).been(SECOND_BOOK, LAST, finished=True).hold(*NIGHT, due=3)
    page = opens()
    found(page, alone, SECOND_BOOK)
    assert not has(page, "read_book")
    tap(page, "open_book")
    page.wait_for_selector(".phone.home")
