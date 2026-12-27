"""Asking the shelf, between a page and `worker/shelf.py`: `MESSAGES.md`, "Asking the shelf". Anybody at `/` may, also who is nobody yet, and is made nobody by it. The shelf of clubs at `/club` is
asked by a road like this one, which has the same address for recordings (`club_shelf.py`).

A page has one thing under way here at a time: whatever it sends after that takes its place, and nothing is told of the older one. What is asked and what is said passes through, and is kept nowhere.
"""

import asyncio
import secrets

from aiohttp import web

from server.alone import NotNow
from server.messages import is_count
from server.moves import Refused
from worker.shelf_ear import BIGGEST, KINDS

GOOD_FOR = 60.0  # seconds: the word for one recording
COMES_IN_WITHIN = 20.0  # seconds: a recording of twelve


class _UnderWay:
    """What a page has asked, or is about to say."""

    def __init__(self, asking=None, code=None, asker=None):
        self.asking, self.code, self.asker = asking, code, asker
        self.leave = lambda: None  # what ends it
        self.left, self.task = False, None


class ShelfRoad:
    """`asking`: a `worker.shelf.Asking`, or None where the shelf cannot be asked. `ready`: the languages that can be chosen."""

    def __init__(self, asking, ready):
        self._asking, self._ready = asking, ready
        self._recordings = {}  # {the word for one recording: _UnderWay}
        self._tells = None

    def beside(self, asking, tells):
        """The road to another shelf. `tells(page, number, told)` gives a page what was found for it."""
        road = ShelfRoad(asking, self._ready)
        road._recordings, road._tells = self._recordings, tells
        return road

    def take(self, page, message, asker):
        """What is answered to `ask_shelf` or `hear_shelf`. `asker`: a `worker.spending.AtTheShelf`. The text has been looked at."""
        if self._asking is None or message.get("code") not in self._ready:
            raise Refused("no shelf to be asked in it")
        take = self._about_to_speak if message["t"] == "hear_shelf" else self._ask
        return {"t": "ok", **take(page, message, asker)}

    def _ask(self, page, message, asker):
        number, text, code = message.get("q"), message["text"], message["code"]
        if not is_count(number):
            raise Refused("no number to answer to")
        if not self._asking.knows(text, code, asker):
            self._must_be_taken(asker)
        mine = _UnderWay()

        def found(told):
            if page.at_the_shelf is mine:
                page.at_the_shelf = None
                if self._tells:
                    return self._tells(page, number, told)
                page.tell("shelf_found", q=number, **told)

        mine.leave = self._asking.take(text, code, asker, found)
        _in_its_place(page, mine)  # after it was taken: the same words sent twice stay one asking
        return {}

    def _must_be_taken(self, asker, speaks=False):
        if no := self._asking.refuses(asker, speaks):
            raise NotNow(no)

    # Spoken

    def _about_to_speak(self, page, message, asker):
        self._must_be_taken(asker, speaks=True)
        word, mine = secrets.token_urlsafe(32), _UnderWay(self._asking, message["code"], asker)

        def leave():
            self._recordings.pop(word, None)
            mine.left = True
            if mine.task:
                mine.task.cancel()

        mine.leave = leave
        self._recordings[word] = mine
        asyncio.get_running_loop().call_later(GOOD_FOR, self._recordings.pop, word, None)
        _in_its_place(page, mine)
        return {"word": word}

    async def heard(self, request):
        """The address of a recording: its words. The body is the sound itself, as the phone made it."""
        mine = self._recordings.pop(request.match_info["word"], None)
        if mine is None:
            raise web.HTTPNotFound
        if request.content_type not in KINDS:
            raise web.HTTPUnsupportedMediaType
        sound = await _as_it_comes_in(request)
        if not sound:
            return web.json_response({"text": ""})
        text = None if mine.left else await self._in_words(mine, sound, request.content_type)
        if text is None:
            raise web.HTTPServiceUnavailable
        return web.json_response({"text": text})

    async def _in_words(self, mine, sound, kind):
        mine.task = asyncio.get_running_loop().create_task(mine.asking.hear(sound, kind, mine.code, mine.asker))
        await asyncio.wait({mine.task})
        return None if mine.task.cancelled() else mine.task.result()


def _in_its_place(page, mine):
    """The newest thing of a page takes the place of what it had under way."""
    older, page.at_the_shelf = page.at_the_shelf, mine
    if older is not None:
        older.leave()


async def _as_it_comes_in(request):
    """The body, held in memory alone. One that is too big is refused as soon as that shows, and not read on."""
    if (request.content_length or 0) > BIGGEST:
        raise web.HTTPRequestEntityTooLarge(BIGGEST, request.content_length)
    sound = bytearray()
    try:
        async with asyncio.timeout(COMES_IN_WITHIN):
            async for piece in request.content.iter_any():
                sound += piece
                if len(sound) > BIGGEST:
                    raise web.HTTPRequestEntityTooLarge(BIGGEST, len(sound))
    except TimeoutError:
        raise web.HTTPServiceUnavailable from None
    return bytes(sound)
