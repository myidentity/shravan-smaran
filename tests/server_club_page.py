"""Somebody of a club who stands at its door, for the tests of the club's page: a server, Sunanda who started the club, and guests with names."""

from contextlib import asynccontextmanager

from server.app import LIVE
from tests.server_club import INVITER
from tests.server_web import running


class AtTheDoor:
    """What the tests ask of a server that runs."""

    def __init__(self, server):
        self.server, self.live = server, server.app[LIVE]
        self.store = self.live.store

    async def somebody(self, name, place="door", furthest=None, **about):
        """A guest of this name, at the door or in the room. `furthest`: how far they have come."""
        one = await self.server.guest(name=name, **about)
        if place == "door":
            await one.press("leave")
        if furthest is not None:
            self.store.set_numbers(one.id, furthest, furthest)
        return one

    async def who_started_it(self):
        one = await self.server.inviter()
        await one.press("leave")
        return one

    async def told(self, page):
        """What this page shows now."""
        self.live.tell_club(1)
        await page.heard_since(0)
        return page.state["page"]

    async def others(self, page):
        """{name: what is told of them}."""
        return {one["name"]: one for one in (await self.told(page))["people"]}


@asynccontextmanager
async def at_the_door(tmp_path, night, kind="together", **about):
    async with running(tmp_path, night, **about) as server:
        club = AtTheDoor(server)
        club.store.write("UPDATE clubs SET kind = ?", kind)
        yield club


__all__ = ["INVITER", "AtTheDoor", "at_the_door"]
