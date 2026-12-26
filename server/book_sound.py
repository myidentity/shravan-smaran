"""The sound of a part, and the seconds at which its lines begin, belong together. A phone keeps a sound for long; were the part recorded anew, it would play the old one
by the new times. So the address of the sound carries a word made of the file's own bytes. What came under such an address may be kept for ever; an address
whose word is not the present file's is refused, and the page then fetches the lines and their times anew (`page/js/night.js`)."""

import hashlib
from functools import lru_cache

from aiohttp import web

LETTERS = 12
FOR_EVER = "public, max-age=31536000, immutable"  # a year, the longest that is counted


def with_its_word(address, path):
    """The address of a sound as the page is told it."""
    return f"{address}?v={_word_of(path)}"


def answered(request, path):
    """The sound, in byte ranges, which `FileResponse` does by itself. An iPhone plays it under this type only. A page of before there was a word asks without one, and
    each time anew."""
    word = request.query.get("v")
    if word is not None and word != _word_of(path):
        raise web.HTTPGone(headers={"Cache-Control": "no-store"})
    return web.FileResponse(path, headers={"Content-Type": "audio/mp4", "Cache-Control": "no-cache" if word is None else FOR_EVER})


def _word_of(path):
    there = path.stat()
    return _word(path, there.st_mtime_ns, there.st_size)


@lru_cache(maxsize=64)
def _word(path, changed, size):
    """Reckoned once for each state of a file."""
    return hashlib.sha256(path.read_bytes()).hexdigest()[:LETTERS]
