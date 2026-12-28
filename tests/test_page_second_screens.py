"""Every screen of the second book holds nothing of the first, in both languages, on a high phone and on a low one: no word, no cover, no picture, no part's name, no press to people. And while the
first is open nothing of the second stands there."""

import pytest

from tests.page_alone_browser import alone, browser, opens, tap  # noqa: F401
from tests.page_alone_paper import ON_PAPER
from tests.page_alone_screens import SCREENS as OF_THE_FIRST_BOOK
from tests.page_alone_texts import a_book
from tests.page_browser import LOW, wait_for
from tests.page_cards_server import NIGHT
from tests.page_letters_end_screens import of_a_club
from tests.page_second_book import FIRST_BOOK, SECOND_BOOK
from tests.page_second_browser import covers, holds_nothing_of_the_first, holds_nothing_of_the_second, presses
from tests.page_second_screens import INSIDE, OF_THE_BOOK, READING, bring
from tests.test_page_alone_walk_through import FITS, KEYBOARD

pytestmark = pytest.mark.browser
CODES = pytest.mark.parametrize("code", ["en", "kn"])
WITH_A_COVER = {"its_first_screen", "where_were_we", "answered", "the_back_of_its_card", "no_cards_yet", "its_cards_are_done", "what_goes_on_it"}
AS_ELSEWHERE = {"what_she_kept", "what_goes_on_it", "its_lines_do_not_come", "the_back_of_its_card"}  # their presses stand where no other screen's do


@CODES
@pytest.mark.parametrize("name", OF_THE_BOOK)
def test_nothing_of_the_first_stands_there(alone, opens, name, code):  # noqa: F811
    """Also on the phone of somebody whose club writes letters."""
    page = bring(name, alone, code, opens, itself=False, script=of_a_club(wrote=True))
    holds_nothing_of_the_first(page)
    assert (covers(page) == ["second"]) == (name in WITH_A_COVER)
    assert alone.nights_asked == [] or name in ("its_first_screen", "its_lines_do_not_come", "begun_and_its_lines_do_not_come"), "nor is a line of it fetched"
    if name in READING:
        assert presses(page) == READING[name]
    for size in (None, LOW):
        if size:
            page.set_viewport_size({"width": size[0], "height": size[1]})
            page.evaluate(KEYBOARD)
            page.wait_for_timeout(150)
        if name in READING:
            assert page.evaluate(ON_PAPER) == []
        elif name not in AS_ELSEWHERE:
            assert page.evaluate(FITS) == []


def test_no_picture_of_it_is_seen_before_its_line(alone, opens):  # noqa: F811
    """Its pictures begin at 10001, 10003, 10005 (the second one comes back at 10006) and 10008."""
    alone.be(line=10003, furthest=10003, book=SECOND_BOOK)
    page = opens()
    tap(page, "go_on")
    seen = {}
    for _ in range(40):
        line = page.locator(".now").get_attribute("data-key")
        seen.setdefault(int(line), set()).update(page.locator(".pic.in").evaluate_all("all => all.map((one) => one.dataset.key.split('/').at(-1))"))
        if int(line) >= 10008:
            break
        page.wait_for_timeout(120)
    begins = {"01.webp": 10001, "02.webp": 10003, "03.webp": 10005, "04.webp": 10008}
    assert all(begins[name] <= line for line, names in seen.items() for name in names) and {"02.webp", "03.webp"} <= set().union(*seen.values())


@pytest.mark.parametrize("name", ["next_day", "listening", "stopped", "reading_myself", "the_end", "finished", "asked_on_the_page"])
def test_while_the_first_is_open_nothing_of_the_second_stands_there(alone, opens, name):  # noqa: F811
    """She has been in the second, and has finished it."""
    alone.read(a_book())
    then = OF_THE_FIRST_BOOK[name](alone, "en")
    alone.been(SECOND_BOOK, 10020, finished=True)
    page = opens()
    then and then(page)
    page.wait_for_timeout(200)
    holds_nothing_of_the_second(page)
    assert alone.of_the_second_asked == []


ALL_OF_IT = """() => { const app = document.getElementById("app").cloneNode(true);
  for (const image of app.querySelectorAll("img")) image.removeAttribute("src"); // each visit has its own address for the same picture
  return app.innerHTML; }"""


@pytest.mark.parametrize("name", ["first_screen", "next_day", "listening", "stopped", "reading_myself", "the_end", "finished", "asked_on_the_page"])
def test_who_never_opens_the_second_finds_every_screen_of_the_first_as_if_it_were_not_here(alone, opens, name):  # noqa: F811
    """To the letter, with every drawing and every press."""
    found = []
    for is_here in (True, False):
        alone.read(a_book())
        if not is_here:
            alone.read_second(None, None)
        alone.asks = 40
        then = OF_THE_FIRST_BOOK[name](alone, "en")
        page = opens(known=alone.you is not None)
        then and then(page)
        page.wait_for_timeout(700)
        found.append(page.evaluate(ALL_OF_IT))
        page.close()  # the stand-in tells every open page everything, and the first one would take the second out of its question
    assert found[0] == found[1] and len(found[0]) > 1000


@CODES
def test_from_one_into_the_other_the_old_nights_lines_are_gone_with_the_press(alone, opens, code):  # noqa: F811
    """The other one's lines are long on their way: what stands there meanwhile is of neither book, and it says that the connection is looked for."""
    alone.read(a_book())
    alone.be(code, line=INSIDE, book=SECOND_BOOK).been(FIRST_BOOK, 258).hold(*NIGHT, due=3)
    page = opens(locale=f"{code}-IN")
    held = []
    page.context.route(f"**/night/{code}.json", lambda route: held.append(route))
    tap(page, "shelf")
    tap(page, "open_book", FIRST_BOOK)
    page.wait_for_selector(".awaited .seeking")
    holds_nothing_of_the_second(page)
    holds_nothing_of_the_first(page)
    assert "shelf" in presses(page), "and she can go back"
    held[0].continue_()
    page.wait_for_selector("[data-press=go_on]")
    wait_for(page, lambda: covers(page) == ["first"])
    holds_nothing_of_the_second(page)
