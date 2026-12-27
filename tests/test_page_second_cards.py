"""The cards of two books: five a day over both, each with the cover of its own book, and the sentence over the new ones says whose milestone it was."""

import pytest

from tests.page_alone_browser import alone, browser, opens, tap  # noqa: F401
from tests.page_browser import opener, wait_for
from tests.page_cards_browser import question
from tests.page_cards_server import NIGHT, NIGHT_TWO, OF_THE_SECOND, OWN, own
from tests.page_club_screens import stands
from tests.page_second_book import FIRST_BOOK, SECOND_BOOK
from tests.page_second_browser import covers
from tests.page_together_browser import TogetherServer

pytestmark = pytest.mark.browser
THREE = "Three small cards, so that it stays with you."
ITS_OWN = own(5, book=SECOND_BOOK, question={"en": "What is a ghazal?", "kn": "ಗಜಲ್ ಎಂದರೇನು?"}, answer={"en": "A kind of song.", "kn": "ಒಂದು ಬಗೆಯ ಹಾಡು."}, quote={"en": "He turned round.", "kn": "ಅವನು ತಿರುಗಿ ನೋಡಿದ."})
A_BOOK = {**OF_THE_SECOND[2], "drawing": "book"}  # the picture of a card may be the book itself


def to_the_cards(page):
    tap(page, "cards")
    page.wait_for_selector("[data-press=show]")


def through(page, many):
    """She looks at so many: [(the question, whose cover its back has)]."""
    seen = []
    for _ in range(many):
        page.wait_for_selector(".keep:not(.turned) h1")
        asked = question(page)
        tap(page, "show")
        page.wait_for_selector(".turned")
        seen.append((asked, covers(page)))
        tap(page, "remembered")
    return seen


def test_five_a_day_over_both_and_each_back_has_the_cover_of_its_own_book(alone, opens):  # noqa: F811
    """Eight are due."""
    cards = [NIGHT[0], OF_THE_SECOND[0], OWN, ITS_OWN, NIGHT[1], OF_THE_SECOND[1], *NIGHT_TWO[:2]]
    alone.be(line=258).been(SECOND_BOOK, 10020, finished=True).hold(*cards)
    page = opens()
    to_the_cards(page)
    assert page.locator(".promise-box h1").inner_text() == "Five cards came back."
    whose = ["second" if card.get("book") == SECOND_BOOK else "first" for card in cards[:5]]
    assert through(page, 5) == [(card["question"]["en"], [name]) for card, name in zip(cards[:5], whose, strict=True)]
    page.wait_for_selector(".resting")
    assert len(alone.counted) == 5


@pytest.mark.parametrize(("open_now", "cards", "says"), [
    (FIRST_BOOK, OF_THE_SECOND, "You reached Milestone One of “The Hungry Stones”."),
    (SECOND_BOOK, OF_THE_SECOND, "You reached Milestone One."),
    (SECOND_BOOK, NIGHT, "You reached Milestone One of “Shyam’s Mother”."),
    (SECOND_BOOK, NIGHT_TWO, "You reached Milestone Two of “Shyam’s Mother”."),
    (FIRST_BOOK, NIGHT, "You reached Milestone One."),
])  # fmt: skip
def test_the_sentence_over_new_ones_names_their_own_milestone_and_their_book_where_another_is_open(alone, opens, open_now, cards, says):  # noqa: F811
    places = {FIRST_BOOK: 300, SECOND_BOOK: 10020}
    [closed] = set(places) - {open_now}
    alone.be(line=places[open_now], book=open_now).been(closed, places[closed]).hold(*cards, new=True)
    page = opens()
    to_the_cards(page)
    wait_for(page, lambda: page.locator(".about").inner_text() == f"{says} {THREE}")


def test_those_of_an_evening_are_said_to_be_of_it_and_the_second_books_never(alone, opens):  # noqa: F811
    alone.be(line=10020, book=SECOND_BOOK).hold(*OF_THE_SECOND, *NIGHT, new=True)
    alone.from_evening = True
    page = opens()
    to_the_cards(page)
    assert page.locator(".about").inner_text() == f"You reached Milestone One. {THREE}"
    through(page, 3)
    wait_for(page, lambda: page.locator(".about").inner_text() == "Three small cards from Milestone One. Some of it you may not have heard yet.")


def test_a_card_whose_picture_is_a_book_shows_its_own_and_so_it_hangs_in_the_tree(alone, opens):  # noqa: F811
    alone.be(line=258).been(SECOND_BOOK, 10020).hold(A_BOOK)
    page = opens()
    to_the_cards(page)
    assert covers(page) == ["second"]
    assert through(page, 1) == [(A_BOOK["question"]["en"], ["second"])]
    page.wait_for_selector(".resting .in-tree .of-book")
    assert page.locator(".in-tree").inner_html().count("M22 98C18 76") == 0, "with its light on it lies open, and has no cover"


def test_where_the_shelf_does_not_come_nothing_is_said_of_a_milestone(alone, opens):  # noqa: F811
    """It would be taken for one of the book that is open. And the shelf is not asked for again and again."""
    alone.shelf_is_away = True
    alone.be(line=258).been(SECOND_BOOK, 10020).hold(*OF_THE_SECOND, new=True)
    page = opens()
    to_the_cards(page)
    page.wait_for_timeout(1500)
    assert page.locator(".about").inner_text() == THREE and alone.shelves_asked == ["en"]


def test_on_a_clubs_page_new_ones_of_the_second_book_are_not_said_to_be_of_the_clubs_milestone(browser, tmp_path):  # noqa: F811
    server, opened = TogetherServer(tmp_path), []
    try:
        stands(server.hold(*OF_THE_SECOND, new=True), "en")
        page = opener(browser, server, opened)(wait="main.our-club")
        to_the_cards(page)
        assert page.locator(".about").inner_text() == THREE
    finally:
        for context in opened:
            context.close()
        server.stop()


def test_on_a_clubs_page_a_card_of_the_second_book_has_its_own_cover(browser, tmp_path):  # noqa: F811
    """They are hers, wherever she opens them; and at a night's end in a club those of the first book alone come."""
    server, opened = TogetherServer(tmp_path), []
    try:
        stands(server.hold(OF_THE_SECOND[0], NIGHT[0]), "en")
        page = opener(browser, server, opened)(wait="main.our-club")
        to_the_cards(page)
        assert through(page, 2) == [(OF_THE_SECOND[0]["question"]["en"], ["second"]), (NIGHT[0]["question"]["en"], ["first"])]
    finally:
        for context in opened:
            context.close()
        server.stop()
