"""A club of the shelf in which nobody is: it says so, on its board and on its sheet, in words that are as true where nobody has ever been as where everybody has left; and with the first one who is in it the
sentence is gone, and nothing stands in its place."""

import re

import pytest

from tests.page_browser import settle, wait_for
from tests.page_clubs_browser import browser, clubs, opens, opens_the_sheet, says, tap, word  # noqa: F401
from tests.page_clubs_screens import REASONS, reasons
from tests.page_clubs_server import KANNADA, LONGEST, MOTHERS, OWN, SLOW, SUNDAY, THE_APPS
from tests.page_hindi import LANGUAGES, speaks_the_language_of_each_test

pytestmark = pytest.mark.browser
CODES = pytest.mark.parametrize("code", LANGUAGES)
in_its_language = speaks_the_language_of_each_test("clubs")


def boards(page):
    """{the word of a club: (what its board shows, what is read out of it)}"""
    return {one.get_attribute("data-value"): (one.inner_text(), one.get_attribute("aria-label")) for one in page.locator(".its-club").all()}


@CODES
def test_a_board_says_so_where_nobody_is_and_nothing_where_somebody_is(clubs, opens, code):  # noqa: F811
    nobody, _ = word(code, "empty")
    said = boards(opens(code))
    assert {one: (nobody in shown, nobody.rstrip(".।") in read_out) for one, (shown, read_out) in said.items()} == {
        **dict.fromkeys((SLOW, KANNADA, MOTHERS), (True, True)), **dict.fromkeys((LONGEST, SUNDAY, OWN), (False, False)),
    }  # fmt: skip


@CODES
def test_so_does_one_that_was_asked_for(clubs, opens, code):  # noqa: F811
    clubs.brings = reasons(code, SLOW, OWN)
    page = opens(code)
    says(page, "somebody")
    page.wait_for_selector(".three-of-them")
    said, (nobody, _) = boards(page), word(code, "empty")
    assert REASONS[code][SLOW] in said[SLOW][0] and nobody in said[SLOW][0] and nobody.rstrip(".।") in said[SLOW][1] and nobody not in said[OWN][0]


@CODES
@pytest.mark.parametrize(("club", "is_empty"), [(SLOW, True), (OWN, False), (SUNDAY, False)])
def test_its_sheet_says_it_too_and_that_one_can_make_a_start(clubs, opens, code, club, is_empty):  # noqa: F811
    page = opens(code)
    opens_the_sheet(page, club)
    assert page.locator(".wall > .nobody-in-it").all_inner_texts() == ([" ".join(word(code, "empty"))] if is_empty else [])
    assert page.locator(".foot [data-press=come_along]").count() == 1


def test_with_the_first_who_comes_in_it_is_gone_and_nothing_takes_its_place(clubs, opens):  # noqa: F811
    page = opens("en")
    settle(page)
    before, (nobody, _) = boards(page), word("en", "empty")
    clubs.stands([{**one, "empty": False} for one in THE_APPS], tell=True)
    wait_for(page, lambda: nobody not in page.locator(".clubs-hung").inner_text())
    now = boards(page)
    assert now[SLOW] == (before[SLOW][0].replace(f"\n{nobody}", ""), before[SLOW][1].replace(f". {nobody.rstrip('.')}", ""))


@CODES
def test_an_open_sheet_goes_along(clubs, opens, code):  # noqa: F811
    page = opens(code)
    opens_the_sheet(page, SLOW)
    clubs.stands([{**one, "empty": False} for one in THE_APPS], tell=True)
    wait_for(page, lambda: page.locator(".nobody-in-it").count() == 0)


@CODES
def test_the_words_hold_no_number_and_are_true_also_where_everybody_has_left(code):
    """"Nobody is here yet" would not be: what those wrote who have left stands there still."""
    said = " ".join(word(code, "empty"))
    assert not re.search(r"\d|\b(?:yet|first|one|two|no readers|0)\b|ಇನ್ನೂ|ಮೊದಲ|अभी तक|पहल", said) and len(word(code, "empty")) == 2
