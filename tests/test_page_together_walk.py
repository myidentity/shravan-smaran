"""One evening of a club from its address to the last line and back to the door, with the presses of every screen, and nothing loaded anew in between. On
the way no letter of another language is seen or read out, and Rajesh, who made the club, does what others do."""

import pytest

from tests.page_hindi import LANGUAGES, foreign
from tests.page_server import FIRST, a_night
from tests.page_texts import ANSWER, QUESTION
from tests.page_together_browser import browser, club, friend, friends, live, phone, press, until, wait_for, words  # noqa: F401
from tests.page_together_fits import FITS
from tests.page_together_paper import is_paper, on_paper

pytestmark = pytest.mark.browser
LISTENS = "button[data-press=done]:not([aria-disabled])"  # the microphone is open


class Walk:
    own = ()  # what stands there as somebody said it, in another language

    def __init__(self, page, club, code):
        self.page, self.club, self.code = page, club, code

    def step(self, name, then, screen=None):
        """Presses a button, waits for what has to come, and looks at the screen: `screen` is its name where the book is read."""
        live(self.page)
        press(self.page, name)
        self.page.wait_for_selector(then)
        self.look(screen)

    def look(self, screen=None):
        said = words(self.page)
        assert foreign(said, self.code, *self.own, "Rajesh", "Amma", "Our family book club", "Allow") == [], said
        assert (on_paper(self.page, screen, self.code) if is_paper(self.page, screen) else self.page.evaluate(FITS, False)) == []

    def svaram(self, screen, **message):
        self.page.evaluate("(message) => call.svaram(message)", {"ask": self.club.asks, "q": 7, **message})
        self.look(screen)

    def closed(self):
        return self.page.evaluate("phone.tracks.every((track) => track.readyState === 'ended')")


@pytest.mark.parametrize("code", LANGUAGES)
def test_an_evening(club, phone, code):
    club.speaks(code)
    club.read(a_night(6, 1.5))
    club.people, club.count_ms = friends(1), 1500
    page = phone(locale=f"{code}-IN")
    walk = Walk(page, club, code)
    walk.look()
    page.fill("#name", "Amma")
    walk.step("be", "button[data-press=come_in]")
    walk.step("come_in", "main.gather")
    walk.step("talk", "button[data-press=stop_talking]")
    until(page, "call.published.length")
    walk.step("start", "main.counting")
    page.wait_for_selector("main.sheet")
    club.tell_state(people=[friend(0, "reading", FIRST + 1)], may_discuss=True)
    page.wait_for_selector("button[data-press=discuss]")
    walk.look("book_two")
    assert walk.closed()
    until(page, "call.rooms.length === 2")
    page.evaluate("call.join('svaram')")
    walk.step("pause", ".place-kept", "stopped_with_friends")
    walk.step("ask", LISTENS, "asking")
    walk.svaram("asking", t="heard", text=QUESTION[code])
    walk.step("done", "button[data-press=mic_off]", "thinking")
    walk.svaram("thinking", t="thinking", text=QUESTION[code])
    walk.svaram("answered", t="answer", text=ANSWER[code], kind="answer")
    walk.step("speak", LISTENS, "asking")
    walk.step("back", "button[data-press=discuss]", "stopped_with_friends")
    assert walk.closed()
    walk.step("go_on", "button[data-press=pause]", "book_two")
    club.tell_state(people=[friend(0, "ended", FIRST + 5)])
    page.wait_for_selector("button[data-press=enough]", timeout=14_000)
    walk.look("the_end_with_one")
    until(page, "!call.room")
    club.tell_state(people=friends(1), may_discuss=False)
    walk.step("come_in", "main.gather")
    assert club.you["line"] == FIRST and walk.closed()
    assert page.locator("button.main").get_attribute("data-press") == "start", "the page knows that the night is over"
    walk.step("leave", "main.our-club")
    until(page, "!call.room")
    walk.step("come_in", "main.gather")
    assert [message["t"] for message in club.heard if "n" in message and message["t"] not in ("pass", "hello")] == [
        "be", "come_in", "start", "pause", "ask", "ask", "pause", "go_on", "ended", "come_in", "leave", "come_in",
    ]  # fmt: skip
