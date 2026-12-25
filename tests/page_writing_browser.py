"""The pretend phone where somebody of a club writes to the others, and a server that keeps what is sent as `server/letters_kept.py` does: the same number twice is one letter, more than
500 are refused, and the answer may be lost although the letter is kept."""

import asyncio
import threading

import pytest

from tests.page_browser import browser, live, opener, phone, press, settle, until, wait_for, words  # noqa: F401
from tests.page_together_browser import TogetherServer

MOST = 500
YOU = "Asha"
FINISHED = 281  # the last line of the stand-in's night
FIELD = "#letter"


def reader(name, language="kn", colour=1):
    return {"name": name, "colour": colour, "language": language}


def wrote(name, words, number, you=False, colour=1):
    return {"number": number, "name": name, "colour": colour, "you": you, "words": words, "own": None, "comes": False}


class WritingServer(TogetherServer):
    """`readers`, `letters`: what whoever has them open is told. `loses`: so many answers to "Send" are lost after the letter was kept. `may_answer`: not set, and that answer waits."""

    def __init__(self, folder, night=None):
        super().__init__(folder, night)
        self.readers = [reader("Meera"), reader("Nikhil", colour=3)]
        self.letters, self.kept, self.left, self.loses = [], {}, 20, 0
        self.may_answer = threading.Event()
        self.may_answer.set()
        self.be("en", name=YOU, line=FINISHED)
        self.kind = "letters"
        self.page = {"people": [], "mine": "finished", "nights": []}

    def told(self):
        return {"t": "letters", "night": 1, "today": {"left": self.left}, "readers": self.readers, "letters": self.letters}

    def somebody_writes(self, name="Meera", words="She went twice."):
        self.letters = [*self.letters, wrote(name, words, 9000 + len(self.letters))]
        self.say(self.told())

    def _on_letters(self, _):
        self.becomes.append(self.told())

    def _on_letters_shut(self, _):
        pass

    def _on_send_letter(self, message):
        assert len(message["words"]) <= MOST, "more than the server takes"
        if message["typed"] not in self.kept:
            self.kept[message["typed"]] = message["words"]
            self.letters = [*self.letters, wrote(YOU, message["words"], len(self.kept), you=True, colour=0)]
            self.left -= 1
        self.becomes.append(self.told())

    def stop(self):
        self.may_answer.set()
        super().stop()

    async def _send(self, message):
        if message["t"] == "ok" and self.loses and self.heard[-1]["t"] == "send_letter":
            self.loses -= 1
            return
        if message["t"] == "ok" and self.heard[-1]["t"] == "send_letter":
            await asyncio.to_thread(self.may_answer.wait)
        await super()._send(message)


def to_the_field(page, name="write", there=True):
    """By the press "Write to them" that stands there; on a screen that has none, by one that is put there."""
    page.wait_for_selector("main:not(.awaited)")
    live(page)
    page.evaluate(
        """(name) => {
          const there = document.querySelector(`#app [data-press="${name}"]`);
          if (there) return void there.click();
          const more = document.createElement("button");
          Object.assign(more.dataset, { press: name, value: "1" });
          document.querySelector("main").append(more);
          more.click(); // at once: the next drawing takes it away
        }""",
        name,
    )
    if there:
        page.wait_for_selector(FIELD if name == "write" else "[data-key=letters]")


def keyboard(page, high=270):
    """The phone's keyboard is open: less is seen, and the window is as high as before."""
    page.evaluate(
        "(high) => { const left = innerHeight - high; Object.defineProperty(visualViewport, 'height', { get: () => left, configurable: true });"
        " visualViewport.dispatchEvent(new Event('resize')); }",
        high,
    )
    page.wait_for_timeout(100)


@pytest.fixture
def club(tmp_path):
    server = WritingServer(tmp_path)
    yield server
    server.stop()


@pytest.fixture
def writes(club, phone):  # noqa: F811
    """writes(...) opens the club's page and goes to the field."""

    def begin(**how):
        page = phone(**{"wait": "main", **how})
        to_the_field(page)
        page.wait_for_selector(".read-by:not(:empty)")
        live(page)
        return page

    return begin
