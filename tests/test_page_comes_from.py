"""Where a book comes from, on its own first screen: one quiet line that says which printing it is, and behind it a small sheet that says the rest. Only for a book whose row says it."""

import pytest

from tests.back_key import back_key
from tests.page_alone_browser import alone, browser, everything, has, opens, tap  # noqa: F401
from tests.page_alone_texts import a_book
from tests.page_browser import wait_for
from tests.page_printed import COMES_FROM, printed
from tests.page_second_book import FIRST_BOOK, ROW, SECOND_BOOK
from tests.page_second_browser import covers, presses
from tests.page_second_screens import made_up
from tests.page_shelf_screens import to_the_shelf
from tests.test_page_alone_walk_through import FITS, KANNADA, LATIN
from tests.test_page_second_opening import STANDS

pytestmark = pytest.mark.browser
CODES = pytest.mark.parametrize("code", ["en", "kn"])
SIZES = [(390, 844), (390, 664), (360, 640), (320, 568)]
ITS_LINE = "button[data-press=comes_from]"


@pytest.fixture(autouse=True)
def long(alone):  # noqa: F811
    alone.read(a_book())
    made_up(alone)


def at_its_first_screen(alone, opens, code="en", **phone):  # noqa: F811
    printed(alone)
    page = opens(locale=f"{code}-IN", **phone)
    to_the_shelf(page)
    tap(page, "open_book", SECOND_BOOK)
    page.wait_for_selector(ITS_LINE)
    wait_for(page, lambda: page.locator(".meta").inner_text().count("\n") >= 2)
    return page


@CODES
def test_one_line_says_the_printing_and_opens_all_of_it(alone, opens, code):  # noqa: F811
    page = at_its_first_screen(alone, opens, code)
    before = everything(page)
    assert page.locator(ITS_LINE).inner_text() == COMES_FROM[code]["short"]
    tap(page, "comes_from")
    page.wait_for_selector(".whence")
    assert page.locator(".whence h1").inner_text() == ROW.name[code] and page.locator(".whence .about").all_inner_texts() == COMES_FROM[code]["says"]
    assert covers(page) == ["second"] and presses(page) == "put_away put_away" and not {"en": KANNADA, "kn": LATIN}[code].search(everything(page))
    for out in (lambda: tap(page, "put_away"), lambda: (page.wait_for_timeout(850), page.locator(".whence .main").click()), lambda: back_key(page)):
        if not page.locator(".whence").count():
            tap(page, "comes_from")
            page.wait_for_selector(".whence")
        out()
        page.wait_for_selector(ITS_LINE)
        assert everything(page) == before and page.locator(".whence").count() == 0
    assert alone.you is None and [message["t"] for message in alone.heard if message["t"] in ("begin", "open_book")] == [], "nobody is made a person by reading it"


@CODES
def test_a_book_without_such_words_shows_nothing_new(alone, opens, code):  # noqa: F811
    page = opens(locale=f"{code}-IN")
    page.wait_for_selector("[data-press=begin]")
    assert page.locator(ITS_LINE).count() == 0
    to_the_shelf(page)
    tap(page, "open_book", SECOND_BOOK)
    page.wait_for_selector(".of-another [data-press=begin]")
    wait_for(page, lambda: page.locator(".meta").inner_text().count("\n") >= 2)
    assert page.locator(ITS_LINE).count() == 0 and "1924" not in everything(page)


def test_it_stands_on_the_first_screen_alone_and_goes_with_the_book(alone, opens):  # noqa: F811
    """Not on that of another book which is opened after it, nor over the book once it is read."""
    page = at_its_first_screen(alone, opens)
    tap(page, "begin", "ear")
    wait_for(page, lambda: alone.you and alone.you["place"] == "reading")
    tap(page, "leave")
    page.wait_for_selector("text=Where were we?")
    assert not has(page, "comes_from")
    to_the_shelf(page)
    tap(page, "open_book", FIRST_BOOK)
    page.wait_for_selector("[data-press=begin]")
    assert not has(page, "comes_from")


@CODES
def test_the_first_screen_and_the_sheet_have_room_on_every_phone(alone, opens, code):  # noqa: F811
    page = at_its_first_screen(alone, opens, code)

    def faults():
        found = {}
        for wide, high in SIZES:
            page.set_viewport_size({"width": wide, "height": high})
            page.wait_for_timeout(200)
            found[wide, high] = [*page.evaluate(FITS), *page.evaluate(OVER_EACH_OTHER)]
        return {size: some for size, some in found.items() if some}

    assert faults() == {}
    assert page.locator(ITS_LINE).is_visible(), "also on the lowest, where what the book is has no room"
    page.set_viewport_size({"width": 390, "height": 844})
    tap(page, "comes_from")
    page.wait_for_selector(".whence")
    assert faults() == {}


OVER_EACH_OTHER = """() => {
  const all = [...document.querySelectorAll(".wall > :is(p, h1), .wall > .comes-from u, .wall .foot button, .tabs")].map((one) => [one.className || one.dataset.press || one.tagName, one.getBoundingClientRect()]).filter(([, { height }]) => height);
  const press = document.querySelector(".comes-from")?.getBoundingClientRect(), others = [...document.querySelectorAll(".wall .foot button")].map((one) => one.getBoundingClientRect());
  return [...all.flatMap(([name, a], k) => all.slice(k + 1).filter(([, b]) => a.top < b.bottom - 1 && b.top < a.bottom - 1 && a.left < b.right && b.left < a.right).map(([other]) => `${name} over ${other}`)),
    ...others.filter(({ top }) => press && press.bottom > top + 0.5).map(() => "its line lies over a press")];
}"""


@CODES
def test_whoever_reads_and_the_cover_stand_there_all_the_same(alone, opens, code):  # noqa: F811
    page = at_its_first_screen(alone, opens, code)
    for wide in (390, 412):
        for high in (664, 700, 740, 741, 760, 780, 800, 820, 844, 900):
            page.set_viewport_size({"width": wide, "height": high})
            page.wait_for_timeout(120)
            found = page.evaluate(STANDS)
            assert found["edge"] - 8 <= found["reader"][0] and found["edge"] - 8 <= found["cover"][0], (wide, high, found)
            assert found["reader"][1] >= 55 and found["cover"][1] >= 45, (wide, high, found)
