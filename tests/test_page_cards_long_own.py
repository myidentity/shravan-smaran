"""A card of what somebody asked may be of any length: smaller letters first, then the words scroll, and the presses never move."""

import pytest

from book.night import PARTS
from tests.page_alone_browser import alone, browser, opens, tap  # noqa: F401
from tests.page_browser import LOW, PHONE
from tests.page_cards_screens import long_question
from tests.page_cards_server import NIGHT

pytestmark = pytest.mark.browser
CODES = pytest.mark.parametrize("code", ["en", "kn"])


@CODES
@pytest.mark.parametrize("size", [LOW, PHONE])
@pytest.mark.parametrize(("asked", "answered", "sentence"), [(20, 60, 60), (60, 100, 88), (140, 260, 88), (300, 400, 88)])
def test_what_she_asked_may_be_of_any_length(asked, answered, sentence, size, code, alone, opens):
    """The presses stand where they always stand. Whatever has no room can be scrolled to; only the longest needs it."""
    alone.be(code, line=PARTS[2].start + 3).hold(NIGHT[0], long_question(asked, answered, sentence))
    page = opens(size=size, locale=f"{code}-IN")
    tap(page, "cards")
    stands = {}
    for turn, card in (("night", ".keep"), ("own", ".runs")):
        page.wait_for_selector(card)
        front = page.locator("button.main").bounding_box()["y"]
        tap(page, "show")
        page.wait_for_selector(".even")
        stands[turn] = front, page.locator(".even").bounding_box()["y"]
        if turn == "own":
            break
        tap(page, "remembered")
        page.wait_for_selector(".runs")
        scrolls = page.evaluate("(() => { const runs = document.querySelector('.runs'); return runs.scrollHeight > runs.clientHeight + 1; })()")
        assert not scrolls or asked == 300, "a question alone fits"
    assert stands["night"] == stands["own"]
    runs = page.evaluate("""() => { const runs = document.querySelector(".runs"), high = runs.scrollHeight - runs.clientHeight; runs.scrollTop = 1e6;
        const last = runs.querySelector(".leaf").getBoundingClientRect(); return [high > 1, last.bottom <= runs.getBoundingClientRect().bottom - 8]; }""")
    assert runs[1], "the end of the book's sentence can be reached"
    if answered <= 100:
        assert not runs[0], "and what is of usual length needs no scrolling"
    assert min(float(size[:-2]) for size in page.evaluate("[...document.querySelectorAll('.keep p')].map((one) => getComputedStyle(one).fontSize)")) >= 16
