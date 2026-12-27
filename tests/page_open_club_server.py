"""The stand-in server with a club that anybody may find: who may come in, who takes it off the shelf, and who is taken out. "The shelf of clubs" in `server/MESSAGES.md`, as one page is told of it."""

import pytest
from aiohttp import web

from server.doors import LEADS_TO
from tests.page_club_screens import of_the_club, stands
from tests.page_letters_server import LettersServer
from tests.page_together_browser import NAMES

ABOUT = {"en": "Hear the book, and knit. Then a few lines to each other.", "kn": "ಪುಸ್ತಕ ಕೇಳುತ್ತಾ ಹೆಣೆಯೋಣ, ಆಮೇಲೆ ಒಂದೆರಡು ಸಾಲು ಬರೆಯೋಣ."}


class OpenClubServer(LettersServer):
    def _more_addresses(self, app):
        app.router.add_get("/", self._somewhere_else)
        app.router.add_get("/club", self._somewhere_else)

    async def _somewhere_else(self, _):
        return web.Response(text="<!doctype html><title>another page</title>", content_type="text/html")

    # Steering

    def at_its_door(self, door="open", name="Late readers", about=None, kind="letters"):
        """Nobody here yet."""
        self.way_in, self.name, self.about, self.kind = door, name, about, kind
        self.door = {"names": [], "free": [4, 5, 6, 7], "full": False}
        self.page = {"people": [of_the_club(2), of_the_club(3)], "mine": "not_begun", "night": 1, "begins": 1}
        return self

    def on_its_page(self, code="en", door="open", started=True, kind="letters", people=None, **how):
        """Who started it, or somebody else of it, on its page."""
        stands(self, code, *([people] if people is not None else []), started=started, kind=kind, **{"hour": None, **how})
        self.way_in, self.about = door, None if door == "invited" else ABOUT[code]
        self.doors = self._offered() if started and door != "invited" else None
        return self

    def _offered(self):
        """In the order in which the server offers them (`server/doors.py`)."""
        return list(LEADS_TO[self.way_in])

    # What a page says

    def _on_set_door(self, message):
        if self.doors is None or message["door"] not in (*self.doors, self.way_in):
            return False
        self.way_in = message["door"]
        self.doors = self._offered()

    def _on_take_out(self, message):
        there = [one for one in self.page["people"] if one["id"] == message["person"] and one["in"]]
        if not self.you["inviter"] or not there:
            return False
        self.page = {**self.page, "people": [one for one in self.page["people"] if one not in there]}

    def _on_be(self, message):
        if self.way_in == "shut":
            return False
        return super()._on_be(message)


@pytest.fixture
def club(tmp_path):
    server = OpenClubServer(tmp_path)
    yield server
    server.stop()


__all__ = ["NAMES"]
