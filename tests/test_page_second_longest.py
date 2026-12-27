"""The longest line of the second book stands whole on a low phone, in both languages and wherever a line stands: read to her, stopped, "Where were we?", in the text. Of the book itself: line 10028."""

import pytest

from tests.page_alone_browser import alone, browser, opens, scroll_to, tap  # noqa: F401
from tests.page_alone_paper import ON_PAPER
from tests.page_browser import settle
from tests.page_second_book import SECOND_BOOK
from tests.page_second_screens import the_book_itself
from tests.test_page_alone_walk_through import FITS

pytestmark = pytest.mark.browser
CODES = pytest.mark.parametrize("code", ["en", "kn"])
SIZES = pytest.mark.parametrize("size", [(390, 844), (390, 664)], ids=["844", "664"])
LONGEST = 10028
MANY_LETTERS = {"en": 280, "kn": 230}  # it has more than so many
WHOLE = """(words) => { const box = (one) => one.getBoundingClientRect(), wall = document.querySelector(".wall"), b = box(words), tree = document.querySelector(".crown .edge");
  const top = tree ? box(tree).bottom : box(document.querySelector(".crown")).bottom - 8, low = wall.contains(words) ? box(wall).bottom : box(wall).top;
  return { over: b.top < top - 2, under: b.bottom > low + 1, cut: words.scrollHeight > words.clientHeight + 2 && getComputedStyle(words).display !== "inline", shown: b.height > 0 }; }"""
IS_WHOLE = {"over": False, "under": False, "cut": False, "shown": True}


def at_it(alone, opens, code, size, way="ear"):  # noqa: F811
    the_book_itself(alone)
    lines = alone.second_nights[code]["lines"]
    assert max(lines, key=lambda number: len(lines[number])) == str(LONGEST) and len(lines[str(LONGEST)]) > MANY_LETTERS[code]
    alone.be(code, line=LONGEST, way=way, book=SECOND_BOOK)
    page = opens(size=size, locale=f"{code}-IN")
    settle(page)
    return page, lines[str(LONGEST)]


def is_whole(page, where, words):
    line = page.locator(where)
    assert line.text_content() == words and line.evaluate(WHOLE) == IS_WHOLE


@CODES
@SIZES
def test_where_were_we(alone, opens, code, size):  # noqa: F811
    page, words = at_it(alone, opens, code, size)
    is_whole(page, f'.own-words[data-key="{LONGEST}"]', words)
    assert page.evaluate(FITS) == []


@CODES
@SIZES
def test_read_to_her_and_stopped(alone, opens, code, size):  # noqa: F811
    page, words = at_it(alone, opens, code, size)
    tap(page, "go_on")
    page.wait_for_selector(".pic.in img")
    page.wait_for_timeout(300)
    is_whole(page, ".now b", words)
    assert page.evaluate(ON_PAPER) == []
    tap(page, "pause")
    page.wait_for_selector(".place-kept")
    page.wait_for_timeout(300)
    is_whole(page, ".now b", words)
    assert page.evaluate(ON_PAPER) == []


@CODES
def test_in_the_text_it_stands_between_the_top_and_the_panel(alone, opens, code):  # noqa: F811
    page, words = at_it(alone, opens, code, (390, 664), "eye")
    tap(page, "go_on")
    page.wait_for_selector(".page")
    scroll_to(page, LONGEST)
    is_whole(page, f'[data-line="{LONGEST}"]', words)
