"""Clubs that anybody may find, for the tests of their shelf: made in the store of a running server, as `start_club` makes them once the guard has let them pass."""

from server.app import LIVE
from server.ours import OURS
from tests.server_visitor import visitor
from tests.server_web import running

ASHA, NIKHIL = {"name": "Asha", "colour": 0}, {"name": "Nikhil", "colour": 3}
ABOUT = "For whoever reads late in the evening."


class Shelf:
    """A server, and what a test does to the clubs on its shelf."""

    def __init__(self, server):
        self.server, self.live = server, server.app[LIVE]
        self.store, self.night = self.live.store, self.live.moves.night

    def opens(self, name="Late readers", kind="letters", about=ABOUT, her=ASHA, code="en", hour=None):
        """A club that was started open. Gives its row; `self.secret` is of who started it."""
        wanted = {"code": code, "kind": kind, "name": name, "her": her, "friends": [], "hour": hour, "open": True, "about": about}
        link, self.starter, self.secret = self.live.starting._moves.start_club(None, wanted, "her-page", "another-mark")
        return self.store.club_of(link)

    def invites(self, name="Four from school"):
        """One by invitation, with a name that waits."""
        link, _, secret = self.live.starting._moves.start_club(None, {"code": "en", "kind": "letters", "name": name, "her": ASHA, "friends": [NIKHIL], "hour": None}, "a-page", "another-mark")
        self.secret = secret
        return self.store.club_of(link)

    def ours(self):
        self.store.make_ours(OURS, self.live.clock())

    def joins(self, club, name="Zubeida", code="en", furthest=None):
        """Somebody comes in at its door. Gives (their number, their secret)."""
        person, secret = self.live.starting._moves.be(club.id, {"code": code, "name": name}, "their-page")
        if furthest is not None:
            self.store.set_numbers(person, furthest, furthest)
        return person, secret

    async def visit(self, secret=None):
        """A page of `/club` that has said hello."""
        page = await visitor(self.server)
        page.secret = secret
        await page.hello()
        return page

    async def on_it(self):
        """The rows that a new page is told."""
        return (await self.visit()).state["shelf"]["clubs"]

    async def names(self):
        return [row["name"] for row in await self.on_it()]

    async def at_the_door(self, club, secret=None):
        self.server.link = club.link
        page = await self.server.browser()
        page.secret = secret
        await page.hello()
        return page


__all__ = ["running"]
