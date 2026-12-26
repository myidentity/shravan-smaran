"""The shelf of books at "/": which books stand on it and what is said of each, where the one that can be read leads, and that it stands in nobody's way."""

import json
import re

import pytest

from book.shelf import load_shelf
from tests.back_key import COUNTS, is_left_by_the_next
from tests.page_alone_browser import alone, browser, has, opens, tap  # noqa: F401
from tests.page_browser import PHONE, opener, settle
from tests.page_cards_server import NIGHT
from tests.page_club_screens import stands
from tests.page_server import FIRST, PAGE, a_night
from tests.page_shelf_screens import LONGEST_NAME, opens_the_sheet, says, to_the_shelf
from tests.page_together_browser import TogetherServer
from tests.phone import words_in

pytestmark = pytest.mark.browser
CODES = pytest.mark.parametrize("code", ["en", "kn"])
STANDS_WHOLE = """() => { const foot = document.querySelector(".tabs").getBoundingClientRect().top;
  return [...document.querySelectorAll(".books li")].filter((one) => one.getBoundingClientRect().bottom <= foot).length; }"""
UNDER = {"en": "is not here yet", "kn": "ಇನ್ನೂ ಬಂದಿಲ್ಲ"}


def on_it(page):
    """Of each book in its order: its id, what a finger on it does, and what stands under it."""
    return page.evaluate(
        """() => [...document.querySelectorAll(".books .its-book")].map((one) => [one.dataset.value, one.dataset.press, [...one.querySelectorAll(".word-on > span")].map((part) => part.textContent)])"""
    )


@CODES
def test_every_book_stands_there_in_the_order_of_the_file_and_six_are_seen_whole(alone, opens, code):  # noqa: F811
    page = opens(size=(390, 844), locale=f"{code}-IN")
    settle(page)
    to_the_shelf(page)
    rows = load_shelf().books
    assert [name for name, _, _ in on_it(page)] == [book.id for book in rows]
    assert len(rows) == 20 and rows[0].id == "shyamchi_aai"
    assert page.evaluate(STANDS_WHOLE) >= 6 and page.evaluate("document.querySelector('.rolls').scrollTop") == 0
    assert page.locator(".books .stood").count() == 20, "each has its cover"


@CODES
def test_the_one_that_can_be_read_says_how_many_milestones_are_here_and_every_other_that_it_is_not(alone, opens, code):  # noqa: F811
    alone.read_second(None, None)
    page = opens(locale=f"{code}-IN")
    to_the_shelf(page)
    first, *others = on_it(page)
    language = {"en": ["Written in Marathi", "2 milestones"], "kn": ["ಮರಾಠಿಯಲ್ಲಿ ಬರೆದದ್ದು", "2 ಮೈಲಿಗಲ್ಲುಗಳು"]}[code]
    assert first == ["shyamchi_aai", "open_book", language]
    assert {press for _, press, _ in others} == {"one_book"} and {said[1] for _, _, said in others} == {UNDER[code]}
    assert page.locator(".lamp-on").count() == 1 and page.locator(".its-book:has(.lamp-on)").get_attribute("data-value") == "shyamchi_aai"


@CODES
def test_so_it_is_with_two_that_can_be_read(alone, opens, code):  # noqa: F811
    page = opens(locale=f"{code}-IN")
    to_the_shelf(page)
    first, second, *others = on_it(page)
    assert (first[:2], second[:2]) == (["shyamchi_aai", "open_book"], ["hungry_stones", "open_book"])
    assert second[2] == {"en": ["Written in Bengali", "1 milestone"], "kn": ["ಬಂಗಾಳಿಯಲ್ಲಿ ಬರೆದದ್ದು", "1 ಮೈಲಿಗಲ್ಲು"]}[code]
    assert {press for _, press, _ in others} == {"one_book"} and {said[1] for _, _, said in others} == {UNDER[code]}
    assert page.locator(".its-book:has(.lamp-on)").evaluate_all("all => all.map((one) => one.dataset.value)") == ["shyamchi_aai", "hungry_stones"]


@CODES
def test_where_one_milestone_is_here_it_says_one(alone, opens, code):  # noqa: F811
    alone.read(a_night(), second=None)
    page = opens(locale=f"{code}-IN")
    to_the_shelf(page)
    assert on_it(page)[0][2][1] == {"en": "1 milestone", "kn": "1 ಮೈಲಿಗಲ್ಲು"}[code]


def test_what_can_be_read_is_what_the_server_says_and_nothing_else(alone, opens):  # noqa: F811
    """Another book than the first: the page has no name of a book in it, and no number."""
    page = opens()
    told = load_shelf().told("en", {"godaan": 3})
    page.route("**/shelf/en.json", lambda route: route.fulfill(content_type="application/json", body=json.dumps({**told, "asks": True})))
    to_the_shelf(page)
    presses = {name: (press, said[1]) for name, press, said in on_it(page)}
    assert presses["godaan"] == ("open_book", "3 milestones") and presses["shyamchi_aai"] == ("one_book", "is not here yet")


def test_no_file_of_the_page_but_those_of_the_covers_has_the_name_of_a_book_in_it():
    names = re.compile("|".join(book.id for book in load_shelf().books if book.id not in ("alice",)))  # "alice" is a word that may stand anywhere
    files = [path for path in PAGE.rglob("*") if path.suffix in (".js", ".css", ".html", ".json") and not path.name.startswith("covers")]
    assert len(files) > 100 and [path.name for path in files if names.search(_as_the_page_has_it(path))] == []


def _as_the_page_has_it(path):
    """Of the words not the block `svaram`: that is what a model is given, book by book, and no page shows it."""
    text = path.read_text(encoding="utf-8")
    return json.dumps({name: block for name, block in json.loads(text).items() if name != "svaram"}, ensure_ascii=False) if path.parent.name == "words" else text


def test_all_that_stands_on_a_book_and_under_it_is_read_out(alone, opens):  # noqa: F811
    page = opens()
    to_the_shelf(page)
    label = page.locator(".its-book").first.get_attribute("aria-label")
    assert label == "Shyam’s Mother. Sane Guruji. Written in Marathi. 2 milestones"
    assert page.locator('[data-value="time_machine"]').get_attribute("aria-label") == "The Time Machine. H. G. Wells. Written in English. is not here yet"


@pytest.mark.parametrize("two", [False, True], ids=["one can be read", "two can be read"])
def test_the_book_that_she_has_open_leads_where_book_at_the_foot_does(alone, opens, two):  # noqa: F811
    """And another one to its own first screen: `test_page_books.py`."""
    if not two:
        alone.read_second(None, None)
    alone.be(line=FIRST + 8)
    page = opens()
    for press in ('.its-book[data-press=open_book][data-value="shyamchi_aai"]', ".tabs [data-press=book]"):
        to_the_shelf(page)
        page.wait_for_timeout(850)
        page.locator(press).click()
        page.wait_for_selector("text=Where were we?")
    assert alone.said("go_on") == alone.said("restart") == alone.said("open_book") == [], "to the screen she came from, and not into the book"


@CODES
def test_a_newcomer_is_made_nobody_by_it_and_finds_her_first_screen_as_it_was(alone, opens, code):  # noqa: F811
    page = opens(locale=f"{code}-IN")
    settle(page)
    assert has(page, "begin") and page.locator(".books").count() == 0, "her first screen is the book's"
    foot = page.locator(".tabs").bounding_box()["y"]
    above = {"clip": {"x": 0, "y": 0, "width": PHONE[0], "height": foot}}
    page.wait_for_timeout(200)
    before = page.screenshot(**above)
    to_the_shelf(page)
    says(page, "a ghost")
    page.wait_for_selector(".three-found")
    tap(page, "whole_shelf")
    opens_the_sheet(page, LONGEST_NAME)
    tap(page, "back_to_shelf")
    page.locator(".tabs [data-press=book]").click()
    page.wait_for_selector("[data-press=begin]")
    page.mouse.move(0, 0)
    page.wait_for_timeout(200)
    assert page.screenshot(**above) == before
    assert alone.made == 0 and alone.you is None and page.evaluate("localStorage.length") == 0
    assert {message["t"] for message in alone.heard} == {"hello", "ask_shelf"}


def test_it_is_asked_for_once_in_a_visit_for_each_language(alone, opens):  # noqa: F811
    page = opens()
    assert alone.shelves_asked == [], "not before she opens it"
    for _ in range(2):
        to_the_shelf(page)
        page.locator(".tabs [data-press=book]").click()
    assert alone.shelves_asked == ["en"]
    tap(page, "language", "kn")
    to_the_shelf(page)
    assert alone.shelves_asked == ["en", "kn"] and page.locator(".books .waits-for").first.inner_text() == UNDER["kn"]


def test_where_it_does_not_come_one_sentence_says_so_and_a_press_tries_again(alone, opens):  # noqa: F811
    alone.shelf_is_away = True
    page = opens()
    tap(page, "shelf")
    page.wait_for_selector("[data-press=shelf_again]")
    assert page.locator(".rolls").inner_text().split() == "The shelf did not come. Try again".split() and page.locator("textarea, .books li, .examples").count() == 0
    alone.shelf_is_away = False
    tap(page, "shelf_again")
    page.wait_for_selector(".books li")
    assert alone.shelves_asked == ["en", "en"] and not has(page, "shelf_again")


def test_where_no_answer_comes_from_its_address_it_says_so_after_ten_seconds(alone, opens):  # noqa: F811
    page = opens(clock=True)
    page.route("**/shelf/en.json", lambda route: None)
    page.clock.run_for(900)
    page.locator("[data-press=shelf]").click()
    page.clock.run_for(9000)
    assert not has(page, "shelf_again")
    page.clock.run_for(1500)
    page.wait_for_selector("[data-press=shelf_again]")


def test_the_phones_back_key_leaves_the_app_from_it(alone, opens):  # noqa: F811
    page = opens(script=COUNTS)
    to_the_shelf(page)
    assert page.locator("button.round").count() == 0, "it has no arrow"
    assert is_left_by_the_next(page)


def test_the_page_does_not_load_itself_anew_while_it_is_open(alone, opens):  # noqa: F811
    page = opens()
    loaded = []
    page.on("domcontentloaded", lambda _: loaded.append(page.url))
    to_the_shelf(page)
    alone.say({"t": "made", "word": "new"})
    page.wait_for_timeout(2600)
    assert loaded == []
    page.locator(".tabs [data-press=book]").click()
    page.wait_for_timeout(2600)
    assert len(loaded) == 1


def test_a_clubs_page_and_the_cards_that_are_opened_there_have_three_places(browser, tmp_path):  # noqa: F811
    server, opened = TogetherServer(tmp_path), []
    try:
        stands(server.hold(*NIGHT), "en")
        page = opener(browser, server, opened)(wait="main.our-club")
        for here in ("club", "cards"):
            if here == "cards":
                tap(page, "cards")
                page.wait_for_selector(".tabs [data-press=cards][aria-current]")
            assert [one.inner_text() for one in page.locator(".tabs button").all()] == ["Book", "Cards", "Club"], here
            assert not has(page, "shelf")
    finally:
        for context in opened:
            context.close()
        server.stop()


@CODES
def test_the_foot_has_the_name_of_the_shelf_and_a_lamp_where_she_is(alone, opens, code):  # noqa: F811
    page = opens(locale=f"{code}-IN")
    to_the_shelf(page)
    here = page.locator(".tabs [aria-current=page]")
    assert here.get_attribute("data-press") == "shelf" and here.inner_text() == words_in(code)["shelf"]["tab"]
