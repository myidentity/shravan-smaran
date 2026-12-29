"""The shelf in the stand-in server: the real shelf at its address, and what becomes of an asking, as "The shelf" in `server/MESSAGES.md` says. Steered by a test."""

import asyncio
import json

from aiohttp import web

from book.shelf import load_shelf

CODES = ("en", "kn", "hi")
MOST_LETTERS = 300
MOST_BYTES = 1_000_000  # of one recording
SHELF = ("ask_shelf", "hear_shelf")
THIRD_BOOK = "koti_chennaya"
GHOST = {"id": "hungry_stones", "why": "A tax collector moves alone into an old white palace that everybody else avoids."}


class HasShelf:
    def _begin_shelf(self):
        self.shelf_asks = True  # whether the shelf can be asked at all
        self.shelf_is_away = False  # nothing comes from its address
        self.here_too = {}  # {the id of a book that the shelf says can be read, beside those that this server has: how many of its nights}
        self.shelves_asked = []  # the language, each time a page has fetched the shelf
        self.brings = {"how": "found", "books": [GHOST]}  # what an asking brings; None: nothing comes
        self.brings_after = 0.05
        self.asked_now = None  # the number of the asking that is under way: a newer one, typed or spoken, takes its place, and nothing is told of it
        self.hears = "a ghost, please"  # what is heard in a recording; None: no words come
        self.hears_after = 0.0
        self.words_out = set()  # each good for one recording
        self.recordings = []  # (what the phone says that it is, its bytes)

    def _shelf_addresses(self, app):
        app.router.add_get("/shelf/{language}.json", self._shelf)
        app.router.add_post("/shelf/heard/{word}", self._heard)

    async def _shelf(self, request):
        """The real shelf, with as many nights of each book as are here: so its examples too are those of the books that are."""
        code = request.match_info["language"]
        self.shelves_asked.append(code)
        if self.shelf_is_away:
            return web.Response(status=503)
        here = {name: len(book.nights) for name, book in self.books_here().items()} | self.here_too
        return web.json_response({**load_shelf().told(code, here), "asks": self.shelf_asks})

    async def _take_of_the_shelf(self, message):
        """The answer, and nothing else is told: she may be nobody, and stays it."""
        self.heard.append(message)
        if message["t"] in self.silent:
            return
        why, more = self._word(message) if message["t"] == "hear_shelf" else self._asked(message)
        await self._send({"t": "ok" if why is None else "sorry", "n": message["n"], **more, **({"why": why} if why else {})})

    def _word(self, message):
        if message.get("code") not in CODES:
            return "", {}
        self.asked_now = None
        word = f"heard-{len(self.said('hear_shelf'))}"
        self.words_out.add(word)
        return None, {"word": word}

    def _asked(self, message):
        text = message.get("text")
        if message.get("code") not in CODES or type(message.get("q")) is not int or not isinstance(text, str) or not 0 < len(text.strip()) <= MOST_LETTERS:
            return "", {}
        self.asked_now = message["q"]
        if self.brings:
            self.loop.call_later(self.brings_after, lambda: asyncio.ensure_future(self._bring(message["q"])))
        return None, {}

    async def _bring(self, q):
        if self.asked_now == q:
            self.asked_now = None
            await self._send(found(q, **self.brings))

    async def _heard(self, request):
        word = request.match_info["word"]
        if word not in self.words_out:
            return web.Response(status=404)
        self.words_out.remove(word)
        sound = await request.read()
        if len(sound) > MOST_BYTES:
            return web.Response(status=413)
        self.recordings.append((request.headers.get("Content-Type"), sound))
        await asyncio.sleep(self.hears_after)
        return web.Response(status=503) if self.hears is None else web.Response(text=json.dumps({"text": self.hears}), content_type="application/json")


def found(q, how="found", books=(), **near):
    """`near`: as the server says it, only where none of the books can be read."""
    return {"t": "shelf_found", "q": q, "how": how, "books": list(books), **near}
