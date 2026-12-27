"""A stand-in for the server of the open evening: one visitor, as `server/MESSAGES.md` says it, steered by a test. What the three say is what they really say; their sound is silence."""

from aiohttp import web

from book.evening import evening_file, load_evening
from tests.page_server import FIRST, PAGE, a_sound
from tests.page_talk_server import NUMBER, TalkServer

THE_EVENING = load_evening(evening_file(2), 252, 354, ("en", "kn"))
NAMES = ("Leela", "Arun", "Dev")
IDS = {1: 11, 2: 12, 3: 13}  # who of the three stands under which number
FROM = FIRST + 20


class EveningServer(TalkServer):
    def __init__(self, folder, night=None):
        self.visit = {"you": None, "open": False, "over": False, "clubs": True, "club": None, "india": {"weekday": 4, "half_hours": 41}}
        self.turn, self.why = 0, None
        self.finished = False  # she has come to the end of Night One herself
        self.sounds = {number: a_sound(0.6) for number in range(1, len(THE_EVENING.turns) + 1)}  # a test takes one away, or makes it endless
        self.seconds = 0.6  # which each is said to last
        self.file_fails = False
        self.no = None  # the `why` of a refusal
        super().__init__(folder, night)
        self.name = ""

    # Steering

    def visits(self, code, place, line=FROM):
        """She is in an evening."""
        self.be(code, place, inviter=True, line=line)
        self.you["in_book"] = True
        return self

    def in_the_talk(self, code, turn=0):
        self.turn = turn
        self.visits(code, "room", line=self.last)
        self.opens(by=1, line=self.last)
        return self

    @property
    def last(self):
        return self.night["en"]["last"]

    def is_over(self, why=None):
        self.why, self.discussion = why, None
        self.you = {**self.you, "place": "ended"}
        self.tell_state()

    # Serving

    def _more_addresses(self, app):
        app.router.add_get("/", self._her_book)
        app.router.add_get("/club", self._first)
        app.router.add_get("/evening/{language}.json", self._evening)
        app.router.add_get("/evening-sound/{language}/{number}.m4a", self._turn)

    async def _her_book(self, _):
        return web.Response(text="<!doctype html><title>her own book</title>", content_type="text/html")

    async def _first(self, _):
        return web.FileResponse(PAGE / "club.html")

    async def _evening(self, request):
        if self.file_fails:
            raise web.HTTPServiceUnavailable
        code = request.match_info["language"]
        address = f"/evening-sound/{code}/"
        turns = [
            {"number": turn.number, "who": turn.who, "text": turn.said[code], "seconds": self.seconds,
             "sound": f"{address}{turn.number}.m4a" if turn.number in self.sounds else None}
            for turn in THE_EVENING.turns
        ]  # fmt: skip
        return web.json_response({"from": FROM, "turns": turns})

    async def _turn(self, request):
        sound = self.sounds.get(int(request.match_info["number"]))
        if sound is None:
            raise web.HTTPNotFound
        return web.Response(body=sound, content_type="audio/wav")

    # Talking

    async def _send(self, message):
        await super()._send({**message, "why": self.no} if message["t"] == "sorry" and self.no else message)

    async def _push(self):
        if self.you is None or self.you["place"] == "door":
            await self._send({"t": "visit", "languages": ["en", "kn"], **self.visit})
        else:
            await self._send(self.state())

    def _club_night(self):
        """It is Night One's end that an evening reads, and its page is told of no night."""
        return None

    def state(self):
        you = self.you
        three = [
            {"id": IDS[played], "name": name, "language": you["language"], "colour": played, "inviter": False, "place": you["place"], "line": you["line"], "played": played}
            for played, name in enumerate(NAMES, 1)
        ]
        self.people = three
        return super().state() | {"people": three, "evening": {"turn": self.turn, "why": self.why, "finished": self.finished}, "may_discuss": False}

    def _on_hello(self, message):
        assert message.get("evening") is True and "link" not in message
        return super()._on_hello(message)

    def _on_join_now(self, message):
        if self.visit["over"]:
            self.no = "evening"
            return False
        if self.you and self.you["place"] != "door":
            return None  # back to where she is
        self.visits(message["code"], "room")
        self.count = {"by": 1, "left_ms": self.count_ms}
        self.loop.call_later(self.count_ms / 1000, self._begin)

    def _on_ended(self, _):
        if self.you["place"] != "reading" or self.you["line"] != self.last:
            return False
        self._change({}, ["reading"], place="room", in_book=True)
        self.opens(by=1, line=self.last)

    def _on_enough(self, _):
        if not self.discussion:
            return False
        self.discussion = None
        return self._change({}, ["room"], place="ended")

    def _on_leave(self, _):
        self.count = self.discussion = None
        self.visit = {**self.visit, "you": {"language": self.you["language"]}, "open": self.you["place"] not in ("room", "ended")}
        return self._change({}, ["room", "ended", "reading", "paused"], place="door")


__all__ = ["NUMBER"]
