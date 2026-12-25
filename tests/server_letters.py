"""A club whose people write to each other, for the server's tests: Asha has started it on the page of `/club`, Meera and Nikhil have come in under the names she gave. And
a stand-in for the road by which a letter comes into another language, which is no kinder than the real one: late, failing, refused, without money."""

import asyncio
from contextlib import asynccontextmanager
from typing import NamedTuple

from server.app import LIVE
from tests.made_night import LAST
from tests.server_club import Clock
from tests.server_visitor import visitor
from tests.server_web import PATIENCE, running

ASHA, MEERA, NIKHIL = "Asha", "Meera", "Nikhil"
WANTED = {
    "code": "en", "kind": "letters", "name": "Sunday readers", "her": {"name": ASHA, "colour": 0},
    "friends": [{"name": MEERA, "colour": 1}, {"name": NIKHIL, "colour": 3}], "hour": None,
}  # fmt: skip


class Put(NamedTuple):
    """What the road gives back: the agreement with `worker/letters.py`."""

    words: str | None
    tried: bool
    spent: bool


FAILED, REFUSED, SPENT = Put(None, True, False), Put(None, False, False), Put(None, False, True)


def in_language(words, target):
    """What the stand-in makes of a letter."""
    return f"[{target}] {words}"


class MadeRoad:
    """`asked`: every asking, as it came. `answer`: a `Put` that is given for each, or None for a letter that comes right. `hold()`: from now on none is answered before
    `let_go()`. `breaks`: it raises, which the real one never does."""

    def __init__(self):
        self.asked, self.answer, self.breaks = [], None, False
        self._go = asyncio.Event()
        self._go.set()

    def hold(self):
        self._go.clear()

    def let_go(self):
        self._go.set()

    async def put(self, words, source, target, friends, payer):
        self.asked.append((words, source, target, tuple(friends), payer))
        await self._go.wait()
        if self.breaks:
            raise RuntimeError(words)
        return self.answer or Put(in_language(words, target), True, False)

    def pairs(self):
        """(the letter, into which language) of every asking."""
        return [(words, target) for words, _, target, _, _ in self.asked]


class Writing:
    def __init__(self, server, clock, road):
        self.server, self.clock, self.road, self.live = server, clock, road, server.app[LIVE]
        self.store, self._typed = self.live.store, 100

    @property
    def club(self):
        return self.store.club_of(self.server.link)

    async def started(self, **other):
        """Asha's page of the club, which she has just started."""
        page = await visitor(self.server)
        await page.hello()
        assert (await page.press("start_club", **{**WANTED, **other}))["t"] == "ok", page.told[-1]
        self.server.link = next(message["link"] for message in page.told if message["t"] == "started")
        her = await self.server.browser(like=page)
        await her.hello()
        return her

    async def comes(self, name, language="en"):
        """The page of whoever takes one of the names that wait."""
        page = await self.server.browser()
        await page.hello()
        who = next(one["id"] for one in page.state["door"]["names"] if one["name"] == name)
        assert (await page.press("be", code=language, who=who))["t"] == "ok"
        return page

    def finishes(self, *pages):
        for page in pages:
            self.store.set_numbers(page.id, LAST, LAST)

    async def three(self, asha="en", meera="en", nikhil="kn", finished=True):
        her = await self.started(code=asha)
        pages = her, await self.comes(MEERA, meera), await self.comes(NIKHIL, nikhil)
        if finished:
            self.finishes(*pages)
        return pages

    async def writes(self, page, words="I would have been too shy as well.", **what):
        """Gives the answer."""
        self._typed += 1
        return await page.press("send_letter", **{"night": 1, "typed": self._typed, "words": words, **what})

    async def opens(self, page):
        """`letters`, and what this page is told of them."""
        assert (await page.press("letters", night=1))["t"] == "ok", page.told[-1]
        return await told_next(page)

    async def own_book(self, page):
        """The page at `/` of whoever has this page of the club."""
        own = await self.server.alone(like=page)
        await own.hello()
        assert own.you is not None
        return own

    def row(self, number):
        return self.store.one("SELECT * FROM letters WHERE number = ?", number)

    def rows(self, table):
        return self.store.all(f"SELECT * FROM {table}")


async def told_next(page, t="letters"):
    while (message := await page.next())["t"] != t:
        pass
    return message


async def told_until(page, right):
    """The next `letters` for which this is right."""
    async with asyncio.timeout(PATIENCE):
        while not right(message := await told_next(page)):
            pass
    return message


def last_told(page, t="letters"):
    return next((message for message in reversed(page.told) if message["t"] == t), None)


def words(message):
    return [letter["words"] for letter in message["letters"]]


@asynccontextmanager
async def writing(tmp_path, night, **about):
    """The server, with a clock that a test turns and a road that costs nothing."""
    clock, road = Clock(), MadeRoad()
    async with running(tmp_path, night, clock=clock, **about) as server:
        club = Writing(server, clock, road)
        club.live.letters.road = road
        yield club
