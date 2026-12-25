"""One evening from the link to the last line and back to the door, with every button pressed once, and nothing loaded
anew in between. On the way no letter of another language is seen."""

import re

import pytest

from tests.page_browser import browser, club, live, phone, press, until, wait_for, words  # noqa: F401
from tests.page_screens import ANSWER, QUESTION
from tests.page_server import FIRST, a_night, somebody

pytestmark = pytest.mark.browser
OTHER = {"en": "[\u0c80-\u0cff]", "kn": "[A-Za-z]"}


class Walk:
    def __init__(self, page, club, code):
        self.page, self.club, self.code = page, club, code

    def step(self, name, then):
        """Presses a button, waits for what has to come, and reads the screen."""
        live(self.page)
        press(self.page, name)
        self.page.wait_for_selector(then)
        self.look()

    def look(self):
        said = re.sub(r"Rajesh|Amma|Our family book club|Allow|\b[RA]\b", "", words(self.page))
        assert re.search(OTHER[self.code], said) is None, said

    def svaram(self, **message):
        self.page.evaluate("(message) => call.svaram(message)", {"ask": self.club.asks, "q": 7, **message})
        self.look()

    def closed(self):
        return self.page.evaluate("phone.tracks.every((track) => track.readyState === 'ended')")


@pytest.mark.parametrize("code", ["en", "kn"])
def test_an_evening(club, phone, code):
    club.read(a_night(5, 1.2))
    club.people, club.count_ms = [somebody(1, "Rajesh", 0, inviter=True)], 1500
    page = phone(locale=f"{code}-IN")
    walk = Walk(page, club, code)
    page.locator(f"button[data-value={code}]").click()
    page.wait_for_selector(".door")
    walk.step("come_in", ".name")
    page.fill("#name", "Amma")
    walk.step("give_name", ".room")
    walk.step("talk", "button[data-press=stop_talking]")
    until(page, "call.published.length")
    walk.step("start", ".count")
    page.wait_for_selector(".reading")
    assert walk.closed()
    until(page, "call.rooms.length === 2")
    page.evaluate("call.join('svaram')")
    walk.step("pause", "button[data-press=go_on]")
    walk.step("say_line", "button[data-press=go_on]")
    walk.step("ask", ".ear.on")
    walk.svaram(t="heard", text=QUESTION[code])
    walk.step("done", ".dots")
    walk.svaram(t="thinking", text=QUESTION[code])
    walk.svaram(t="answer", text=ANSWER[code], kind="answer")
    walk.step("say_answer", ".answer")
    walk.step("go_on", "button[data-press=pause]")
    assert walk.closed()
    page.wait_for_selector(".night-ended", timeout=12_000)
    until(page, "!call.room")
    walk.step("come_in", ".room")
    assert club.you["line"] == FIRST and walk.closed()
    walk.step("leave", ".door")
    until(page, "!call.room")
    walk.step("come_in", ".room")
    assert [message["t"] for message in club.heard if "n" in message and message["t"] not in ("pass", "hello")] == [
        "language", "come_in", "start", "pause", "ask", "go_on", "ended", "come_in", "leave", "come_in",
    ]  # fmt: skip
