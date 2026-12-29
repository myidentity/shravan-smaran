"""A stand-in for the server: one club, one page at a time, everything as `server/MESSAGES.md` says, steered by a test.

It runs in a thread of its own, so that a test that drives a browser can change what the server says at any moment.
"""

import asyncio
import base64
import hashlib
import io
import json
import threading
import wave
from pathlib import Path

from aiohttp import web

from server.nights import told_in_a_club
from server.ours import OURS
from server.state import where
from tests.made_night import CALLED, LATER, LATER_IN_TWO, starts_in
from tests.made_pictures import files_in, table_for
from tests.page_call import STAND_IN
from tests.page_cards_server import HasCards
from tests.page_club_nights import IN_THE_BOOK, HasNights
from tests.page_hindi import PLACES, first_tag, in_hindi_too

PAGE = Path(__file__).parent.parent / "page"
LINK = "k7Qm2x"
FIRST = 252
MAY_TALK = ("room", "reading", "paused")  # where a discussion shows


CODES = ("en", "kn", "hi")  # whatever is offered (`speaks`), a night has all of them
PLAIN = {"en": "Shyam looked for the key.", "kn": "ಶ್ಯಾಮ ಕೀಲಿಯನ್ನು ಹುಡುಕಿದ.", "hi": "श्याम ने चाबी ढूँढी।"}
PLAIN_IN_TWO = {"en": "Bhika rowed towards the lamp.", "kn": "ಭಿಕಾ ದೀಪದ ಕಡೆಗೆ ದೋಣಿ ನಡೆಸಿದ.", "hi": "भिका ने दीये की ओर नाव खेई।"}


def a_night(lines=30, seconds_a_line=1.0, texts=None, seconds=None):
    """The part of a night in three languages: every line takes the same time, but for the first in Kannada. `seconds`: how long the English is."""
    return _one(1, FIRST, lines, seconds_a_line, texts or {}, seconds)


def the_night_after(night, lines=20, seconds_a_line=1.0, texts=None, seconds=None):
    """Night Two, whose lines go on where those of `night` end. It says other things, has pictures of its own, and its Kannada is later by another number."""
    return _one(2, night["en"]["last"] + 1, lines, seconds_a_line, texts or {}, seconds)


def _one(number, first, lines, seconds_a_line, texts, seconds):
    last = first + lines - 1
    later, plain, at = (LATER, PLAIN, "") if number == 1 else (LATER_IN_TWO, PLAIN_IN_TWO, f"{number}/")
    begins = {code: starts_in(code, lines, seconds_a_line, later) for code in CODES}
    more = (seconds or begins["en"][-1]) - begins["en"][-1]
    table = table_for(first, last, number)
    pictures = {way: {str(line): f"/picture/{table['folder']}/{name}.webp" for line, name in table[way]} for way in ("by_ear", "plates")}
    return {
        code: {
            "language": code,
            "first": first,
            "last": last,
            "seconds": round(begins[code][-1] + more, 2),
            "sound": f"/sound/{at}{code}.m4a",
            "lines": {str(n): texts.get(code, {}).get(n, plain[code]) for n in range(first, last + 1)},
            "starts": {str(first + k): second for k, second in enumerate(begins[code][:-1])},
            "pictures": pictures,
        }
        for code in CODES
    }


class OneNight:
    """One of the two for `server/nights.py`, which counts here as it does in the server: what it asks of a night, and nothing else."""

    def __init__(self, number, parts):
        self.number, self.parts, self.called = number, parts, CALLED if number == 2 else {}
        self.first, self.last = parts["en"]["first"], parts["en"]["last"]

    def minutes(self, language, line=None):
        part = self.parts[language]
        return max(1, int((part["seconds"] - (0 if line is None else part["starts"].get(str(line), 0))) / 60 + 0.5))


class Book:
    def __init__(self, *nights):
        self.nights = tuple(OneNight(number, parts) for number, parts in enumerate(nights, 1))

    def of(self, line):
        return next((night for night in reversed(self.nights) if line >= night.first), self.nights[0])

    def numbered(self, number):
        return next((night for night in self.nights if night.number == number and type(number) is int), None)


def a_sound(seconds):
    """Silence of so many seconds, in a form every browser plays."""
    held = io.BytesIO()
    with wave.open(held, "wb") as sound:
        sound.setnchannels(1)
        sound.setsampwidth(1)
        sound.setframerate(8000)
        sound.writeframes(b"\x80" * int(8000 * seconds))
    return held.getvalue()


NOT_OF_BOTH = ("mr", "hi", "ta", "te", "bn", "gu")
LIVING_KEY = "only-his"  # of who started the club, in the address; any other opens nothing


def somebody(id, name, colour, place="room", line=FIRST, inviter=False, language="en"):
    return {"id": id, "name": name, "language": language, "colour": colour, "inviter": inviter, "place": place, "line": line}


class StandInServer(HasCards, HasNights):
    help_site = ""  # the address of the help, as `--help-site` gives it: written into every page that is handed out after

    def __init__(self, folder, night=None):
        self.languages, self.let_in = ("en", "kn"), dict.fromkeys(PLACES[1:], ("en", "kn"))  # what may be chosen, and what is spoken in the clubs, the talks and at the open evening
        self._begin_cards()
        self._begin_nights()
        self.card_sound_bytes = a_sound(0.4)
        self.nights_asked = []  # (number, language) of every night that a page has fetched
        self.folder = folder  # of what is served besides the page: a sound for each language, and the pictures
        files_in(folder / "pictures")
        files_in(folder / "pictures", night=2)
        self.read(night or a_night())
        self.inviter = {"id": 1, "name": "Rajesh", "colour": 0}
        self.name = "Our family book club"
        self.kind = "together"
        self.hour = None
        self.door = {"names": [], "free": list(range(1, 12)), "full": False}  # what whoever is nobody here yet is told
        self.page = {"people": [], "mine": "not_begun"}  # what somebody of the club is told who stands at the door
        self.you = None
        self.people = []
        self.count = None
        self.count_ms = 5000
        self.heard = []  # every message of the page, in order, but its stirs
        self.stirs = 0
        self.asked = []  # whether the line is alive
        self.deaf = False  # the line looks open, and nothing passes
        self.stirred = None  # the word of the last press in the room
        self.discussion, self.may_discuss, self.over = None, False, None
        self.enough = False  # the calls have had their most of the day
        self.all_here, self.speaks_up, self.svaram_spent = False, True, False
        self.silent, self.refused = set(), set()
        self.becomes = []  # said before the state: this browser is somebody now
        self.whys = {}  # a press that is refused, and the reason that is given for it
        self.which = {}  # the same: which of the texts it is said of
        self.way_in, self.about, self.doors = "invited", None, None  # `club.door`, `club.about` and `page.doors` of server/MESSAGES.md
        self.knows_own = True  # the secret of her own book, which a guest may bring
        self.open = True
        self.library = threading.Event()  # set: the call's library may come
        self.library.set()
        self.asks = 40
        self.sockets = set()
        self.running = threading.Event()
        self.loop = asyncio.new_event_loop()
        threading.Thread(target=self._run, daemon=True).start()
        self.running.wait(5)

    # Steering

    def read(self, night, second=True):
        """The nights that are here, and for each language a sound as long as its lines. `second`: Night Two, or True for a plain one, or None: it is not here."""
        self.night, self.second = night, the_night_after(night) if second is True else second
        self.book = Book(*filter(None, (night, self.second)))
        for number, parts in enumerate(filter(None, (night, self.second)), 1):
            for code, part in parts.items():
                self._sound_file(number, code).write_bytes(a_sound(part["starts"][str(part["last"])] + 1))

    def _sound_file(self, number, code):
        return self.folder / f"{code}.wav" if number == 1 else self.folder / f"{number}-{code}.wav"

    def tell_state(self, **changes):
        """Changes something and says so to the page."""
        for name, value in changes.items():
            setattr(self, name, value)
        self._do(self._push_all())

    def move(self, place, **more):
        begun = place in IN_THE_BOOK or (place == "room" and self.you["in_book"])
        self.you = {**self.you, "ask": None, "in_book": begun, **more, "place": place}
        self.tell_state()

    def be(self, language, place="door", name="", inviter=False, line=FIRST):
        """This browser is somebody already."""
        self.you = {
            "id": 1 if inviter else 2, "name": name, "language": language, "colour": 0 if inviter else 1,
            "inviter": inviter, "place": place, "line": line, "ask": None, "in_book": place in IN_THE_BOOK,
        }  # fmt: skip
        return self

    def say(self, message):
        self._do(self._send(message))

    def drop(self, stay_away=False):
        """The line is lost."""
        self.open = not stay_away
        self._do(self._drop())

    def said(self, kind):
        return [message for message in self.heard if message["t"] == kind]

    def stop(self):
        self.library.set()
        self._do(self.runner.cleanup())
        self.loop.call_soon_threadsafe(self.loop.stop)

    def _do(self, work):
        return asyncio.run_coroutine_threadsafe(work, self.loop).result(10)

    # Serving

    def _run(self):
        asyncio.set_event_loop(self.loop)
        self.loop.run_until_complete(self._start())
        self.running.set()
        self.loop.run_forever()

    async def _start(self):
        app = web.Application(middlewares=[self._only_what_is_offered])
        self._more_addresses(app)
        self._card_addresses(app)
        app.router.add_get("/ws", self._socket)
        app.router.add_get("/c/{link}", self._page)
        app.router.add_get("/night/{language}.json", self._night)
        app.router.add_get("/night/{number}/{language}.json", self._night)
        app.router.add_get("/sound/{language}.m4a", self._sound)
        app.router.add_get("/sound/{number}/{language}.m4a", self._sound)
        app.router.add_get("/picture/{folder}/{name}.webp", self._picture)
        app.router.add_get("/page/js/livekit.js", self._where_the_library_is)
        app.router.add_get("/stand-in/livekit.js", self._library)
        app.router.add_static("/page", PAGE)
        self.runner = web.AppRunner(app, shutdown_timeout=0.1)
        await self.runner.setup()
        site = web.TCPSite(self.runner, "127.0.0.1", 0)
        await site.start()
        self.address = f"http://127.0.0.1:{site._server.sockets[0].getsockname()[1]}"

    @web.middleware
    async def _only_what_is_offered(self, request, handler):
        """As in the server: whatever is fetched in a language that is not offered is not there, whether it has a file or none."""
        if request.match_info.get("language", self.languages[0]) not in self.languages:
            raise web.HTTPNotFound
        return await handler(request)

    def _more_addresses(self, app):
        """For a stand-in that has more to serve than a club."""

    async def _page(self, _):
        return self.a_page("together.html")

    def _which(self, request):
        """As in the server: Night One's address has no number."""
        number = request.match_info.get("number", "1")
        night = self.book.numbered(int(number)) if number.isdigit() else None
        if night is None or (night.number == 1 and "number" in request.match_info):
            raise web.HTTPNotFound
        return night

    async def _sound(self, request):
        return web.FileResponse(self._sound_file(self._which(request).number, request.match_info["language"]))

    async def _picture(self, request):
        """A test takes one away by deleting its file."""
        file = self.folder / "pictures" / request.match_info["folder"] / f"{request.match_info['name']}.webp"
        if not file.exists():
            raise web.HTTPNotFound
        return web.FileResponse(file, headers={"Content-Type": "image/webp", "Cache-Control": "no-cache"})

    async def _night(self, request):
        night, code = self._which(request), request.match_info["language"]
        self.nights_asked.append((night.number, code))
        return web.json_response(night.parts[code])

    async def _where_the_library_is(self, _):
        """The page's own module, with the stand-in's address and hash in place of the real ones."""
        lines = (PAGE / "js" / "livekit.js").read_text(encoding="utf-8").splitlines()
        digest = base64.b64encode(hashlib.sha384(STAND_IN.encode()).digest()).decode()
        new = {"const ADDRESS": "/stand-in/livekit.js", "const HASH": f"sha384-{digest}"}
        for k, line in enumerate(lines):
            for start, value in new.items():
                if line.startswith(start):
                    lines[k] = f"{start} = {json.dumps(value)};"
        return web.Response(text="\n".join(lines), content_type="text/javascript")

    async def _library(self, _):
        await asyncio.to_thread(self.library.wait)
        return web.Response(text=STAND_IN, content_type="text/javascript")

    # Talking

    async def _socket(self, request):
        if not self.open:
            return web.Response(status=503)
        socket = web.WebSocketResponse()
        await socket.prepare(request)
        self.sockets.add(socket)
        async for message in socket:
            await self._take(json.loads(message.data))
        self.sockets.discard(socket)
        return socket

    def speaks(self, code, everywhere=True):
        """What is offered beside English and Kannada; `everywhere`: also in the clubs, the talks and the open evening, or in which of these it is."""
        if code not in self.languages:
            self.languages = (*self.languages, code)
            in_hindi_too()
        places = PLACES[1:] if everywhere is True else everywhere or ()
        self.let_in = {**self.let_in, **dict.fromkeys(places, self.languages)}

    def a_page(self, name):
        """As the server hands it out: what may be chosen stands in its first tag. With English and Kannada alone the page does without."""
        if self.languages == ("en", "kn") and not self.help_site:
            return web.FileResponse(PAGE / name)
        page = (PAGE / name).read_text(encoding="utf-8").replace('<html lang="en">', first_tag(self.languages, self.let_in, self.help_site), 1)
        return web.Response(text=page, content_type="text/html")

    async def _drop(self):
        for socket in list(self.sockets):
            await socket.close()

    async def _send(self, message):
        for socket in list(self.sockets):
            await socket.send_json(message)

    async def _push(self):
        await self._send(self.state())

    def state(self):
        place = self.you["place"] if self.you else "door"
        here = [person for person in self.people if person["place"] == "room"]
        return {
            "t": "state",
            "languages": {"ready": sorted(self.languages), "not_yet": [code for code in NOT_OF_BOTH if code not in self.languages]},
            "club": {"name": self.name, "kind": self.kind, "hour": self.hour, "inviter": self._told_inviter(), "door": self.way_in, "about": self.about, "ours": self._which_of_ours()},
            "you": self.you and {**self.you, "line": self._her_line()},
            "inside": bool(here),
            "people": [] if place == "door" else [{**one, **where(self._in_store(one), self._club_night(), place == "room")} for one in self.people],
            "count": self.count if place == "room" else None,
            "stirred": self.stirred if place == "room" else None,
            "night": told_in_a_club(self.book, self._club_night(), self._in_store(self.you)) if self._club_night() else None,
            "discussion": self._talk() if place in MAY_TALK else None,
            "may_discuss": self.may_discuss and place in MAY_TALK,
            "over": self.over if place == "room" else None,
            "cards": self.summary(),
            "enough": self.enough,
            "all_here": self.all_here and place == "room",
            "speaks_up": self.speaks_up,
            "svaram_spent": self.svaram_spent,
            "door": None if self.you else {**self.door, "shut": self.way_in == "shut"},
            "page": {**self.page, "doors": self.doors} if self.you and place == "door" else None,
        }

    def _which_of_ours(self):
        """As `server/ours.py` has it."""
        return next((own.word for own in OURS if own.name == self.name), None) if self.way_in == "ours" else None

    def _told_inviter(self):
        """In a club that anybody may find nobody is named to who is nobody there yet; one of the app's own has nobody who started it."""
        return None if self.way_in == "ours" or (self.way_in != "invited" and not self.you) else self.inviter

    async def _take(self, message):
        if message["t"] == "stir":
            self.stirs += 1
            return
        if message["t"] == "here":
            self.asked.append(message)
            if not self.deaf:
                await self._send({"t": "ok", "n": message["n"]})
            return
        if self.deaf:
            return
        self.heard.append(message)
        kind, n = message["t"], message.get("n")
        if kind in self.silent:
            return
        works = kind not in self.refused and kind not in self.whys and getattr(self, f"_on_{kind}")(message)
        while self.becomes:
            await self._send(self.becomes.pop(0))
        if (works is not False and kind != "pass") or self.whys.get(kind) == "taken":
            await self._push_all()  # that a name is taken shows on every door
        if kind == "pass" and works is not False:
            await self._send({"t": "pass", "n": n, "room": message["room"], "name": message["room"], "url": "ws://x", "token": "t"})
        elif n is not None:
            why = {"why": self.whys[kind]} if kind in self.whys else {}
            why |= {"which": self.which[kind]} if kind in self.which else {}
            await self._send({"t": "sorry" if works is False else "ok", "n": n, **why})

    def _change(self, message, places, **changes):
        if not self.you or self.you["place"] not in places:
            return False
        line = message.get("line")
        self.you = {**self.you, "ask": None, **changes}
        if isinstance(line, int) and self.you["line"] <= line <= self.book.of(self.you["line"]).last:
            self.you["line"] = line

    def _on_hello(self, message):
        self.tells = False
        if message.get("inviter") == LIVING_KEY and not message.get("secret"):  # as the server does: a secret of its own, and who they are only once they have a language
            self.becomes = [{"t": "who", "secret": "s3cret"}]
        if self.you and message["fresh"] and self.you["place"] in ("reading", "asking"):
            self.you = {**self.you, "place": "paused", "ask": None}

    def _on_language(self, message):
        inviter = any(hello.get("inviter") for hello in self.said("hello"))
        if self.you:
            self.you = {**self.you, "language": message["code"]}
        else:
            self.be(message["code"], inviter=inviter, name=self.inviter["name"] if inviter else "")
            asyncio.ensure_future(self._send({"t": "who", "secret": "s3cret"}))

    def _on_be(self, message):
        """At the door: under a name that waits, or as somebody else."""
        if self.you:
            return False
        named = next((one for one in self.door["names"] if one["id"] == message.get("who")), None)
        self.be(message["code"], name=named["name"] if named else message.get("name", ""))
        self.you |= {"id": named["id"], "colour": named["colour"]} if named else {"colour": message["colour"]}
        if not (message.get("own") and self.knows_own):
            self.becomes = [{"t": "who", "secret": "s3cret"}]

    def _on_come_in(self, message):
        first = {"line": self.book.of(self.you["line"]).first} if self.you and self.you["place"] == "ended" else {}
        return self._change({}, ["door", "ended"], place="room", name=message.get("name", self.you["name"]), **first)

    def _on_start(self, _):
        if self.discussion or self.kind == "apart":
            return False
        self.count = {"by": self.you["id"], "left_ms": self.count_ms}
        self.loop.call_later(self.count_ms / 1000, self._begin)

    def _begin(self):
        if self.count:
            self.count = None
            self._change({}, ["room"], place="reading", in_book=True, line=self._where_all_begin())
            asyncio.ensure_future(self._push())

    def _on_wait(self, _):
        self.count = None

    def _on_at(self, message):
        return self._change(message, ["reading"])

    def _on_pause(self, message):
        return self._change(message, ["reading", "asking"], place="paused")

    def _on_go_on(self, message):
        return self._change({}, ["paused", "asking", *(["room"] if self.you["in_book"] else [])], place="reading")

    def _on_ask(self, message):
        self.asks += 1
        return self._change(message, IN_THE_BOOK, place="asking", ask=self.asks)

    def _on_ended(self, _):
        night = self.book.of(self.you["line"])
        if self.you["line"] != night.last:
            return False
        if self._change({}, ["reading"], place="ended", in_book=False) is False:
            return False
        self.has_reached(night.last, self.you["id"])
        self._finish(night.number)

    def _on_leave(self, _):
        self.over, self.tells = None, False
        return self._change({}, ["room", "ended", *IN_THE_BOOK], place="door")

    def _on_discuss(self, message):
        """Opens one as far as her own line, or joins the one that a test has opened."""
        if not self.may_discuss or self._change(message, MAY_TALK, place="room") is False:
            return False
        self.over = self.count = None
        if self.discussion:
            return self._answered()
        self.discussion = {"number": 8812734551, "line": self.you["line"], "by": self.you["id"], "open_ms": 0, "invited_ms": 0}

    def _on_join(self, message):
        if self._change(message, ["reading", "paused"], place="room") is False:
            return False
        self._answered()

    def _on_not_now(self, _):
        if self.you["place"] not in ("reading", "paused"):
            return False
        self._answered()

    def _answered(self):
        self.discussion = self.discussion and {**self.discussion, "invited_ms": 0}

    def _on_call_svaram(self, _):
        return self.you["place"] == "room" and self.discussion is not None

    def _on_pass(self, message):
        place = self.you["place"] if self.you else "door"
        if self.kind == "apart" and not any(person["place"] == "room" for person in self.people):
            return False  # nobody waits in a call alone
        return {"club": place == "room", "own": place in IN_THE_BOOK}[message["room"]]
