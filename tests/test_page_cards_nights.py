"""The cards of two nights: at a night's end its own three come first and alone, whatever else is due; the others wait behind the tab, each night's under the sentence that names it."""

import pytest

from tests.page_alone_browser import STILL, alone, browser, has, opens, scroll_to, tap  # noqa: F401
from tests.page_browser import settle
from tests.page_cards_browser import behind, counts, head, question, wall
from tests.page_cards_server import NIGHT, NIGHT_TWO, OWN
from tests.page_server import FIRST, a_night, the_night_after

pytestmark = pytest.mark.browser
OF_ONE, OF_TWO = ([card["question"]["en"] for card in cards] for cards in (NIGHT, NIGHT_TWO))
A_LINE = 0.6  # seconds


@pytest.fixture
def ends(alone, opens):  # noqa: F811
    """She listens to the last line of a night, or has it before her. The two are eight lines each by ear, and thirty by eye."""

    def go(night=2, way="ear", held=lambda server: None, furthest=None):
        many = 8 if way == "ear" else 30
        one = a_night(lines=many, seconds_a_line=A_LINE)
        alone.read(one, the_night_after(one, lines=many, seconds_a_line=A_LINE))
        last = alone.book.numbered(night).last
        alone.be(line=last, way=way, furthest=last - 1 if furthest is None else furthest(alone.book.numbered(2)), finished=False)
        alone.gives, alone.gives_two = list(NIGHT), list(NIGHT_TWO)
        held(alone)
        page = opens(wait="[data-press=go_on]")
        tap(page, "go_on")
        if way == "eye":
            page.wait_for_selector(".page")
            settle(page)
            page.wait_for_timeout(STILL)
            page.wait_for_selector('.wall button[data-press="cards"]' if night == 2 else ".goes-over")  # after One it goes on under the text
        elif night == 1:  # and by ear by itself: she stops it at the end
            page.wait_for_selector(".the-turn", timeout=15000)
            tap(page, "pause")
        return page

    return go


def older(server):
    """One's cards and a question of hers have come back today."""
    server.hold(*NIGHT[:2], OWN)


def and_press_all(page, first, *more):
    """[(the question, what is said over it, the edges behind it)] of these cards, each pressed."""
    seen = []
    for _ in (first, *more):
        page.wait_for_selector(".keep:not(.turned)")
        seen.append((question(page), wall(page).removesuffix(" Show it"), behind(page)))
        tap(page, "show")
        tap(page, "forgot")
    return seen


@pytest.mark.parametrize("way", ["ear", "eye"])
def test_at_the_end_of_two_its_own_three_come_alone_though_older_ones_are_due(alone, ends, way):  # noqa: F811
    page = ends(way=way, held=older)
    if way == "eye":
        tap(page, "cards")
    seen = and_press_all(page, *OF_TWO)
    assert seen == [
        (OF_TWO[0], "You reached Milestone Two. Three small cards, so that it stays with you.", 2),
        (OF_TWO[1], "And the next one.", 1),
        (OF_TWO[2], "And the next one.", 0),
    ], "it is not the last one for today: others wait behind the tab"
    page.wait_for_selector(".phone.the-end" if way == "ear" else ".page")
    counts(page, alone, *(("forgot", card["number"]) for card in NIGHT_TWO))
    if way == "eye":
        page.wait_for_selector('.wall button[data-press="cards"]')
    tap(page, "leave")
    page.wait_for_selector(".tabs .due")
    tap(page, "cards")
    page.wait_for_selector(".keep")
    assert head(page) == "Three cards came back." and question(page) == OF_ONE[0] and has(page, "not_today")


def test_the_way_to_those_that_wait_stands_there_at_once(alone, ends):  # noqa: F811
    """By eye, before the server has answered the last press."""
    page = ends(way="eye", held=older)
    tap(page, "cards")
    page.wait_for_selector(".keep")
    alone.silent.add("forgot")
    and_press_all(page, *OF_TWO)
    page.wait_for_selector(".page")
    assert has(page, "cards")


def test_nothing_older_due_the_last_of_them_is_the_last_for_today(alone, ends):  # noqa: F811
    page = ends(held=lambda server: server.hold(*NIGHT, due=3))
    assert [said for _, said, _ in and_press_all(page, *OF_TWO)][-1] == "And the last one for today."
    page.wait_for_selector(".phone.the-end")
    tap(page, "leave")
    page.wait_for_selector(".phone.home")
    assert page.locator(".tabs .due").count() == 0


@pytest.mark.parametrize("way", ["ear", "eye"])
def test_who_hears_both_nights_in_one_evening_gets_all_six(alone, ends, way):  # noqa: F811
    """One's three were left at its end: they are new, and given today, as Two's are."""
    page = ends(way=way, held=lambda server: server.hold(*NIGHT, new=True))
    if way == "eye":
        tap(page, "cards")
    page.wait_for_selector(".keep")
    assert question(page) == OF_TWO[0] and wall(page).startswith("You reached Milestone Two. Three small cards, ") and behind(page) == 2
    tap(page, "back_to_it")
    tap(page, "leave")
    page.wait_for_selector(".tabs .due")
    tap(page, "cards")
    seen = and_press_all(page, *OF_ONE, *OF_TWO)
    three, following = "Three small cards, so that it stays with you.", "And the next one."
    assert seen == [
        (OF_ONE[0], f"You reached Milestone One. {three}", 2), (OF_ONE[1], following, 1), (OF_ONE[2], following, 0),
        (OF_TWO[0], f"You reached Milestone Two. {three}", 2), (OF_TWO[1], following, 1), (OF_TWO[2], "And the last one for today.", 0),
    ]  # fmt: skip
    page.wait_for_selector(".resting")
    assert head(page) == "That’s all for today." and page.locator(".in-tree .scene").count() == 3
    counts(page, alone, *(("forgot", card["number"]) for card in (*NIGHT, *NIGHT_TWO)))


@pytest.mark.parametrize("way", ["ear", "eye"])
def test_at_the_end_of_one_heard_again_no_card_of_two_comes(alone, ends, way):  # noqa: F811
    """She finished Two today, left its cards, and has gone back to One."""
    page = ends(night=1, way=way, held=lambda server: server.hold(*NIGHT, due=3).hold(*NIGHT_TWO, new=True), furthest=lambda two: two.last)
    if way == "ear":
        page.wait_for_selector(".phone.the-end")
        page.wait_for_timeout(300)
        assert page.locator(".keep").count() == 0 and page.locator(".headline").inner_text() == "You reached Milestone One."
    tap(page, "leave")
    tap(page, "cards")
    page.wait_for_selector(".keep")
    assert question(page) == OF_TWO[0] and "You reached Milestone Two." in wall(page), "behind the tab they say whose they are"


def test_what_was_given_today_comes_before_what_came_back_and_neither_is_said_of_the_other(alone, opens):  # noqa: F811
    """On the first screen's tab, the same day."""
    alone.be(line=FIRST).hold(*NIGHT[:2], new=True).hold(OWN)
    page = opens()
    tap(page, "cards")
    seen = and_press_all(page, *OF_ONE[:2])
    assert [said for _, said, _ in seen] == ["You reached Milestone One. Two small cards, so that it stays with you.", "And the next one."]
    page.wait_for_selector(".keep:not(.turned)")
    assert head(page) == "A card came back." and question(page) == OWN["question"]["en"] and has(page, "not_today")


def test_new_cards_of_two_nights_on_a_later_day_each_say_whose_they_are(alone, opens):  # noqa: F811
    alone.be(line=alone.book.numbered(2).last).hold(*NIGHT, *NIGHT_TWO, new=True)
    alone.turn(1)
    page = opens(wait=".tabs")
    tap(page, "cards")
    seen = and_press_all(page, *OF_ONE, OF_TWO[0])
    assert [said.split(".")[0] for _, said, _ in seen] == ["You reached Milestone One", "And the next one", "And the next one", "You reached Milestone Two"]
