"""One evening of talks on one page that is never loaded again: an invitation let go, a talk, back to the book, invited anew, the end of
that talk, and one more. Nothing of one talk is left in the next."""

import pytest

from tests.page_alone_browser import has, tap
from tests.page_browser import until, wait_for
from tests.page_hindi import LANGUAGES
from tests.page_server import FIRST
from tests.page_talk_browser import browser, club, everything, is_open, opens, svaram, text, told, tracks  # noqa: F401
from tests.page_talk_screens import QUOTE, THIS_WAY, a_fact, says
from tests.page_talk_server import ME, NUMBER, a_club
from tests.phone import words_in

pytestmark = pytest.mark.browser


def _together(code, key, **values):
    words = words_in(code)["together"]
    for part in key.split("."):
        words = words[part]
    return words.format(**values)


def _inside(page, calls):
    """`calls`: so many rooms this page has been in by now; while the book is read it is in its reader's own."""
    page.wait_for_selector(".talk")
    until(page, f"call.rooms.length === {calls} && call.room")
    page.evaluate("call.join('p-1'); call.join('p-3'); call.join('svaram')")
    assert not is_open(page) and has(page, "talk"), "whoever comes in is muted"
    assert page.locator(".board").count() == 0


@pytest.mark.parametrize("code", LANGUAGES)
def test_an_evening_of_talks_without_loading_the_page_again(club, opens, code):  # noqa: F811
    club.speaks(code)
    club.be(code, "paused", "Asha").people = [{**one, "line": FIRST + 9} for one in a_club(3, away=2)]
    club.may_discuss = True
    page = opens(code)
    tap(page, "go_on")
    until(page, "book() && !book().paused")

    # Somebody wants to talk: not now.
    club.opens(by=3, line=FIRST + 9, invited_ms=30_000).tell_state()
    page.wait_for_selector(f"text={_together(code, 'wants_to_talk', name='Meera')}")
    assert text(page, ".asks-you .about") == _together(code, "ahead_of_you")
    tap(page, "not_now")
    page.wait_for_selector(".asks-you", state="detached")
    club.ends("one_left")
    assert not page.evaluate("book().paused")

    # This reader stops the book to talk, says something, and asks.
    club.people = a_club(3)
    tap(page, "discuss")
    _inside(page, 2)
    until(page, "book().paused")
    tap(page, "talk")
    until(page, "call.published.length === 1")
    a_fact(page, code)
    assert text(page, ".board h1") == THIS_WAY[code]
    tap(page, "ask_svaram")
    until(page, "call.told.length === 1")
    svaram(page, "asked", person=ME)
    tap(page, "svaram_done")
    svaram(page, "thinking")
    svaram(page, "asked", person=None)
    says(page, "answer", [QUOTE[code]], q=8)
    page.wait_for_selector(".rests", state="detached")
    assert text(page, ".board h1") == QUOTE[code]
    assert told(page) == ["ask", "done"] and is_open(page), "it was open before the question, and is open after it"

    # Back to the book, alone, and asked again by the others, who talk on.
    tap(page, "go_on")
    wait_for(page, lambda: club.you["place"] == "reading")
    assert not is_open(page)
    club.opens(by=1, invited_ms=30_000).tell_state()
    tap(page, "join")
    _inside(page, 4)

    # That talk goes quiet, and a new one begins with nothing of the old.
    svaram(page, "cannot")
    page.wait_for_selector('button[data-press="ask_svaram"]', state="detached")
    club.ends("quiet")
    page.wait_for_selector(f"text={_together(code, 'over.quiet')}")
    club.over = None
    club.opens(by=1, number=77).tell_state()
    page.wait_for_selector('button[data-press="ask_svaram"]')
    assert page.locator(".board").count() == 0 and not is_open(page)
    tap(page, "talk")
    until(page, "call.published.length === 2")
    assert tracks(page) == [f"talk-{NUMBER}", "talk-77"]
    assert page.evaluate("phone.asked.every(({ tap }) => tap)")
    assert [one["t"] for one in club.heard if one["t"] not in ("hello", "pass", "at")] == [
        "go_on", "not_now", "discuss", "call_svaram", "go_on", "join",
    ]  # fmt: skip
    assert everything(page)
