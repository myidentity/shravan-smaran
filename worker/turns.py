"""Sarvam refuses the sixth request at once. So those that all questions in writing need take turns: counted are the requests, and
whoever has to wait stands in line in the order they came.
"""

import asyncio
from collections import deque
from contextlib import asynccontextmanager
from types import SimpleNamespace

AT_THE_START = 2  # requests that a question sends at the same moment: the check and the writing


class TooLate(Exception):
    """The turn did not come in time."""


class Turns:
    """`most` places, one for each request that is under way."""

    def __init__(self, most):
        self.free, self._most = most, most
        self._line = deque()  # (places wanted, the future that is told when they are given)

    @property
    def waiting(self):
        """How many wait for their turn."""
        return len(self._line)

    def next(self, places=AT_THE_START):
        """The turn of one more question, which stands in line from now on, or has its places at once. `places`: how many requests it begins with."""
        return Turn(self, min(places, self._most))

    def ask_for(self, places, first=False):
        given = asyncio.get_running_loop().create_future()
        (self._line.appendleft if first else self._line.append)((places, given))
        self._hand_out()
        return given

    def give_back(self, places):
        self.free += places
        self._hand_out()

    async def wait(self, places, given, patience=None):
        """Wait until these places are given; whoever stops waiting leaves the line, or gives them back."""
        try:
            await asyncio.wait({given}, timeout=patience)
            if not given.done():
                raise TooLate
        except BaseException:
            self.leave(places, given)
            raise

    def leave(self, places, given):
        if given.done():
            self.give_back(places)
        elif (places, given) in self._line:
            self._line.remove((places, given))
            self._hand_out()

    def _hand_out(self):
        """Nobody is passed over: whoever is first waits until there is room for them, and the others behind."""
        while self._line and self._line[0][0] <= self.free:
            places, given = self._line.popleft()
            self.free -= places
            given.set_result(None)


class Turn:
    """One question. It has a place for each request of its own that is under way, and until it is answered at least one: what it still
    needs after its first two waits for nobody."""

    def __init__(self, turns, places):
        self._turns, self._places = turns, places
        self._given = turns.ask_for(places)
        self._has = self._under_way = self._wanting = 0
        self._ended = False

    async def comes(self, patience):
        """Wait for the turn, so many seconds at most. Raises TooLate."""
        await self._turns.wait(self._places, self._given, patience)
        self._has = self._places

    def end(self):
        """The question is answered. A request of it that is under way keeps its place until it ends."""
        self._ended = True
        self._give_back()

    def client(self, client):
        """Sarvam's client, with a place for each of its requests."""
        return SimpleNamespace(
            decisions=SimpleNamespace(create=self.counted(client.decisions.create)),
            chat=SimpleNamespace(completions=self.counted(client.chat.completions)),
        )

    def counted(self, call):
        """The same call, with a place for each request that it makes."""

        async def one(*given, **request):
            async with self._a_place():
                return await call(*given, **request)

        return one

    @asynccontextmanager
    async def _a_place(self):
        if self._under_way == self._has:
            await self._one_more()
        self._under_way += 1
        try:
            yield
        finally:
            self._under_way -= 1
            self._give_back()

    async def _one_more(self):
        self._wanting += 1
        try:
            self._give_back()
            await self._turns.wait(1, self._turns.ask_for(1, first=True))
            self._has += 1
        finally:
            self._wanting -= 1

    def _give_back(self):
        keeps = max(self._under_way, 0 if self._ended or self._wanting else 1)
        if self._has > keeps:
            spare, self._has = self._has - keeps, keeps
            self._turns.give_back(spare)
