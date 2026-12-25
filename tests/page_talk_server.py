"""A stand-in for the server of a club whose people talk: the page of a club that reads together, and the talk as `server/MESSAGES.md` has it."""

from aiohttp import web

from tests.page_server import FIRST, PAGE, StandInServer, a_night, somebody

NUMBER = 8812734551
ME = 2
NAMES = ("Rajesh", "Asha", "Meera", "Nikhil", "Kavya", "Ramesh", "Sana", "Dev", "Venkatalakshmi", "Joseph", "Tara", "")


def a_club(many, away=0, here="room"):
    """`many` people with this reader among them, `away` of them still with the book. This reader came second."""
    others = [(colour, name) for colour, name in enumerate(NAMES) if colour + 1 != ME][: many - 1]
    places = [here] * (len(others) - away) + ["reading"] * away
    return [somebody(colour + 1, name, colour, place, inviter=colour == 0) for (colour, name), place in zip(others, places, strict=True)]


class TalkServer(StandInServer):
    """This reader is number 2 of the club, as the stand-in for the call has it."""

    def __init__(self, folder, night=None):
        super().__init__(folder, night or a_night(seconds_a_line=6.3))
        self.all_here, self.speaks_up = False, True
        self.new_words = {"en": {}, "kn": {}}

    # Steering

    def opens(self, *, by=1, line=FIRST, invited_ms=0, number=NUMBER):
        """Somebody has opened a talk; to be told with `tell_state`."""
        self.discussion = {"number": number, "line": line, "by": by, "open_ms": 0, "invited_ms": invited_ms}
        return self

    def ends(self, why):
        self.tell_state(discussion=None, over=why)

    # Serving

    async def _page(self, _):
        return web.FileResponse(PAGE / "together.html")

    def state(self):
        return {**super().state(), "all_here": self.all_here, "speaks_up": self.speaks_up}
