"""A stand-in for the server of somebody who reads alone: one person, one page at a time, everything as "Somebody who reads
alone" in `server/MESSAGES.md` says, also what it does with `view` and what it refuses. Steered by a test."""

import asyncio
import json
from types import SimpleNamespace

from aiohttp import web

from book.shelf import load_shelf
from server.nights import may_open, place_in, told
from tests.page_server import FIRST, PAGE, StandInServer, a_sound

MOST_AT_ONCE = 60  # lines in one view
MOST_LETTERS = 300
ANYWHERE = ("reading", "paused", "text", "asking", "ended")
SECRET = "s3cret"
ANSWER = {"kind": "answer", "text": "She has malaria.", "book": "Shyam looked for the key.", "sound": "Vq0w"}
NEW_WORDS = {"en": {}, "kn": {}}  # keys the page needs that are not in `page/words/` yet


class AloneServer(StandInServer):
    def __init__(self, folder, night=None):
        self.why = {}  # {"ask": "talk"}: this press is refused, and why
        self.over = None
        self.shelf_asks = True  # whether the shelf can be asked at all
        self.shelves_asked = []  # the language, each time a page has fetched the shelf
        self.club_light = False  # somebody of her club has written, and she has not had its page since
        self.answer = ANSWER  # what is written under a question; None: nothing comes
        self.later = 0.05
        self.typed = {}  # q: how often it came
        self.paid = 0  # questions in writing that were asked and paid
        self.made = 0  # people who were made
        self.sounds_asked = []
        self.sound_fails = False
        self.sound_bytes = a_sound(1)
        super().__init__(folder, night)

    # Steering

    def be(self, language="en", place="door", way="ear", line=FIRST, furthest=None, finished=None):
        """This browser is somebody already. The night she has open is the one in which `line` stands."""
        furthest = line if furthest is None else furthest
        self.you = {
            "language": language, "way": way, "place": place, "line": line, "furthest": furthest, "ask": None,
            "finished": furthest >= self.book.of(line).last if finished is None else finished,
        }  # fmt: skip
        return self

    def write(self, **more):
        """The answer to the last question in writing, now."""
        q = self.said("typed")[-1]["q"]
        self.say({"t": "written", "q": q, **(self.answer or ANSWER), **more})

    # Serving

    def _more_addresses(self, app):
        app.router.add_get("/", self._alone)
        app.router.add_get("/said/{word}", self._said_aloud)
        app.router.add_get("/page/words/{code}.json", self._words)
        app.router.add_get("/shelf/{language}.json", self._shelf)

    async def _alone(self, _):
        return web.FileResponse(PAGE / "alone.html")

    async def _shelf(self, request):
        """The real shelf, with as many nights of the first book as are here."""
        code = request.match_info["language"]
        self.shelves_asked.append(code)
        return web.json_response({**load_shelf().told(code, {"shyamchi_aai": len(self.book.nights)}), "asks": self.shelf_asks})

    async def _said_aloud(self, request):
        self.sounds_asked.append(request.match_info["word"])
        if self.sound_fails:
            return web.Response(status=503)
        return web.Response(body=self.sound_bytes, content_type="audio/wav")

    async def _words(self, request):
        code = request.match_info["code"]
        words = json.loads((PAGE / "words" / f"{code}.json").read_text(encoding="utf-8"))
        words["alone"] = {**NEW_WORDS[code], **words["alone"]}
        return web.json_response(words)

    # Talking

    def state(self):
        nights = told(self.book, SimpleNamespace(**self.you)) if self.you else []
        return {"t": "reader", "languages": ["en", "kn"], "you": self.you, "nights": nights, "over": self.over, "cards": self.summary(), "club_light": self.club_light}

    async def _take(self, message):
        why = self.why.get(message["t"])
        if why and not self.deaf:
            self.heard.append(message)
            await self._send({"t": "sorry", "n": message["n"], "why": why})
            return
        if message["t"] == "night_cards":  # answered by itself, and nothing else is told
            if not self.deaf:
                self.heard.append(message)
                if "night_cards" not in self.silent:
                    await self._send(self.night_cards(message))
            return
        await super()._take(message)

    @property
    def last(self):
        """Of Night One."""
        return self.night["en"]["last"]

    @property
    def open_now(self):
        """The night she has open: nothing but `go_on` and `restart` leads out of it."""
        return self.book.of(self.you["line"])

    def _is_line(self, line):
        return isinstance(line, int) and not isinstance(line, bool) and self.open_now.first <= line <= self.open_now.last

    def _wanted(self, message):
        """The night a press names, or the one she has open; False for one that she may not open."""
        if message.get("night") is None:
            return self.open_now
        return next((night for night in may_open(self.book, self.you["furthest"]) if night is self.book.numbered(message["night"])), False)

    def _be(self, places, **changes):
        if not self.you or self.you["place"] not in places:
            return False
        self.you = {**self.you, "ask": None, **changes}

    def _along(self, line):
        if self._is_line(line) and line >= self.you["line"]:
            self._stand(line, line)

    def _stand(self, line, furthest):
        """Whoever has come to the last line has finished."""
        self.you = {**self.you, "line": line, "furthest": max(furthest, self.you["furthest"])}
        if self.you["furthest"] >= self.open_now.last:
            self._finish(self.open_now.number)

    def _on_hello(self, message):
        assert message["alone"] is True and "link" not in message
        self.tells = False
        if message.get("secret") != SECRET:
            self.you = None
        if self.you and message["fresh"]:
            self.you = {**self.you, "place": "door", "ask": None}

    def _on_begin(self, message):
        if self.you or message["way"] not in ("ear", "eye"):
            return False
        self.made += 1
        place = "reading" if message["way"] == "ear" else "text"
        self.be(message["code"], place, message["way"], FIRST, FIRST - 1)
        asyncio.ensure_future(self._send({"t": "who", "secret": SECRET}))

    def _on_language(self, message):
        return self._be(("door",), language=message["code"])

    def _on_go_on(self, message):
        if not self.you or message["way"] not in ("ear", "eye"):
            return False
        wanted = self._wanted(message)
        if not wanted:
            return False
        if self.you["place"] == "reading":
            self._along(message.get("line"))
        if wanted is not self.open_now:
            self.you = {**self.you, "line": place_in(self.book, wanted, SimpleNamespace(**self.you)), "finished": False}
        self.you = {**self.you, "ask": None, "way": message["way"], "place": "reading" if message["way"] == "ear" else "text"}

    def _on_restart(self, message):
        wanted = self.you and self._wanted(message)
        if not wanted:
            return False
        self.you = {**self.you, "line": wanted.first, "finished": False}
        return self._on_go_on({**message, "line": None})

    def _on_at(self, message):
        if self.you and self.you["place"] == "reading":
            self._along(message["line"])

    def _on_view(self, message):
        first, last = message["first"], message["last"]
        many = last - first + 1
        if not self.you or self.you["place"] != "text" or not (self._is_line(first) and self._is_line(last)) or not 1 <= many <= MOST_AT_ONCE:
            return
        if first - self.you["furthest"] - 1 <= many:
            self._stand(first, last)
            self._read_to(last)

    def _read_to(self, last):
        """By eye whoever has the last line before her has finished."""
        if last == self.open_now.last:
            self.you = {**self.you, "finished": True}

    def _on_read_far(self, message):
        if self._be(("text",)) is False:
            return False
        self._stand(message["first"], message["last"])
        self._read_to(message["last"])

    def _on_pause(self, message):
        if not self.you or self.you["place"] not in ("reading", "asking"):
            return False
        self._along(message.get("line"))
        return self._be(ANYWHERE, place="text" if self.you["way"] == "eye" else "paused")

    def _on_ended(self, _):
        if not self.you or self.you["line"] != self.open_now.last:
            return False
        return self._be(("reading",), place="ended", finished=True)

    def _on_ask(self, message):
        if not self.you or self.you["place"] == "door":
            return False
        if self.you["place"] == "reading":
            self._along(message.get("line"))
        self.asks += 1
        self.you = {**self.you, "place": "asking", "ask": self.asks}

    def _on_pass(self, _):
        return bool(self.you) and self.you["place"] == "asking"

    def _on_leave(self, _):
        self.tells = False
        return self._be(ANYWHERE, place="door")

    def _on_typed(self, message):
        if not self.you or self.you["place"] not in ("paused", "text", "ended", "asking") or not 0 < len(message["text"]) <= MOST_LETTERS:
            return False
        if self.you["place"] == "asking":
            self._on_pause({})
        q = message["q"]
        self.paid += q not in self.typed
        self.typed[q] = self.typed.get(q, 0) + 1
        if self.answer:
            self.loop.call_later(self.later, lambda: asyncio.ensure_future(self._send({"t": "written", "q": q, **self.answer})))
