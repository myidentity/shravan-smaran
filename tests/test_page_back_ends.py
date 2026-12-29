"""The two ends of the night at her own book lead to what she kept from it: a plain press, there also when no card waits today, and never where the night has no card."""

import pytest

from tests import page_alone_screens
from tests.page_alone_browser import alone, browser, opens, tap  # noqa: F401
from tests.page_cards_server import NIGHT
from tests.page_letters_end_screens import of_a_club

pytestmark = pytest.mark.browser
PRESSES = "all => all.map((one) => one.dataset.press)"
SHELF = "The whole shelf"  # Milestone One alone is here
LATER = {"due": 3}  # days until they come back


def on_the_wall(page):
    return page.locator(".wall button").evaluate_all(PRESSES)


def by_ear(alone, opens, *, cards=(), script=None):  # noqa: F811
    alone.read(page_alone_screens.a_book(), None)
    alone.be(line=alone.last, finished=False)
    cards and alone.hold(*cards, **LATER)
    page = opens(script=script)
    tap(page, "go_on")
    page.wait_for_selector(".phone.the-end")
    page.wait_for_selector(".wall [data-press=shelf]")  # the server has said that no later one is here
    return page


def by_eye(alone, opens, *, cards=(), new=False, script=None):  # noqa: F811
    alone.read(page_alone_screens.a_book(), None)
    alone.be(line=alone.last, way="eye", finished=False)
    cards and alone.hold(*cards, new=new, due=0 if new else LATER["due"])
    page = opens(script=script)
    tap(page, "go_on")
    page.wait_for_selector(".page")
    page.wait_for_timeout(1300)  # the text has stood still for a second
    return page


@pytest.mark.parametrize(("cards", "script", "presses", "main"), [
    (NIGHT, None, ["read", "restart", "share_kept", "ask", "shelf"], SHELF),
    (NIGHT, of_a_club(), ["read", "restart", "share_kept", "ask", "shelf", "to_letters"], "Write to them"),
    ((), None, ["read", "restart", "ask", "shelf"], SHELF),
])  # fmt: skip
def test_by_ear(alone, opens, cards, script, presses, main):  # noqa: F811
    page = by_ear(alone, opens, cards=cards, script=script)
    assert on_the_wall(page) == presses and page.locator(".wall .main").inner_text() == main
    if cards:
        assert page.locator("[data-press=share_kept]").inner_text() == "Share what you kept"


@pytest.mark.parametrize(("cards", "new", "script", "presses", "main"), [
    (NIGHT, True, None, ["share_kept", "ask", "shelf", "cards"], "See the cards"),
    (NIGHT, False, None, ["share_kept", "ask", "shelf"], SHELF),
    (NIGHT, True, of_a_club(), ["share_kept", "ask", "cards", "shelf", "to_letters"], "Write to them"),
    (NIGHT, False, of_a_club(wrote=True), ["share_kept", "ask", "shelf", "to_letters"], "See what they wrote"),
    ((), False, None, ["ask", "shelf"], SHELF),
])  # fmt: skip
def test_by_eye(alone, opens, cards, new, script, presses, main):  # noqa: F811
    page = by_eye(alone, opens, cards=cards, new=new, script=script)
    assert on_the_wall(page) == presses
    assert page.locator(".wall .main").all_inner_texts() == ([main] if main else [])
    assert "You reached Milestone One." in page.locator(".wall").inner_text()


def test_in_the_middle_of_a_second_reading_it_is_not_there(alone, opens):  # noqa: F811
    alone.read(page_alone_screens.a_book())
    alone.be(line=page_alone_screens.LINE, furthest=alone.last, way="eye", finished=False).hold(*NIGHT, **LATER)
    page = opens()
    tap(page, "go_on")
    page.wait_for_selector(".page")
    page.wait_for_timeout(1300)
    assert on_the_wall(page) == ["ask"]


@pytest.mark.parametrize(("brought", "end"), [(by_ear, ".phone.the-end"), (by_eye, ".page")])
def test_it_opens_the_picture_and_the_arrow_leads_back_to_the_end(alone, opens, brought, end):  # noqa: F811
    page = brought(alone, opens, cards=NIGHT)
    tap(page, "share_kept")
    page.wait_for_selector(".sending")
    tap(page, "leave_kept")
    page.wait_for_selector(end)
    page.wait_for_selector("[data-press=share_kept]")
