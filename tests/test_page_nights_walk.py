"""Both nights in one evening, every press by hand and no reload in between: Night One to its end, from there into Night Two with no press, a question, Night Two to its end, its cards, its picture, "You
finished Night Two.", and the cards that wait. By ear in English, by eye in Kannada."""

import pytest

from tests.made_night import CALLED
from tests.page_alone_browser import STILL, alone, browser, everything, opens, scroll_to, seen, tap  # noqa: F401
from tests.page_browser import settle, wait_for
from tests.page_cards_browser import question, wall
from tests.page_cards_server import NIGHT, NIGHT_TWO
from tests.page_kept_browser import PAINTS, TAKES, on_it, to_the_picture
from tests.page_server import FIRST, a_night, the_night_after
from tests.phone import words_in

pytestmark = pytest.mark.browser


@pytest.mark.parametrize(("code", "way"), [("en", "ear"), ("kn", "eye")])
def test_both_nights_in_one_evening(alone, opens, code, way):  # noqa: F811
    words = words_in(code)
    alone_, cards_, back = words["alone"], words["cards"], words["back"]
    one, two = alone_["nights"][:2]
    many = 7 if way == "ear" else 24
    first = a_night(lines=many, seconds_a_line=0.7)
    alone.read(first, the_night_after(first, lines=many, seconds_a_line=0.7))
    alone.gives, alone.gives_two = list(NIGHT), list(NIGHT_TWO)
    begins, ends = alone.book.numbered(2).first, alone.book.numbered(2).last
    page = opens(locale=f"{code}-IN", script=PAINTS + TAKES)
    settle(page)

    tap(page, "begin", way)
    if way == "eye":
        reads_to(page, alone, FIRST + many - 1)
    page.wait_for_selector(".goes-over", timeout=20000)
    said = " ".join(everything(page).split())
    assert back["finished"].format(night=one) in said and all(word in said for word in (alone_["moons"][1], CALLED[code])) and back["goes_on"] not in said
    if way == "eye":
        scroll_to(page, begins)
    wait_for(page, lambda: alone.you["furthest"] >= begins)
    assert page.locator(".phone.home").count() == 0 and [one.get("night") for one in alone.said("go_on")] == [2], "it goes on by itself"

    ask(page, alone, way)
    if way == "ear":  # the three of the one that has just ended come by themselves, and no other; then its end stands there again
        page.wait_for_selector(".keep", timeout=15000)
        its_cards(page, NIGHT_TWO, code, f"{cards_['finished_night'].format(night=two)} {cards_['so_that_it_stays'][2]}")
        page.wait_for_selector(".phone.the-end")
    else:
        reads_to(page, alone, ends)
        page.wait_for_selector(".wall h1")
    assert alone_["the_end"][0].format(night=two) in everything(page)
    to_the_picture(page)
    painted = " ".join(on_it(page))
    assert two in painted and all(card["title"][code] in painted for card in NIGHT_TWO) and not any(card["title"][code] in painted for card in NIGHT)
    tap(page, "leave_kept")
    tap(page, "leave")
    page.wait_for_selector(".phone.home")
    assert page.locator(".phone h1").inner_text() == back["finished"].format(night=two) and page.locator(".was-read").count() == 2
    assert page.locator(".tabs .due").count() == 1, "the others wait under Cards"
    tap(page, "cards")
    page.wait_for_selector(".keep")
    for cards, night in ((NIGHT, one), (NIGHT_TWO, two)) if way == "eye" else ((NIGHT, one),):
        its_cards(page, cards, code, f"{cards_['finished_night'].format(night=night)} {cards_['so_that_it_stays'][2]}")
    page.wait_for_selector(".keep", state="detached")
    assert page.locator(".tabs .due").count() == 0 and sorted(number for _, number in alone.counted) == sorted(card["number"] for card in (*NIGHT, *NIGHT_TWO))
    assert len(alone.said("hello")) == 1 and alone.made == 1 and alone.said("restart") == [] and alone.you["furthest"] == ends
    assert "undefined" not in everything(page) and "null" not in everything(page)


def reads_to(page, server, last):
    page.wait_for_selector(".page")
    while server.you["furthest"] < last:
        page.wait_for_timeout(STILL)
        lines = seen(page)
        if lines[-1] < last:
            scroll_to(page, lines[-1])


def its_cards(page, cards, code, says):
    """The three of this night, one after the other."""
    assert wall(page).startswith(says)
    for card in cards:
        assert question(page) == card["question"][code]
        tap(page, "show")
        tap(page, "remembered")


def ask(page, server, way):
    """In writing, in the middle of it; and on from there."""
    if way == "ear":
        tap(page, "pause")
    tap(page, "ask")
    tap(page, "type")
    page.locator("textarea").fill("?")
    tap(page, "send")
    page.wait_for_selector(".told")
    tap(page, "go_on")
    wait_for(page, lambda: server.you["place"] == ("reading" if way == "ear" else "text"))
    assert server.paid == 1
