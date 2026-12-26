"""Both nights in one evening, every press by hand and no reload in between: Night One to its end and its cards, the row of nights, "Begin", a question, Night Two to its end, its cards, its picture,
and "You finished Night Two.". By ear in English, by eye in Kannada."""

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
    to_the_end_of(page, alone, FIRST + many - 1, way)
    its_cards(page, way, NIGHT, code, f"{cards_['finished_night'].format(night=one)} {cards_['so_that_it_stays'][2]}")
    said = everything(page)
    assert alone_["the_end"][0].format(night=one) in said and two not in said and CALLED[code] not in said
    tap(page, "leave")
    page.wait_for_selector(".phone.home")
    said = everything(page)
    assert back["finished"].format(night=one) in said and all(word in said for word in (two, CALLED[code], alone_["nights"][2], back["not_here_yet"]))

    assert page.locator(".main").inner_text() == back["begin"]
    page.locator(".main").click()
    wait_for(page, lambda: alone.you["furthest"] >= begins)
    ask(page, alone, way)
    to_the_end_of(page, alone, ends, way)
    its_cards(page, way, NIGHT_TWO, code, f"{cards_['finished_night'].format(night=two)} {cards_['so_that_it_stays'][2]}")
    assert alone_["the_end"][0].format(night=two) in everything(page)
    to_the_picture(page)
    painted = " ".join(on_it(page))
    assert two in painted and all(card["title"][code] in painted for card in NIGHT_TWO) and not any(card["title"][code] in painted for card in NIGHT)
    tap(page, "leave_kept")
    tap(page, "leave")
    page.wait_for_selector(".phone.home")
    assert page.locator(".phone h1").inner_text() == back["finished"].format(night=two) and page.locator(".was-read").count() == 2
    assert page.locator(".tabs .due").count() == 0 and [number for _, number in alone.counted] == [card["number"] for card in (*NIGHT, *NIGHT_TWO)]
    assert len(alone.said("hello")) == 1 and alone.made == 1 and alone.said("restart") == [] and alone.you["furthest"] == ends
    assert "undefined" not in everything(page) and "null" not in everything(page)


def to_the_end_of(page, server, last, way):
    if way == "ear":
        return page.wait_for_selector(".keep", timeout=12000)
    page.wait_for_selector(".page")
    while server.you["furthest"] < last:
        page.wait_for_timeout(STILL)
        lines = seen(page)
        if lines[-1] < last:
            scroll_to(page, lines[-1])
    tap(page, "cards")
    page.wait_for_selector(".keep")


def its_cards(page, way, cards, code, says):
    """The three of this night, and no other; then its end stands there again."""
    assert wall(page).startswith(says)
    for card in cards:
        assert question(page) == card["question"][code]
        tap(page, "show")
        tap(page, "remembered")
    page.wait_for_selector(".phone.the-end" if way == "ear" else ".page")


def ask(page, server, way):
    """In writing, in the middle of it; and on from there."""
    if way == "ear":
        tap(page, "pause")
        tap(page, "ask")
        tap(page, "type")
    else:
        tap(page, "ask")
    page.locator("textarea").fill("?")
    tap(page, "send")
    page.wait_for_selector(".told")
    tap(page, "go_on")
    wait_for(page, lambda: server.you["place"] == ("reading" if way == "ear" else "text"))
    assert server.paid == 1
