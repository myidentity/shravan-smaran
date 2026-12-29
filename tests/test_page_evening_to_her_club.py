"""`/club` opened by its address by somebody who is in a club already: one quiet line leads to it. Only where this phone can open it, and only to a club that is hers."""

import json

import pytest

from tests.page_evening_browser import browser, evening, live, opens, press, wait_for  # noqa: F401
from tests.page_evening_screens import HELD, HER_CLUB, holds
from tests.page_hindi import LANGUAGES

pytestmark = pytest.mark.browser
LINE = "button[data-press=to_her_club]"
TO = {"en": f"To {HER_CLUB['en']}", "kn": f"{HER_CLUB['kn']} ಬಳಗಕ್ಕೆ", "hi": f"{HER_CLUB['hi']} में"}


@pytest.mark.parametrize("over", [False, True], ids=["an evening is open", "over for today"])
@pytest.mark.parametrize("code", LANGUAGES)
def test_it_leads_to_her_own_club_and_no_club_can_be_started(evening, opens, code, over):  # noqa: F811
    evening.speaks(code)
    evening.visit |= {"you": {"language": code}, "club": {"name": HER_CLUB[code]}, "over": over}
    page = opens(code, starts=True, known="hers", script=holds())
    assert page.locator(LINE).inner_text() == TO[code] and page.locator("[data-press=start_a_club]").count() == 0
    live(page)
    press(page, "to_her_club")
    page.wait_for_url(f"**/c/{HELD}")
    assert "hers" not in page.url


def test_it_is_one_quiet_line_under_the_press_that_joins(evening, opens):  # noqa: F811
    evening.visit |= {"club": {"name": HER_CLUB["en"]}}
    page = opens(starts=True, known="hers", script=holds())
    line, main = page.locator(LINE).bounding_box(), page.locator(".main").bounding_box()
    assert line["y"] >= main["y"] + main["height"] and line["height"] >= 48
    assert page.locator(LINE).evaluate("(one) => getComputedStyle(one).backgroundColor") == "rgba(0, 0, 0, 0)"


@pytest.mark.parametrize(
    ("club", "script"),
    [
        (None, ""),  # she is in none
        (None, holds()),  # the server knows better than her phone: her name there was freed
        ({"name": HER_CLUB["en"]}, ""),  # she came into it on another phone: from here nothing leads there
        ({"name": HER_CLUB["en"]}, holds(secret="somebody-elses")),  # two read on this phone, and this is the other one's club
    ],
    ids=["in none", "in none any more", "on another phone", "the other one's"],
)
def test_else_it_does_not_stand_there(evening, opens, club, script):  # noqa: F811
    evening.visit |= {"club": club}
    page = opens(starts=True, known="hers", script=script or None)
    assert page.locator(LINE).count() == 0 and page.locator("[data-press=join_now]").count() == 1
    assert json.loads(page.evaluate("localStorage.getItem('club:/')"))["secret"] == "hers"
