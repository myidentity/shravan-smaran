"""The stand-in server with a club whose people write to each other: "Letters" in `server/MESSAGES.md`, as one page is told of it. Steered by a test."""

import asyncio

import pytest
from aiohttp import web

from tests.page_server import PAGE
from tests.page_together_browser import NAMES, TogetherServer

AFTER = 0.03  # seconds until the letters come after the answer to the press: they never come before it


class LettersServer(TogetherServer):
    def __init__(self, folder, night=None):
        self.letters = []  # {"number", "name", "colour", "you", "written", "words", "put": {code: words}, "comes"}, the oldest first
        self.shows = False  # this page has them open
        self.left_today = 20
        super().__init__(folder, night)
        self.kind = "letters"

    # Steering

    def has(self, k, words, written="en", *, put=None, comes=False, you=False, name=None):
        """The one with the figure number k wrote this in the language `written`. `put`: how it reads in another one; `comes`: that is still to come."""
        number = 5_000_000_000 + len(self.letters) * 77
        self.letters.append({
            "number": number, "name": NAMES[k] if name is None else name, "colour": k, "you": you, "written": written, "words": words,
            "put": put or {}, "comes": comes,
        })  # fmt: skip
        return number

    def letter(self, number):
        return next(one for one in self.letters if one["number"] == number)

    def tell_letters(self):
        """Something of them has changed: an open page is told all of them, and the club's page who has written."""
        self._do(self._tell_letters())
        self.tell_state()

    def goes(self, number):
        """Its writer takes it back, on another phone."""
        self.letters.remove(self.letter(number))
        self.tell_letters()

    # What a page is told

    def letters_message(self):
        code = self.you["language"]
        return {
            "t": "letters", "night": 1, "today": {"left": self.left_today},
            "readers": [{"name": one["name"], "colour": one["colour"], "language": one.get("language", "en")} for one in self.page["people"] if one["in"]],
            "letters": [self._as_told(one, code) for one in self.letters],
        }  # fmt: skip

    def _as_told(self, one, code):
        put = None if one["you"] or one["written"] == code else one["put"].get(code)
        return {
            **{name: one[name] for name in ("number", "name", "colour", "you", "written")},
            "words": put or one["words"], "own": {"language": one["written"], "words": one["words"]} if put else None,
            "comes": one["comes"] and not put and not one["you"] and one["written"] != code,
        }  # fmt: skip

    def nights(self):
        """Who has written, and nothing else, whether she has finished or not."""
        wrote = list({(one["name"], one["colour"]): {"name": one["name"], "colour": one["colour"]} for one in self.letters if not one["you"]}.values())
        has_she = any(one["you"] for one in self.letters)
        return [{"night": 1, "open": self.page["mine"] == "finished", "new": False, "you": has_she, "wrote": wrote}] if self.letters else []

    def state(self):
        told = super().state()
        return {**told, "page": {**told["page"], "nights": self.nights()}} if told["page"] and self.kind == "letters" else told

    async def _tell_letters(self):
        if self.shows:
            await self._send(self.letters_message())

    def _soon(self):
        self.loop.call_later(AFTER, lambda: asyncio.ensure_future(self._tell_letters()))

    # What a page says

    def _on_hello(self, message):
        self.shows = False  # a new line is told none of them unasked
        return super()._on_hello(message)

    def _on_letters(self, message):
        if self.page["mine"] != "finished" or message["night"] != 1:
            return False
        self.shows = True
        self._soon()

    def _on_letters_shut(self, _):
        self.shows = False

    def _on_send_letter(self, message):
        if self.page["mine"] != "finished":
            return False
        self.has(self.you["colour"], message["words"], self.you["language"], you=True, name=self.you["name"])
        self._soon()

    def _on_take_back(self, message):
        one = next((one for one in self.letters if one["number"] == message["letter"] and one["you"]), None)
        if one is None:
            return False
        self.letters.remove(one)
        self._soon()

    # Her own book is on another page: a walk goes there, and comes back

    def _more_addresses(self, app):
        app.router.add_get("/", self._her_book)

    async def _her_book(self, _):
        return web.FileResponse(PAGE / "alone.html")


@pytest.fixture
def club(tmp_path):
    server = LettersServer(tmp_path)
    yield server
    server.stop()
