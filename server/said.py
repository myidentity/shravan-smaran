"""The address of the sound of one answer in writing, `/said/<word>`, and of a card of what somebody asked, `/said/<word>/front` and `/back`: it begins
as soon as there is any. Whoever has the word may hear it."""

import logging

from aiohttp import web

from server.messages import is_word
from worker.asking import OutOfMoney
from worker.voice import VoiceFailed

log = logging.getLogger("server")

FROM_THE_START = "bytes=0-"  # what Chrome asks for; the whole sound as it comes is an answer to that


class Said:
    """`written`: a `worker.written.WrittenAnswers`."""

    def __init__(self, written):
        self._written = written

    async def answer(self, request):
        word = "/".join(request.match_info.values())  # with the side of the card, where there is one
        try:
            found = await self._written.sound(word) if is_word(word) else None
            if found is None:
                raise web.HTTPNotFound
            if request.headers.get("Range", FROM_THE_START) == FROM_THE_START:
                return await _as_it_comes(request, *found)
            return await _a_part(request, *found)
        except (OutOfMoney, VoiceFailed) as problem:
            log.warning("an answer is not said: %s", type(problem).__name__)
            raise web.HTTPServiceUnavailable from None


async def _as_it_comes(request, content_type, sound):
    """The first piece is awaited before anything is sent, so that a voice that never comes is still an error to the page."""
    sound = aiter(sound)
    first = await anext(sound, b"")
    response = web.StreamResponse(headers={"Content-Type": content_type})
    await response.prepare(request)
    await response.write(first)
    try:
        async for piece in sound:
            await response.write(piece)
        await response.write_eof()
    except (OutOfMoney, VoiceFailed) as problem:
        log.warning("an answer broke off: %s", type(problem).__name__)
        if request.transport:
            request.transport.close()  # without the end that a whole one has: the page can tell
    return response


async def _a_part(request, content_type, sound):
    """An iPhone asks for two bytes first and wants to be told how many there are: that is known when the whole sound is made."""
    whole = b"".join([piece async for piece in sound])
    try:
        part = request.http_range
    except ValueError:
        part = slice(0, None)
    start, stop, _ = part.indices(len(whole))
    if start >= stop:
        raise web.HTTPRequestRangeNotSatisfiable(headers={"Content-Range": f"bytes */{len(whole)}"})
    about = {"Content-Type": content_type, "Accept-Ranges": "bytes", "Content-Range": f"bytes {start}-{stop - 1}/{len(whole)}"}
    return web.Response(status=206, body=whole[start:stop], headers=about)
