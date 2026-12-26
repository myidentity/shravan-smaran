"""The picture of what she kept from the second book: it names this book and has its cover, the boy of the first one is not on it, and what she chooses for one is not what she chose for the other."""

import json

import pytest

from tests.page_alone_browser import KEPT, alone, browser, opens, tap  # noqa: F401
from tests.page_alone_server import SECRET
from tests.page_alone_texts import a_book
from tests.page_cards_server import NIGHT, OF_THE_SECOND
from tests.page_kept_browser import PAINTS, TAKES, handed, holds, on_it, painted, to_the_picture
from tests.page_second_book import FIRST_BOOK, SECOND_BOOK
from tests.page_second_browser import COVERS
from tests.page_second_screens import MANY, START, made_up
from tests.page_shelf_screens import to_the_shelf

pytestmark = pytest.mark.browser
LAST = START + MANY - 1
TITLES = {book: [card["title"]["en"] for card in cards] for book, cards in ((FIRST_BOOK, NIGHT), (SECOND_BOOK, OF_THE_SECOND))}
UNDER = {FIRST_BOOK: "Shyam’s Mother, Milestone One", SECOND_BOOK: "The Hungry Stones, Milestone One"}
THE_BOY = "M-6 64l-9 18M8 62l10 18"  # his legs


def finished_both(alone, book=SECOND_BOOK, code="en"):  # noqa: F811
    alone.read(a_book())
    made_up(alone)
    places = {FIRST_BOOK: alone.last, SECOND_BOOK: LAST}
    [closed] = set(places) - {book}
    alone.be(code, line=places[book], book=book).been(closed, places[closed], finished=True).hold(*NIGHT, *OF_THE_SECOND, due=3).own_name = "Asha"
    return alone


def phone_keeps(**more):
    return f"localStorage.getItem({KEPT!r}) || localStorage.setItem({KEPT!r}, {json.dumps(json.dumps({'secret': SECRET, **more}))});"


def shown(page):
    words = " ".join(on_it(page))
    return [under for under in UNDER.values() if under in words], [title for titles in TITLES.values() for title in titles if title in words]


def takes_away(page, number):
    tap(page, "change_kept")
    page.wait_for_selector(".to-choose")
    page.locator(f'[data-press=choose_card][data-value="{number}"]').click()
    page.locator(".main[data-press=change_done]").click()
    page.wait_for_selector(".picture img")
    page.wait_for_timeout(100)


@pytest.mark.parametrize("book", [FIRST_BOOK, SECOND_BOOK])
def test_it_names_its_book_and_has_its_cover(alone, opens, book):  # noqa: F811
    finished_both(alone, book)
    page = to_the_picture(opens(script=PAINTS + TAKES, wait=".phone.home"))
    assert shown(page) == ([UNDER[book]], TITLES[book])
    drawn = "".join(one["src"] for one in painted(page)["drawings"])
    mine, other = (COVERS["first"], COVERS["second"]) if book == FIRST_BOOK else (COVERS["second"], COVERS["first"])
    assert mine in drawn and other not in drawn and (THE_BOY in drawn) == (book == FIRST_BOOK)
    assert page.locator("[data-press=kept_of]").count() == 0, "the other book's is offered where that one is open"
    asked = {name: value for name, value in alone.said("night_cards")[0].items() if name not in ("n", "t")}
    assert asked == ({"night": 1} if book == FIRST_BOOK else {"night": 1, "book": SECOND_BOOK})


@pytest.mark.parametrize(("code", "sentence"), [("en", "I reached Milestone One of “The Hungry Stones”. This is what I kept from it."), ("kn", "ನಾನು “ಕ್ಷುಧಿತ ಪಾಷಾಣ” ಪುಸ್ತಕದ ಮೈಲಿಗಲ್ಲು 1 ತಲುಪಿದೆ. ನನ್ನ ನೆನಪಲ್ಲಿ ಉಳಿದದ್ದು ಇದು.")])
def test_what_goes_with_it_names_it_too(alone, opens, code, sentence):  # noqa: F811
    finished_both(alone, code=code)
    page = to_the_picture(opens(script=PAINTS + TAKES, wait=".phone.home", locale=f"{code}-IN"))
    tap(page, "send_kept")
    page.wait_for_function("window.handed.length > 0")
    assert handed(page)["same"] and handed(page)["text"] == f"{sentence}\n{alone.address}"


@pytest.mark.parametrize("before", [{"chosen": [1, 3]}, {"chosen": {"1": [1, 3], "2": [11]}}], ids=["one list, from the time of one night", "by the number"])
def test_what_she_chose_for_the_first_stays_when_she_chooses_for_the_second(alone, opens, before):  # noqa: F811
    """What a phone holds today is the first book's, and none of it is lost."""
    finished_both(alone)
    page = to_the_picture(opens(script=PAINTS + TAKES + phone_keeps(**before), known=False, wait=".phone.home"))
    assert shown(page)[1] == TITLES[SECOND_BOOK], "her choice for the other book's Milestone One is not this one's"
    takes_away(page, 10002)
    assert shown(page)[1] == [TITLES[SECOND_BOOK][0], TITLES[SECOND_BOOK][2]]
    first = {"1": [1, 3]} | ({"2": [11]} if isinstance(before["chosen"], dict) else {})
    assert holds(page)["chosen"] == {**first, f"{SECOND_BOOK}/1": [10001, 10003]}
    tap(page, "leave_kept")
    to_the_shelf(page)
    tap(page, "open_book", FIRST_BOOK)
    page.wait_for_selector(".phone.home:has-text('The banyan tree')")
    assert shown(to_the_picture(page)) == ([UNDER[FIRST_BOOK]], [TITLES[FIRST_BOOK][0], TITLES[FIRST_BOOK][2]])
    takes_away(page, 3)
    assert holds(page)["chosen"] == {**first, "1": [1], f"{SECOND_BOOK}/1": [10001, 10003]}


def test_when_the_server_knows_her_no_more_none_of_it_stays(alone, opens):  # noqa: F811
    page = opens(script=phone_keeps(chosen={"1": [1], f"{SECOND_BOOK}/1": [10001]}, signed="Asha"), known=False, wait="[data-press=begin]")
    assert holds(page) == {}
