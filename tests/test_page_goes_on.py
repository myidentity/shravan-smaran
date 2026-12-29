"""Where the last milestone of a book that is here has been reached, the app says whether the book goes on: at its end by ear and by eye, and on the first screen, where the question when in her day the book
suits her is gone, for nothing waits. And where the next milestone is here, no end leads away from the book. For every book by the same rule, in both languages."""

import json

import pytest

from tests.page_alone_browser import KEPT, alone, browser, everything, opens, tap  # noqa: F401
from tests.page_alone_texts import a_book, a_second
from tests.page_back_screens import chose, on_this_phone
from tests.page_browser import wait_for
from tests.page_cards_server import NIGHT, NIGHT_TWO, OF_THE_SECOND
from tests.page_letters_end_screens import of_a_club
from tests.page_second_book import CALLED_LATER, FIRST_BOOK, SECOND_BOOK, a_night_of_the_second
from tests.page_server import a_sound
from tests.phone import words_in

pytestmark = pytest.mark.browser
CODES = pytest.mark.parametrize("code", ["en", "kn"])
BOTH = pytest.mark.parametrize("book", [FIRST_BOOK, SECOND_BOOK])
WAYS = pytest.mark.parametrize("way", ["ear", "eye"])
PRESSES = "all => all.map((one) => one.dataset.press)"
LATER = {"due": 3}
FEW = 8  # lines of the second book's nights here


def stands(alone, book, code="en", way="ear", two=False, at=-1, cards=LATER, **how):  # noqa: F811
    """She stands at the last line of the last milestone of this book that is here, or at another one of its lines. `two`: whether two are here; `at`: which of them she has open, from the end."""
    alone.read(a_book(), a_second() if two else None)
    first = a_night_of_the_second(lines=FEW)
    alone.read_second(first, a_sound, a_night_of_the_second(lines=FEW, number=2, first=first["en"]["last"] + 1, called=CALLED_LATER) if two else None)
    nights = alone.books_here()[book].nights
    alone.be(code, **{"line": nights[at].last, "way": way, "book": book, **how})
    if cards is not None:
        alone.hold(*(OF_THE_SECOND if book == SECOND_BOOK else (*NIGHT, *(NIGHT_TWO if two and at == -1 else ()))), **cards)
    return nights


def the_end(page, way):
    tap(page, "go_on")
    page.wait_for_selector(".phone.the-end" if way == "ear" else ".at-the-last-line .wall h1")


def wall(page):
    return page.locator(".wall button").evaluate_all(PRESSES)


def main(page):
    return page.locator(".wall .main").evaluate_all(PRESSES)


def said(page):
    return " ".join(everything(page).replace("\u00a0", " ").split())


# At the end


@CODES
@BOTH
@WAYS
@pytest.mark.parametrize("two", [False, True], ids=["one", "two"])
def test_at_the_end_of_the_last_one_that_is_here_it_says_that_the_book_goes_on(alone, opens, code, book, way, two):  # noqa: F811
    stands(alone, book, code, way, two, finished=False)
    page, words = opens(locale=f"{code}-IN"), words_in(code)
    the_end(page, way)
    assert words["back"]["goes_on"] in said(page) and words["alone"]["the_end"][1] not in said(page)
    assert words["alone"]["the_end"][0].format(night=words["alone"]["nights"][1 if two else 0]) in said(page)
    assert "shelf" in wall(page) and main(page) == ["shelf"]
    tap(page, "shelf")
    page.wait_for_selector(".books li")


@CODES
@WAYS
def test_of_a_book_that_is_over_it_says_that_and_not_that_it_goes_on(alone, opens, code, way):  # noqa: F811
    alone.goes_on = False
    stands(alone, SECOND_BOOK, code, way, finished=False)
    page, back = opens(locale=f"{code}-IN"), words_in(code)["back"]
    the_end(page, way)
    assert back["is_over"] in said(page) and back["goes_on"] not in said(page) and back["not_here_yet"] not in said(page)


@BOTH
@pytest.mark.parametrize(("way", "presses"), [("ear", ["read", "restart", "share_kept", "ask", "shelf", "cards"]), ("eye", ["share_kept", "ask", "shelf", "cards"])])
def test_on_a_day_with_cards_she_is_led_to_them_to_what_she_kept_and_to_the_shelf(alone, opens, book, way, presses):  # noqa: F811
    stands(alone, book, way=way, finished=False, cards={})
    page = opens()
    the_end(page, way)
    assert wall(page) == presses and main(page) == ["cards"] and page.locator(".wall .main").inner_text() == "See the cards"


@pytest.mark.parametrize(("way", "cards", "presses"), [
    ("ear", LATER, ["read", "restart", "share_kept", "ask", "shelf", "to_letters"]),
    ("ear", {}, ["read", "restart", "share_kept", "ask", "cards", "shelf", "to_letters"]),
    ("ear", None, ["read", "restart", "ask", "shelf", "to_letters"]),
    ("eye", LATER, ["share_kept", "ask", "shelf", "to_letters"]),
    ("eye", {}, ["share_kept", "ask", "cards", "shelf", "to_letters"]),
    ("eye", None, ["ask", "shelf", "to_letters"]),
])  # fmt: skip
def test_where_her_club_writes_its_letters_come_first_and_the_shelf_stands_beside_them(alone, opens, way, cards, presses):  # noqa: F811
    """In the first book alone: a club has that one."""
    stands(alone, FIRST_BOOK, way=way, finished=False, cards=cards)
    page = opens(script=of_a_club())
    the_end(page, way)
    assert wall(page) == presses and main(page) == ["to_letters"]


@BOTH
@WAYS
def test_before_the_server_has_said_whether_a_later_one_is_here_the_end_is_as_it_was(alone, opens, book, way):  # noqa: F811
    """The line is dead while she comes to the last line: nobody knows, and nothing is said."""
    nights = stands(alone, book, way=way, cards=None)
    alone.be(line=nights[-1].last - 1, way=way, book=book)
    page = opens()
    alone.drop(stay_away=True)
    tap(page, "go_on")
    page.wait_for_selector(".phone.the-end" if way == "ear" else ".at-the-last-line", timeout=15000)
    page.wait_for_timeout(1300)
    assert "This is as far as the book goes here, for now." not in said(page) and "The book is still here." in said(page)
    assert ("shelf" in wall(page)) == (book == SECOND_BOOK)
    alone.open = True
    wait_for(page, lambda: "This is as far as the book goes here, for now." in said(page), 15)


@pytest.mark.parametrize("cards", [LATER, None], ids=["with_cards", "without_a_card"])
def test_nor_does_her_first_screen_say_it_before_that(alone, opens, cards):  # noqa: F811
    """She comes to the end while the line is dead, and goes back: the question stands, as it did, and only what she has can be shared."""
    [night] = stands(alone, FIRST_BOOK, cards=cards)
    alone.be(line=night.last - 1)
    page = opens()
    alone.drop(stay_away=True)
    tap(page, "go_on")
    page.wait_for_selector(".phone.the-end", timeout=15000)
    tap(page, "leave")
    page.wait_for_selector(".phone.home")
    assert "This is as far as the book goes here, for now." not in said(page) and page.locator("[data-press=suits]").count() == 4 and "is not here yet" not in said(page)
    assert main(page) == (["share_kept"] if cards else [])


# Where the next one is here


@CODES
@WAYS
@pytest.mark.parametrize("cards", [LATER, {}], ids=["no_card_today", "cards_today"])
def test_the_end_of_another_book_leads_to_its_own_next_milestone_and_not_away(alone, opens, code, way, cards):  # noqa: F811
    one, two = stands(alone, SECOND_BOOK, code, way, two=True, at=0, finished=False, cards=cards)
    page, words = opens(locale=f"{code}-IN"), words_in(code)
    tap(page, "go_on")
    page.wait_for_selector(".goes-over", timeout=15000)
    assert words["alone"]["moons"][1] in page.locator(".goes-over").inner_text() and CALLED_LATER[code] in page.locator(".goes-over").inner_text()
    assert words["back"]["goes_on"] not in said(page) and "shelf" not in wall(page)
    if way == "ear":
        wait_for(page, lambda: alone.you["place"] == "reading" and alone.you["line"] >= two.first)
    else:
        assert page.locator(".page [data-line]").evaluate_all("all => all.map((one) => Number(one.dataset.line))") == list(range(one.first, two.last + 1))
    assert alone.you["book"] == SECOND_BOOK and page.locator(".phone.home").count() == 0


@WAYS
def test_nor_does_that_of_milestone_one_of_the_first_book_where_two_is_here(alone, opens, way):  # noqa: F811
    stands(alone, FIRST_BOOK, way=way, two=True, at=0, finished=False)
    page = opens()
    tap(page, "go_on")
    page.wait_for_selector(".goes-over", timeout=15000)
    assert "as far as the book goes" not in said(page) and "shelf" not in wall(page)


# Her first screen


@CODES
@BOTH
@pytest.mark.parametrize("two", [False, True], ids=["one", "two"])
def test_with_everything_reached_the_first_screen_says_it_once_and_asks_for_no_hour(alone, opens, code, book, two):  # noqa: F811
    stands(alone, book, code, two=two)
    page, back = opens(wait=".phone.home", locale=f"{code}-IN"), words_in(code)["back"]
    words = said(page)
    assert words.count(back["goes_on"]) == 1 and back["not_here_yet"] not in words.replace(back["goes_on"], "")
    assert back["when"] not in words and back["waits"] not in words and page.locator("[data-press=suits]").count() == 0
    assert page.locator(".moon.to-come").count() == 1 and wall(page) == ["shelf", "share_kept"] and main(page) == ["share_kept"]


@BOTH
def test_there_too_she_is_led_to_her_cards_first_where_one_waits_today(alone, opens, book):  # noqa: F811
    stands(alone, book, cards={})
    page = opens(wait=".phone.home")
    assert wall(page) == ["share_kept", "shelf", "cards"] and main(page) == ["cards"]
    tap(page, "cards")
    page.wait_for_selector(".tabs [data-press=cards][aria-current]")


def test_without_a_card_the_shelf_is_what_is_left(alone, opens):  # noqa: F811
    stands(alone, FIRST_BOOK, cards=None)
    page = opens(wait=".phone.home")
    assert wall(page) == main(page) == ["shelf"]


@CODES
def test_a_book_that_is_over_has_no_moon_to_come(alone, opens, code):  # noqa: F811
    alone.goes_on = False
    stands(alone, SECOND_BOOK, code)
    page, back = opens(wait=".phone.home", locale=f"{code}-IN"), words_in(code)["back"]
    assert back["is_over"] in said(page) and back["not_here_yet"] not in said(page) and page.locator(".moon").count() == 1 == page.locator(".nights li").count()


@CODES
@BOTH
@pytest.mark.parametrize("where", ["waits", "inside"])
def test_while_something_that_is_here_waits_or_is_half_read_it_is_as_it_was(alone, opens, code, book, where):  # noqa: F811
    one, two = stands(alone, book, code, two=True, at=0)
    if where == "inside":
        alone.be(code, line=one.first + 1, furthest=two.first + 1, finished=False, book=book)
    page, back = opens(wait=".phone.home", locale=f"{code}-IN"), words_in(code)["back"]
    assert back["goes_on"] not in said(page) and back["when"] in said(page) and page.locator("[data-press=suits]").count() == 4
    assert page.locator(".nights li:last-child").inner_text().split("\n")[-1] == back["not_here_yet"] and main(page) == ["go_on"]


# The hour that she chose


def held(page):
    return json.loads(page.evaluate("(place) => localStorage.getItem(place)", KEPT)).get("hour")


@pytest.mark.parametrize(("cards", "greets"), [({}, "Before you sleep? Your cards are here."), (LATER, None)], ids=["cards_today", "none_today"])
def test_her_hour_stays_on_her_phone_and_greets_her_only_where_cards_do(alone, opens, cards, greets):  # noqa: F811
    stands(alone, FIRST_BOOK, cards=cards)
    hour = chose("sleep", 1)
    page = opens(known=False, wait=".phone.home", script=on_this_phone(hour=hour))
    assert page.locator(".promise-box p").all_inner_texts() == ([greets] if greets else []) and held(page) == hour
    alone.read(a_book(), a_second())  # Milestone Two has come
    alone.tell_state()
    page.wait_for_selector("[data-press=suits]")
    assert page.locator("[data-press=suits][aria-pressed=true]").evaluate_all("all => all.map((one) => one.dataset.value)") == ["sleep"] and held(page) == hour
    assert page.locator(".promise-box p").inner_text().startswith("Before you sleep?")


def test_what_is_known_of_one_book_is_not_said_of_another(alone, opens):  # noqa: F811
    """She has reached all that is here of both: the first goes on, the second is over. Back in the first the server says nothing any more, and the page still knows which is which."""
    _, second = stands(alone, FIRST_BOOK), alone.books_here()[SECOND_BOOK].nights[-1]
    alone.been(SECOND_BOOK, second.last, finished=True)
    page = opens(wait=".phone.home")
    assert "This is as far as the book goes here, for now." in said(page)
    alone.goes_on = False
    tap(page, "shelf")
    tap(page, "open_book", SECOND_BOOK)
    wait_for(page, lambda: "This is the end of the book." in said(page))
    assert "as far as the book goes" not in said(page)
    alone.deaf = True
    tap(page, "shelf")
    tap(page, "open_book", FIRST_BOOK)
    wait_for(page, lambda: "This is as far as the book goes here, for now." in said(page))
    assert "end of the book" not in said(page)


def test_the_new_words_say_none_of_what_the_app_never_says():
    for code, never in (("en", "soon lock unlock progress chapter episode level"), ("kn", "ಶೀಘ್ರ ಬೇಗ ಸದ್ಯದಲ್ಲೇ ಅಧ್ಯಾಯ ಬೀಗ ಪ್ರಗತಿ")):
        words = words_in(code)
        new = " ".join([words["back"]["goes_on"], words["back"]["is_over"], *words["clubs"]["empty"], words["open_club"]["later"], words["open_club"]["takes_out"]]).casefold()
        assert not [one for one in never.split() if one in new] and not any(sign.isdigit() for sign in new)
