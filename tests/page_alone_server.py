"""A stand-in for the server of somebody who reads alone: one person, one page at a time, everything as "Somebody who reads
alone" in `server/MESSAGES.md` says, also what it does with `view` and what it refuses. Steered by a test."""

import asyncio
import json
from types import SimpleNamespace

from aiohttp import web

from server.nights import may_open, place_in, told
from tests.page_second_book import FIRST_BOOK, HasBooks, a_night_of_the_second
from tests.page_server import FIRST, PAGE, StandInServer, a_sound
from tests.page_shelf_server import SHELF, HasShelf

MOST_AT_ONCE = 60  # lines in one view
MOST_LETTERS = 300
ANYWHERE = ("reading", "paused", "text", "asking", "ended")
SECRET = "s3cret"
ANSWER = {"kind": "answer", "text": "She has malaria.", "book": "Shyam looked for the key.", "sound": "Vq0w"}
NEW_WORDS = {"en": {}, "kn": {}}  # keys the page needs that are not in `page/words/` yet


class AloneServer(HasShelf, HasBooks, StandInServer):
    def __init__(self, folder, night=None):
        self.why = {}  # {"ask": "talk"}: this press is refused, and why
        self.over = None
        self.typed_only = set()  # {(language, the `id` of a book)}: asked in writing only
        self._begin_shelf()
        self._begin_books()
        self.goes_on = True  # whether the open book has more than what is here of it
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
        self.read_second(a_night_of_the_second(), a_sound)

    # Steering

    def be(self, language="en", place="door", way="ear", line=FIRST, furthest=None, finished=None, book=FIRST_BOOK):
        """This browser is somebody already. The night she has open is the one in which `line` stands. In every other book she has nothing yet: see `been`."""
        furthest, self.elsewhere = line if furthest is None else furthest, {}
        self.you = {"language": language, "way": way, "place": place, "book": book, "line": line, "furthest": furthest, "ask": None}
        self.you["finished"] = furthest >= self.open_now.last if finished is None else finished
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
        self._shelf_addresses(app)
        self._book_addresses(app)

    async def _alone(self, _):
        return self.a_page("alone.html")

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
        nights = told(self.open_book, SimpleNamespace(**self.you)) if self.you else []
        you = self.you and {**self.you, **({"typed_only": True} if self._is_typed_only() else {})}
        return {"t": "reader", "languages": sorted(self.languages), "you": you, "books": self._stages(), "nights": nights, "goes_on": self.goes_on if self.you else None, "over": self.over, "cards": self.summary(), "club_light": self.club_light}

    def _is_typed_only(self):
        return (self.you["language"], self.you["book"]) in self.typed_only

    async def _take(self, message):
        why = self.why.get(message["t"]) or ("calls" if message["t"] == "ask" and self.you and self._is_typed_only() else None)
        if why and not self.deaf:
            self.heard.append(message)
            await self._send({"t": "sorry", "n": message["n"], "why": why})
            return
        if message["t"] in SHELF:
            if not self.deaf:
                await self._take_of_the_shelf(message)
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
        return self.open_book.of(self.you["line"])

    def _is_line(self, line):
        return isinstance(line, int) and not isinstance(line, bool) and self.open_now.first <= line <= self.open_now.last

    def _wanted(self, message):
        """The night a press names, or the one she has open; False for one that she may not open."""
        if message.get("night") is None:
            return self.open_now
        book = self.open_book
        return next((night for night in may_open(book, self.you["furthest"]) if night.number == message["night"] and type(message["night"]) is int), False)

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
            self._finish(self.open_now.number, self.you["book"])

    def _on_hello(self, message):
        assert message["alone"] is True and "link" not in message
        self.tells = False
        if message.get("secret") != SECRET:
            self.you = None
        if self.you and message.get("from_club") is True:
            self._open(FIRST_BOOK)
        if self.you and message["fresh"]:
            self.you = {**self.you, "place": "door", "ask": None}

    def _on_begin(self, message):
        book = message.get("book") or FIRST_BOOK
        if self.you or message["way"] not in ("ear", "eye") or book not in self.books_here():
            return False
        self.made += 1
        place, first = "reading" if message["way"] == "ear" else "text", self.books_here()[book].nights[0].first
        self.be(message["code"], place, message["way"], first, first - 1, book=book)
        asyncio.ensure_future(self._send({"t": "who", "secret": SECRET}))

    def _on_language(self, message):
        return self._be(("door",), language=message["code"])

    def _on_go_on(self, message):
        if not self.you or message["way"] not in ("ear", "eye"):
            return False
        before = self.you, dict(self.elsewhere)
        if self.you["place"] == "reading":
            self._along(message.get("line"))
        wanted = self._open_as_told(message) and self._wanted(message)
        if not wanted:
            self.you, self.elsewhere = before
            return False
        if wanted.number != self.open_now.number:
            self.you = {**self.you, "line": place_in(self.open_book, _same(self.open_book, wanted), SimpleNamespace(**self.you)), "finished": False}
        self.you = {**self.you, "ask": None, "way": message["way"], "place": "reading" if message["way"] == "ear" else "text"}

    def _on_restart(self, message):
        before = self.you, dict(self.elsewhere)
        wanted = self.you and self._open_as_told(message) and self._wanted(message)
        if not wanted:
            self.you, self.elsewhere = before
            return False
        self.you = {**self.you, "line": wanted.first, "finished": False}
        return self._on_go_on({**message, "line": None})

    def _open_as_told(self, message):
        """A press may name another book than she has open."""
        return message.get("book") is None or self._open(message["book"])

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


def _same(book, night):
    """The night of this number as the book has it now: a stand-in makes its second book anew each time it is looked at."""
    return book.numbered(night.number)
