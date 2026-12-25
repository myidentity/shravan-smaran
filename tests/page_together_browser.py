"""The pretend phone at a club's address, with the new pages of an evening: `page/together.html`."""

import pytest
from aiohttp import web

from tests.page_browser import box, browser, live, phone, press, settle, until, wait_for, words  # noqa: F401
from tests.page_server import FIRST, PAGE, StandInServer, somebody

NAMES = ("Rajesh", "Amma", "Nikhil", "Meera", "Farida", "Ravi", "Leela", "Kabir", "Sudha", "Arjun", "Tara", "Vikram")


class TogetherServer(StandInServer):
    """The same stand-in, which serves the new page, and says what only that one asks for."""

    speaks_up = True
    all_here = False
    secret = ""  # what stands after the # of the address that is opened
    say_first = None  # said to whoever connects, in the place of a state

    async def _page(self, _):
        return web.FileResponse(PAGE / "together.html")

    async def _push(self):
        await (self._send(self.say_first) if self.say_first else super()._push())

    def state(self):
        in_the_room = bool(self.you and self.you["place"] == "room")
        return {**super().state(), "speaks_up": self.speaks_up, "all_here": self.all_here and in_the_room}


def friend(k, place="room", line=FIRST, name=None):
    """The one who came as number k: 0 made the club, and 1 are "you"."""
    return {**somebody(k + 1, NAMES[k] if name is None else name, k, place, line, inviter=k == 0), "language": "kn" if k % 2 else "en"}


def friends(many, place="room", line=FIRST):
    """So many others, in the order in which they came."""
    return [friend(k, place, line) for k in (0, *range(2, 12))[:many]]


@pytest.fixture
def club(tmp_path):
    server = TogetherServer(tmp_path)
    yield server
    server.stop()
