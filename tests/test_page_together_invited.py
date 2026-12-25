"""While somebody asks for a talk, the wall under the book is theirs: the invitation is its whole inside, and the book reads on above it."""

import pytest

from tests.page_server import FIRST
from tests.page_together_browser import browser, club, friends, phone, press, until  # noqa: F401

pytestmark = pytest.mark.browser
TALK = {"number": 8812734551, "line": FIRST + 2, "by": 1, "open_ms": 0, "invited_ms": 30_000}
OF_THE_BOOK = ("ask", "pause", "go_on", "discuss", "listen")


def where(page, name):
    return page.locator(f'button[data-press="{name}"]').evaluate_all("(all) => all.map((one) => one.closest('.wall, .field').classList[0])")


@pytest.mark.parametrize("place", ["reading", "paused"])
def test_the_invitation_is_the_inside_of_the_wall_and_nothing_of_it_stands_in_the_field(club, phone, place):
    club.be("en", "paused", "Amma", line=FIRST + 2).people = friends(3, "reading", FIRST + 2)
    club.may_discuss = True
    page = phone()
    if place == "reading":
        press(page, "go_on")
        until(page, "!book().paused")
    assert where(page, "ask") == ["wall"]
    club.tell_state(discussion=TALK)
    page.wait_for_selector('button[data-press="join"]')
    assert where(page, "join") == where(page, "not_now") == ["wall"]
    assert [name for name in OF_THE_BOOK if where(page, name)] == []
    assert page.evaluate("book().paused") is (place == "paused")
    club.tell_state(discussion={**TALK, "invited_ms": 0})
    page.wait_for_selector('button[data-press="join"]', state="detached")
    assert where(page, "ask") == ["wall"]
