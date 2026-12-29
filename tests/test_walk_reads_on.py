"""By eye from one milestone into the next on the same page, through the real page, the real server and the real Svaram, with a made-up Sarvam. What stands on the screen of the next one and has not counted as
read is told to nobody who asks: the model is given nothing of it. As soon as it has counted, the same question may be told from it. The page is never loaded again, but where that is what is tried."""

import sqlite3

import pytest

from tests.hand import REMEMBERED, Hand
from tests.made_night import CALLED, LAST, LINES_OF_TWO, TWO_FIRST, TWO_LAST, WHO_IN_TWO
from tests.page_alone_browser import STILL, everything, scroll_to, seen, tap
from tests.page_browser import browser, wait_for  # noqa: F401
from tests.phone import words_in
from tests.test_page_reads_on import CUT, lines
from tests.test_walk_night_two import asks_in_writing, everything_given, opens, reads_on_to  # noqa: F401

pytestmark = pytest.mark.browser
CODES = pytest.mark.parametrize("code", ["en", "kn"])
WHO = {"en": "Who rowed the boat?", "kn": "ದೋಣಿ ನಡೆಸಿದ್ದು ಯಾರು?"}


def cards_of(app):
    """[(the card, the day on which it was given)], as the store has them."""
    with sqlite3.connect(app.folder / "club.db") as db:
        return db.execute("SELECT card, given FROM my_cards WHERE card IS NOT NULL ORDER BY card").fetchall()


def of_two(app, code):
    """What the model has been given of Milestone Two so far."""
    given = everything_given(app.typed)
    return [line for line in LINES_OF_TWO["en"].values() if line in given] + [line for line in LINES_OF_TWO[code].values() if line in given]


def comes_to_the_end_of_one(app, page):
    """She reads it by eye. Its last line stands whole, low on her screen; what comes under it is out of sight, or cut."""
    tap(page, "begin", "eye")
    page.wait_for_selector(".page [data-line]")
    page.wait_for_timeout(STILL + 200)
    for line in range(seen(page)[-1], LAST + 1, 2):
        page.evaluate(CUT, min(line + 1, LAST))
        page.evaluate("document.querySelector('.page').scrollBy(0, 9)")
        page.wait_for_timeout(STILL + 200)
    wait_for(page, lambda: app.her["furthest"] == LAST)
    page.wait_for_selector(f".page [data-line='{TWO_FIRST}']")


def back_to_the_text(page):
    tap(page, "go_on")
    page.wait_for_selector(".wall [data-press=ask]")


@CODES
def test_what_has_not_counted_is_told_to_nobody_and_what_has_is(opens, code):  # noqa: F811
    app = opens(code)
    page, loaded = app.open(), []
    page.on("domcontentloaded", lambda page: loaded.append(page.url))
    comes_to_the_end_of_one(app, page)
    page.evaluate(CUT, TWO_FIRST)
    page.wait_for_timeout(STILL + 300)
    assert seen(page)[-1] == LAST and TWO_FIRST in lines(page) and page.locator(".wall h1").count() == 0, "Two's first line is on the screen, and is cut by its edge"
    app.is_hers(page, words_in(code)["back"]["cards_wait"])  # it is her cards that wait, and nobody else

    # Asked now, it is not told: her row and the row of the question say One's last line, and the model is given nothing of Two.
    asks_in_writing(page, WHO[code])
    page.wait_for_selector(".answer")
    assert set(app.asked_up_to()) == {LAST} and (app.her["line"], app.her["furthest"]) != (TWO_FIRST, TWO_FIRST) and app.her["furthest"] == LAST
    assert of_two(app, code) == [] and WHO_IN_TWO not in everything_given(app.typed)

    # She scrolls on: its first lines count, and the same question is told from them, and from no later one.
    back_to_the_text(page)
    scroll_to(page, TWO_FIRST)
    page.wait_for_timeout(STILL + 300)
    here = seen(page)[-1]
    wait_for(page, lambda: app.her["furthest"] == here)
    assert here >= TWO_FIRST and app.her["line"] == TWO_FIRST and app.her["place"] == "text"
    app.typed.line = TWO_FIRST
    asks_in_writing(page, WHO[code])
    page.wait_for_selector(".answer")
    assert app.asked_up_to()[-1] == here and set(app.asked_up_to()) == {LAST, here} and LINES_OF_TWO["en"][TWO_FIRST] in everything_given(app.typed)
    assert all(LINES_OF_TWO["en"][line] not in everything_given(app.typed) for line in range(here + 1, TWO_LAST + 1))
    app.is_hers(page, words_in(code)["back"]["cards_wait"])  # it is her cards that wait, and nobody else
    assert loaded == []


@CODES
def test_ones_cards_are_made_once_and_wait_under_cards_and_its_end_was_no_press(opens, code):  # noqa: F811
    app = opens(code)
    page, words = app.open(), words_in(code)
    comes_to_the_end_of_one(app, page)
    of_one = cards_of(app)
    assert len(of_one) == 3
    over = " ".join(page.locator(".goes-over").inner_text().split())
    assert words["back"]["finished"].format(night=words["alone"]["nights"][0]) in over and words["back"]["cards_wait"] in over and CALLED[code] in over
    scroll_to(page, TWO_FIRST)
    page.wait_for_timeout(STILL + 300)
    wait_for(page, lambda: app.her["furthest"] >= TWO_FIRST)
    assert cards_of(app) == of_one
    reads_on_to(page, TWO_LAST)
    wait_for(page, lambda: app.her["furthest"] == TWO_LAST)
    page.wait_for_selector(".wall h1")
    assert len(cards_of(app)) == 6 and cards_of(app)[:3] == of_one
    tap(page, "leave")
    page.wait_for_selector(".phone.home")
    hand = Hand(page, code, app.night)
    hand.press("tab_cards")
    for night in app.night.nights:
        for card in night.cards():
            hand.turns_the_nights(card, 3, REMEMBERED)
    hand.sees(hand.words["all_done"])


def test_asked_with_ones_last_and_twos_first_line_whole_on_one_screen_both_count_in_their_order(opens):  # noqa: F811
    """She presses before a second is over: what stands whole on the screen counts at the press. One is finished once, and the question may be told what stood there."""
    app = opens("en")
    page = app.open()
    comes_to_the_end_of_one(app, page)
    of_one = cards_of(app)
    page.evaluate(CUT, TWO_FIRST)
    page.wait_for_timeout(STILL + 300)
    assert app.her["furthest"] == LAST
    page.wait_for_timeout(850)
    scroll_to(page, LAST)
    shown = seen(page)
    assert shown[0] == LAST and shown[-1] >= TWO_FIRST
    page.locator("button[data-press=ask]").click()
    tap(page, "type")
    page.locator("textarea").fill("Who rowed the boat?")
    tap(page, "send")
    page.wait_for_selector(".answer")
    assert set(app.asked_up_to()) == {shown[-1]} and app.her["furthest"] == shown[-1] and app.her["line"] == TWO_FIRST and cards_of(app) == of_one


def test_loaded_anew_in_two_she_is_where_she_was(opens):  # noqa: F811
    app = opens("en")
    page = app.open()
    comes_to_the_end_of_one(app, page)
    scroll_to(page, TWO_FIRST)
    page.wait_for_timeout(STILL + 300)
    scroll_to(page, TWO_FIRST + 2)
    page.wait_for_timeout(STILL + 300)
    wait_for(page, lambda: app.her["line"] == TWO_FIRST + 2)
    furthest = app.her["furthest"]
    page.reload()
    page.wait_for_selector(".phone:not(.awaited) [data-press=go_on], .phone.home")
    assert app.her["line"] == TWO_FIRST + 2 and app.her["furthest"] == furthest
    if furthest < TWO_LAST:
        tap(page, "go_on")
        page.wait_for_selector(".page [data-line]")
        page.wait_for_timeout(STILL)
        assert lines(page)[0] == TWO_FIRST and seen(page)[0] == TWO_FIRST + 2 and "You reached" not in everything(page)
