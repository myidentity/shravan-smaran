"""The pretend phone at a club's address, with the new pages of an evening: `page/together.html`."""

import pytest
from aiohttp import web

from tests.page_browser import browser, live, phone, press, settle, until, wait_for, words  # noqa: F401
from tests.page_server import FIRST, PAGE, StandInServer, somebody

NAMES = ("Rajesh", "Amma", "Nikhil", "Meera", "Farida", "Ravi", "Leela", "Kabir", "Sudha", "Arjun", "Tara", "Vikram")


class TogetherServer(StandInServer):
    """The same stand-in, which serves the new page, and says what only that one asks for."""

    speaks_up = True
    all_here = False

    async def _page(self, _):
        return web.FileResponse(PAGE / "together.html")

    def state(self):
        in_the_room = bool(self.you and self.you["place"] == "room")
        return {**super().state(), "speaks_up": self.speaks_up, "all_here": self.all_here and in_the_room}


def friends(many, place="room", line=FIRST, first="Rajesh"):
    """So many others, in the order in which they came; who made the club is among them, and "you" are the second."""
    names = [first, *NAMES[2:]]
    return [somebody(1 if k == 0 else k + 2, names[k], 0 if k == 0 else k + 1, place, line, inviter=k == 0) for k in range(many)]


@pytest.fixture
def club(tmp_path):
    server = TogetherServer(tmp_path)
    yield server
    server.stop()
