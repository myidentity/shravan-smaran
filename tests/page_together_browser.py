"""The pretend phone at a club's address, where the evening is."""

import asyncio
import threading

import pytest

from tests.page_browser import box, browser, live, phone, press, settle, until, wait_for, words  # noqa: F401
from tests.page_server import FIRST, StandInServer, somebody

NAMES = ("Rajesh", "Amma", "Nikhil", "Meera", "Farida", "Ravi", "Leela", "Kabir", "Sudha", "Arjun", "Tara", "Vikram")


class TogetherServer(StandInServer):
    """The same stand-in, which can say more of an evening."""

    secret = ""  # what stands after the # of the address that is opened
    say_first = None  # said to whoever connects, in the place of a state

    def __init__(self, folder, night=None):
        self.pictures_asked = []  # their names, in order
        self.pictures_come = threading.Event()  # not set: a picture is asked for and gets no answer
        self.pictures_come.set()
        super().__init__(folder, night)

    async def _picture(self, request):
        self.pictures_asked.append(request.match_info["name"])
        await asyncio.to_thread(self.pictures_come.wait)
        return await super()._picture(request)

    def stop(self):
        self.pictures_come.set()
        super().stop()

    def _on_set_hour(self, message):
        """The night's own hour as it was asked for, whatever day it is here."""
        if message.get("days") is None:
            self.hour = None
            return
        half = message["half_hour"]
        self.hour = {"meeting": False, "days": message["days"], "weekday": 6, "of_day": half // 2, "minute": half % 2 * 30, "left_ms": 3_600_000}

    def _on_let_in_again(self, message):
        people = [{**one, "in": False, "here": False} if one["id"] == message["person"] else one for one in self.page["people"]]
        self.page = {**self.page, "people": people}

    async def _push(self):
        await (self._send(self.say_first) if self.say_first else super()._push())


def friend(k, place="room", line=FIRST, name=None):
    """The one who came as number k: 0 made the club, and 1 are "you"."""
    return somebody(k + 1, NAMES[k] if name is None else name, k, place, line, inviter=k == 0, language="kn" if k % 2 else "en")


def friends(many, place="room", line=FIRST):
    """So many others, in the order in which they came."""
    return [friend(k, place, line) for k in (0, *range(2, 12))[:many]]


@pytest.fixture
def club(tmp_path):
    server = TogetherServer(tmp_path)
    yield server
    server.stop()
