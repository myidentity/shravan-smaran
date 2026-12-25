"""One evening of a club from its address to the last line and back to the door, with the presses of every screen, and nothing loaded anew in between. On
the way no letter of another language is seen or read out, and Rajesh, who made the club, does what others do."""

import re

import pytest

from tests.page_screens import ANSWER, QUESTION
from tests.page_server import FIRST, a_night
from tests.page_together_browser import browser, club, friend, friends, live, phone, press, until, wait_for, words  # noqa: F401
from tests.page_together_fits import FITS

pytestmark = pytest.mark.browser
OTHER = {"en": "[\u0c80-\u0cff]", "kn": "[A-Za-z]"}


class Walk:
    def __init__(self, page, club, code):
        self.page, self.club, self.code = page, club, code

    def step(self, name, then):
        """Presses a button, waits for what has to come, and looks at the screen."""
        live(self.page)
        press(self.page, name)
        self.page.wait_for_selector(then)
        self.look()

    def look(self, free=False):
        said = re.sub(r"Rajesh|Amma|Our family book club|Allow|English|ಕನ್ನಡ(?=\n|$)", "", words(self.page))
        assert re.search(OTHER[self.code], said) is None, said
        assert self.page.evaluate(FITS, free) == []

    def svaram(self, **message):
        self.page.evaluate("(message) => call.svaram(message)", {"ask": self.club.asks, "q": 7, **message})
        self.look()

    def closed(self):
        return self.page.evaluate("phone.tracks.every((track) => track.readyState === 'ended')")


@pytest.mark.parametrize("code", ["en", "kn"])
def test_an_evening(club, phone, code):
    club.read(a_night(6, 1.5))
    club.people, club.count_ms = friends(1), 1500
    page = phone(locale=f"{code}-IN")
    walk = Walk(page, club, code)
    walk.look()
    page.fill("#name", "Amma")
    walk.step("come_in", "main.gather")
    walk.step("talk", "button[data-press=stop_talking]")
    until(page, "call.published.length")
    walk.step("start", "main.counting")
    page.wait_for_selector("main.evening")
    club.tell_state(people=[friend(0, "reading", FIRST + 1)], may_discuss=True)
    walk.look()
    assert walk.closed()
    until(page, "call.rooms.length === 2")
    page.evaluate("call.join('svaram')")
    walk.step("pause", "main.on-with-it")
    walk.step("ask", ".rings")
    walk.svaram(t="heard", text=QUESTION[code])
    walk.step("done", ".thinking")
    walk.svaram(t="thinking", text=QUESTION[code])
    walk.svaram(t="answer", text=ANSWER[code], kind="answer")
    walk.step("speak", ".rings")
    walk.step("back", "main.on-with-it")
    assert walk.closed()
    walk.step("go_on", "button[data-press=pause]")
    club.tell_state(people=[friend(0, "ended", FIRST + 5)])
    page.wait_for_selector("button[data-press=enough]", timeout=14_000)
    walk.look()
    until(page, "!call.room")
    club.tell_state(people=friends(1), may_discuss=False)
    walk.step("come_in", "main.gather")
    assert club.you["line"] == FIRST and walk.closed()
    assert page.locator("button.main").get_attribute("data-press") == "start", "the page knows that the night is over"
    walk.step("leave", "main.door")
    until(page, "!call.room")
    walk.step("come_in", "main.gather")
    assert [message["t"] for message in club.heard if "n" in message and message["t"] not in ("pass", "hello")] == [
        "language", "come_in", "start", "pause", "ask", "ask", "pause", "go_on", "ended", "come_in", "leave", "come_in",
    ]  # fmt: skip
