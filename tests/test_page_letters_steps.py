"""The way through a club that writes, on its page: read the night, write to them, read what they wrote. The step that is hers now is lit, what is done has a tick, and
the main press says what it does."""

import pytest

from tests import page_club_nights_screens
from tests import page_letters_screens as screens
from tests.page_club_screens import FOUR, TWELVE, stands
from tests.page_letters_screens import MOTHER, TREE, at_the_page, closed, theirs
from tests.page_letters_server import club  # noqa: F401
from tests.page_server import a_night
from tests.page_together_browser import browser, phone, until, words  # noqa: F401
from tests.page_together_screens import YOU, _dark, bring
from tests.test_page_club_page import presses
from tests.test_page_letters_club_page import opened

pytestmark = pytest.mark.browser

WAY = ["Read to Milestone One", "Write to them", "Read what they wrote"]
STEPS = """() => [...document.querySelectorAll(".way-of-it li")].map((one) => ({
  word: one.querySelector("span").firstChild.data, lit: one.getAttribute("aria-current"), ticked: one.querySelector("i svg") !== null,
  number: one.querySelector("i").textContent, left: one.querySelector("small")?.innerText ?? null, told: one.getAttribute("aria-label"),
}))"""


def of(page):
    """{lit: which step, ticks: which of them, left: what stands under each}, counted from 1."""
    steps = page.evaluate(STEPS)
    assert [one["word"] for one in steps] == WAY
    assert [one["number"] for one in steps] == ["" if one["ticked"] else str(k + 1) for k, one in enumerate(steps)], "a number, or a tick in its place"
    return {
        "lit": [k + 1 for k, one in enumerate(steps) if one["lit"] == "step"],
        "ticks": [k + 1 for k, one in enumerate(steps) if one["ticked"]],
        "left": [one["left"] for one in steps],
    }


def she_waits(club, code):  # noqa: F811
    at_the_page(club, code)
    club.has(1, TREE[code], code, you=True, name=YOU)


@pytest.mark.parametrize(("so", "lit", "ticks", "left", "main"), [
    (screens.not_begun, [1], [], "6 minutes", "Read to Milestone One"),
    (closed, [1], [], "2 minutes left", "Read on"),
    (screens.nobody_has_written, [2], [1], None, "Write to them"),
    (screens.they_have_written, [3], [1], None, "See what they wrote"),
    (screens.she_and_another, [3], [1, 2], None, "See what they wrote"),
    (she_waits, [], [1, 2], None, "See what you wrote"),
])  # fmt: skip
def test_the_step_that_is_hers_is_lit_what_is_done_has_a_tick_and_the_press_says_what_it_does(club, phone, so, lit, ticks, left, main):  # noqa: F811
    club.read(a_night(seconds_a_line=12))
    so(club, "en")
    page = opened(phone)
    if left:
        page.wait_for_selector(".way-of-it small")
    assert of(page) == {"lit": lit, "ticks": ticks, "left": [left, None, None]}
    assert page.locator(".main").inner_text() == main and page.locator(".meta").count() == 0
    wall = page.locator(".wall").inner_text()
    assert "And then?" not in wall and "finished" not in wall and "not begun" not in wall, "the tick and the light say it"


def test_the_steps_are_read_out_as_a_way_and_what_is_done_is_said(club, phone):  # noqa: F811
    screens.nobody_has_written(club, "en")
    page = opened(phone)
    assert page.locator("ol.way-of-it").get_attribute("aria-label") == "The way"
    assert [one["told"] for one in page.evaluate(STEPS)] == ["Read to Milestone One, done", None, None]
    assert page.locator(".way-of-it i:not([aria-hidden=true])").count() == 0, "a number is no word"


def test_the_steps_go_on_by_themselves_on_an_open_page(club, phone):  # noqa: F811
    at_the_page(club, "en")
    page = opened(phone)
    assert of(page)["lit"] == [2]
    number = theirs(club, 0, MOTHER, "en")
    club.tell_letters()
    until(page, "document.querySelector('.way-of-it li:last-child').getAttribute('aria-current') === 'step'")
    club.goes(number)
    club.has(1, TREE["en"], you=True)
    club.tell_letters()
    page.wait_for_selector("text=You have written.")
    assert of(page)["lit"] == [] and of(page)["ticks"] == [1, 2]


@pytest.mark.parametrize("kind", ["together", "apart"])
@pytest.mark.parametrize("people", [FOUR, TWELVE])
def test_a_club_of_another_way_has_no_steps_and_its_page_says_what_it_said(club, phone, kind, people):  # noqa: F811
    """`everybody` is one for them all: with more than four the part's name and the minutes stand under the bar."""
    club.read(a_night(seconds_a_line=12))
    stands(club, "en", people, kind=kind)
    page = phone(wait="main.our-club")
    until(page, "document.querySelector('.wall').innerText.includes('2 minutes left')")
    assert page.locator(".way-of-it").count() == 0
    if people is TWELVE:
        assert page.locator(".wall .meta").inner_text().split("\n") == ["The banyan tree", "2 minutes left"]


def test_a_connection_that_is_looked_for_has_a_row_under_the_steps(club, phone):  # noqa: F811
    club.read(a_night(seconds_a_line=12))
    closed(club, "en")
    page = opened(phone)
    page.wait_for_selector("text=It opens when you finish")
    _dark(club, page)
    assert page.locator(".wall > .meta .seeking").count() == page.locator(".seeking").count() == 1
    assert "It opens when" not in words(page) and of(page) == {"lit": [1], "ticks": [], "left": ["2 minutes left", None, None]}


@pytest.mark.parametrize("mine", ["not_begun", "begun"])
def test_who_started_it_has_the_invitation_as_a_line_under_the_press(club, phone, mine):  # noqa: F811
    """Somebody has come: to send it once more is not what she does first."""
    at_the_page(club, "en", mine=mine, started=True)
    page = opened(phone)
    assert presses(page)[-2:] == ["read_on", "invite"]
    send, on = (page.locator(f"[data-press={name}]").bounding_box() for name in ("invite", "read_on"))
    assert send["y"] >= on["y"] + on["height"]


def test_where_a_second_press_stands_over_the_main_one_it_is_beside_that_and_as_quiet(club, phone):  # noqa: F811
    """Under them it would take the row in which the letters hang."""
    page = bring("two_nights_of_twelve_who_started_it", club, "en", phone, page_club_nights_screens.SCREENS)
    send, older, main = (page.locator(f"[data-press={name}]").bounding_box() for name in ("invite", "letters", "read_on"))
    assert send["x"] + send["width"] <= older["x"] and older["y"] <= send["y"] + send["height"] / 2 <= older["y"] + older["height"] < main["y"]
    assert page.locator("[data-press=invite]").evaluate("one => one.matches('.with-others')")


@pytest.mark.parametrize(("mine", "started", "says"), [("begun", True, True), ("not_begun", False, True), ("not_begun", True, False)])
def test_the_sentence_that_it_is_closed_gives_its_room_only_for_the_invitation(club, phone, mine, started, says):  # noqa: F811
    at_the_page(club, "en", mine=mine, started=started)
    theirs(club, 2, MOTHER, "en")
    page = opened(phone)
    assert ("It opens when you finish" in words(page)) is says and page.locator(".envelope:not(.is-open)").count() == 1


@pytest.mark.parametrize(("mine", "lit", "ticks", "left", "main"), [
    ("finished", [2], [1], None, "Write to them"), ("begun", [1], [], "2 minutes left", "Read on"), ("not_begun", [1], [], "6 minutes", "Read to Milestone One"),
])  # fmt: skip
def test_a_page_that_a_newer_one_has_replaced_keeps_her_steps_and_nothing_of_the_others(club, phone, mine, lit, ticks, left, main):  # noqa: F811
    club.read(a_night(seconds_a_line=12))
    at_the_page(club, "en", mine=mine)
    theirs(club, 0, MOTHER, "en")
    page = opened(phone)
    page.wait_for_selector("text=Rajesh has written.")
    club.say({"t": "replaced"})
    page.wait_for_selector("text=After Milestone One")
    assert of(page) == {"lit": lit, "ticks": ticks, "left": [left, None, None]} and page.locator(".main").inner_text() == main
