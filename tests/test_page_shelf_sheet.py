"""The small sheet of a book that is not here, and the way back from it: to her place on the shelf, to the pixel, or to the books that were found."""

import pytest

from book.shelf import load_shelf
from tests.back_key import COUNTS, back_key, is_left_by_the_next
from tests.page_alone_browser import alone, browser, has, opens, tap  # noqa: F401
from tests.page_browser import LOW, settle
from tests.page_shelf_screens import LONGEST_NAME, books, opens_the_sheet, says, to_the_shelf

pytestmark = pytest.mark.browser
PLACE = "document.querySelector('.rolls').scrollTop"
WAYS = {"arrow": "button.round", "words": ".wall [data-press=back_to_shelf]"}


def goes_back(page, way):
    if way == "key":
        return back_key(page)
    page.wait_for_timeout(850)
    return page.locator(WAYS[way]).click()


@pytest.mark.parametrize("code", ["en", "kn"])
def test_it_says_what_the_book_is_who_wrote_it_when_and_that_it_is_not_here(alone, opens, code):  # noqa: F811
    page = opens(locale=f"{code}-IN")
    to_the_shelf(page)
    opens_the_sheet(page, LONGEST_NAME)
    book = next(one for one in load_shelf().books if one.id == LONGEST_NAME)
    wall = page.locator(".wall")
    assert wall.locator("h1").inner_text() == book.name[code] and wall.locator(".about").inner_text() == book.says[code]
    said = wall.locator(".of-whom span, .of-whom b").all_inner_texts()
    assert said == [book.writer[code], book.years[code], {"en": "Written in Gujarati", "kn": "ಗುಜರಾತಿಯಲ್ಲಿ ಬರೆದದ್ದು"}[code], {"en": "is not here yet", "kn": "ಇನ್ನೂ ಬಂದಿಲ್ಲ"}[code]]
    assert wall.locator(".stands .stood").is_visible() and page.locator("button").count() == 2, "the arrow and one press in words"


@pytest.mark.parametrize("way", ["arrow", "words", "key"])
@pytest.mark.parametrize("size", [(390, 844), LOW], ids=["844", "664"])
def test_the_way_back_leads_to_her_place_on_the_shelf_to_the_pixel(alone, opens, way, size):  # noqa: F811
    page = opens(size=size, script=COUNTS)
    settle(page)
    to_the_shelf(page)
    page.locator(".mood textarea").fill("something that takes two rows of the field, or even three")
    for name in ("mansarovar", "indulekha"):
        place = opens_the_sheet(page, name)
        assert place > 100, "she has moved the shelf"
        goes_back(page, way)
        page.wait_for_selector(".books")
        page.wait_for_timeout(100)
        assert page.evaluate(PLACE) == place and page.locator(f'[data-value="{name}"]').is_visible()


@pytest.mark.parametrize("way", ["arrow", "words", "key"])
def test_from_one_that_was_found_it_leads_back_to_those_that_were_found(alone, opens, way):  # noqa: F811
    alone.brings = books("en", "shyamchi_aai", "hungry_stones", "gitanjali")
    page = opens(size=LOW, script=COUNTS)
    settle(page)
    to_the_shelf(page)
    says(page, "a ghost")
    page.wait_for_selector(".three-found")
    place = opens_the_sheet(page, "gitanjali")
    goes_back(page, way)
    page.wait_for_selector(".three-found")
    assert page.locator(".three-found li").count() == 3 and page.locator("textarea").input_value() == "a ghost"
    assert page.evaluate(PLACE) == place and len(alone.said("ask_shelf")) == 1
    back_key(page)
    page.wait_for_selector(".books")
    assert is_left_by_the_next(page)


def test_a_book_that_is_not_here_opens_no_line_and_no_sound(alone, opens):  # noqa: F811
    page = opens()
    to_the_shelf(page)
    before = list(alone.nights_asked)
    opens_the_sheet(page, "godaan")
    page.wait_for_timeout(300)
    assert alone.nights_asked == before and not has(page, "begin") and page.locator(".lamp-on, .page, .words").count() == 0
    assert page.evaluate("sounds.every((sound) => sound.paused)") and {message["t"] for message in alone.heard} == {"hello"}


def test_after_the_foot_has_led_away_the_shelf_begins_at_its_top(alone, opens):  # noqa: F811
    page = opens()
    to_the_shelf(page)
    page.evaluate(f"{PLACE} = 500")
    page.wait_for_timeout(100)
    tap(page, "cards")
    page.wait_for_selector(".tabs [data-press=cards][aria-current]")
    to_the_shelf(page)
    assert page.evaluate(PLACE) == 0
