"""The end of the second book's part: "You reached Milestone One.", its moon, and that the next one is not here yet; it offers its cards, its picture and the shelf, and nothing of a club."""

import pytest

from tests.page_alone_browser import alone, browser, opens, tap  # noqa: F401
from tests.page_alone_texts import a_book
from tests.page_browser import wait_for
from tests.page_cards_browser import head, question
from tests.page_cards_server import NIGHT, OF_THE_SECOND
from tests.page_goes_on_screens import the_end
from tests.page_letters_end_screens import of_a_club
from tests.page_second_book import FIRST_BOOK, SECOND_BOOK, a_night_of_the_second
from tests.page_second_browser import presses
from tests.page_second_screens import MANY, START, made_up
from tests.page_server import a_night, a_sound
from tests.phone import words_in

pytestmark = pytest.mark.browser
LAST = START + MANY - 1
REACHED = {"en": "You reached Milestone One.", "kn": "ಮೈಲಿಗಲ್ಲು 1 ತಲುಪಿದಿರಿ."}
CLUBS = pytest.mark.parametrize("club", [None, "nobody has written", "they have written"])


def at_its_last_line(alone, opens, way, club=None, code="en"):  # noqa: F811
    alone.read(a_book())
    made_up(alone)
    alone.be(code, line=LAST, way=way, finished=False, book=SECOND_BOOK).been(FIRST_BOOK, 258).hold(*OF_THE_SECOND, due=3)
    alone.club_light = club == "they have written"
    page = opens(script=club and of_a_club(wrote=alone.club_light), locale=f"{code}-IN")
    tap(page, "go_on")
    return page


def wall(page):
    return page.locator(".wall button").evaluate_all("all => all.map((one) => one.dataset.press)")


@CLUBS
@pytest.mark.parametrize("code", ["en", "kn"])
def test_by_ear_it_leads_to_what_she_kept_and_to_the_shelf(alone, opens, club, code):  # noqa: F811
    page = at_its_last_line(alone, opens, "ear", club, code)
    page.wait_for_selector(".phone.the-end")
    assert head(page) == REACHED[code] and wall(page) == ["read", "restart", "share_kept", "ask", "shelf"]
    assert page.locator(".wall .main").inner_text() == {"en": "The whole shelf", "kn": "ಇಡೀ ಕಪಾಟು"}[code]
    tap(page, "shelf")
    page.wait_for_selector(".books li")
    tap(page, "book")
    page.wait_for_selector(".phone.the-end")


@CLUBS
def test_by_eye_too(alone, opens, club):  # noqa: F811
    page = at_its_last_line(alone, opens, "eye", club)
    page.wait_for_selector(".at-the-last-line [data-press=shelf]")
    assert wall(page) == ["share_kept", "ask", "shelf"] and REACHED["en"] in page.locator(".wall").inner_text()


@pytest.mark.parametrize(("later", "beside"), [(True, ["go_on"]), (None, ["shelf"])], ids=["two_is_here", "nothing_more_is_here"])
def test_the_first_books_end_leads_to_her_club_and_has_the_shelf_beside_it_where_nothing_more_is_here(alone, opens, later, beside):  # noqa: F811
    alone.read(a_book(), later)
    alone.be(line=alone.last, finished=False).hold(*NIGHT, due=3)
    page = opens(script=of_a_club())
    the_end(page, "ear")
    page.wait_for_selector(f".wall [data-press={beside[0]}]")
    assert wall(page) == ["read", "restart", "share_kept", "ask", *beside, "to_letters"] and page.locator(".wall .main").get_attribute("data-press") == "to_letters"


@pytest.mark.parametrize("code", ["en", "kn"])
def test_her_first_screen_has_its_moon_and_the_next_one_is_not_here_yet(alone, opens, code):  # noqa: F811
    alone.read(a_book())
    made_up(alone)
    alone.be(code, line=LAST, book=SECOND_BOOK).been(FIRST_BOOK, 258).hold(*OF_THE_SECOND, due=3)
    page = opens(wait=".phone.home", locale=f"{code}-IN")
    assert head(page) == REACHED[code]
    [its, following] = page.locator(".nights li").all_inner_texts()
    assert {"en": ("The white house", "Two"), "kn": ("ಬಿಳಿ ಮನೆ", "ಮೈಲಿಗಲ್ಲು 2")}[code] == (its.split("\n")[-1], following)
    assert words_in(code)["back"]["goes_on"] == page.locator(".wall .of-the-rest").inner_text()
    drawn = page.locator(".moon.full").evaluate("(one) => [one.querySelector('clipPath').id, one.innerHTML.length, one.innerHTML.includes('M49 62h22l27 46H22z')]")
    assert drawn[0] == f"moon-{SECOND_BOOK}-1" and drawn[2], "the palace, and not the banyan tree of the first book"
    assert presses(page).split()[:1] == ["language"] and page.locator(".wall .main").get_attribute("data-press") == "share_kept"


def test_the_moon_of_the_first_books_milestone_one_is_its_own(alone, opens):  # noqa: F811
    alone.read(a_book())
    alone.be(line=alone.last).been(SECOND_BOOK, 10020, finished=True).hold(*NIGHT, due=3)
    page = opens(wait=".phone.home")
    assert page.locator(".moon.full clipPath").get_attribute("id") == "moon-1" and "M49 62h22l27 46H22z" not in page.locator(".moon.full").inner_html()


def test_its_three_cards_come_by_themselves_when_its_last_line_has_been_heard_and_no_other(alone, opens):  # noqa: F811
    """She finished the first book's Milestone One today too, and has not pressed one of its cards: they wait behind the tab."""
    alone.read_second(a_night_of_the_second(lines=8, seconds_a_line=0.4), a_sound)
    alone.be(line=10007, book=SECOND_BOOK).been(FIRST_BOOK, 281, finished=True).hold(*NIGHT, new=True)
    alone.gives_second = list(OF_THE_SECOND)
    page = opens()
    tap(page, "go_on")
    asked = []
    for card in OF_THE_SECOND:
        page.wait_for_selector(".keep:not(.turned) h1")
        wait_for(page, lambda card=card: question(page) == card["question"]["en"])
        asked.append(question(page))
        tap(page, "show")
        tap(page, "remembered")
    page.wait_for_selector(".phone.the-end")
    assert alone.counted == [("remembered", card["number"]) for card in OF_THE_SECOND]


def test_at_the_first_books_end_those_of_the_second_wait(alone, opens):  # noqa: F811
    """The other way round: both are Milestone One."""
    alone.read(a_night(), None)  # nothing after Milestone One is here
    alone.be(line=279).been(SECOND_BOOK, 10020, finished=True).hold(*OF_THE_SECOND, new=True)
    alone.gives = list(NIGHT)
    page = opens()
    tap(page, "go_on")
    page.wait_for_selector(".keep:not(.turned) h1", timeout=9000)
    assert question(page) == NIGHT[0]["question"]["en"] and page.locator(".about").inner_text() == "You reached Milestone One. Three small cards, so that it stays with you."
