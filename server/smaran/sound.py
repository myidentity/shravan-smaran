"""One side of a card of the night, said aloud: the same file for everybody, beside the part's own sound."""

import re

from aiohttp import web

from book.cards import SIDES

ADDRESS = "/card-sound/{language}/{number}/{side}.m4a"


def address_of(night, language, number, side):
    """Its address, or None where nobody has made the sound."""
    return ADDRESS.format(language=language, number=number, side=side) if night.card_sound(language, number, side) else None


def sounds_of(night, language, number):
    """{side: its address or None}."""
    return {side: address_of(night, language, number, side) for side in SIDES}


class CardSound:
    def __init__(self, night):
        self._night = night

    async def answer(self, request):
        """In byte ranges and under the one type that an iPhone plays."""
        about = request.match_info
        if not re.fullmatch(r"[0-9]{1,6}", about["number"]):
            raise web.HTTPNotFound
        path = self._night.card_sound(about["language"], int(about["number"]), about["side"])
        if path is None:
            raise web.HTTPNotFound
        return web.FileResponse(path, headers={"Content-Type": "audio/mp4"})
