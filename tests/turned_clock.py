"""A clock that is turned: an hour of a server passes in a second or two. The event loop never waits for a timer. When nothing is on its way, it
puts its own time forward to the next one. Everything that counts time in the server counts by this loop then, or by `now`."""

import asyncio
import selectors
import time

LOOKS = 5  # what one socket of this machine sends another one is there at once; to be sure it is looked for more than once
STEP = 4.0  # turned seconds: a page has to answer the server's pings, one comes every ten


class _Selector(selectors.DefaultSelector):
    ahead = 0.0

    def select(self, timeout=None):
        if timeout is None or timeout <= 0:
            return super().select(timeout)
        for _ in range(LOOKS):
            if found := super().select(0):
                return found
        self.ahead += timeout
        return []


class TurnedLoop(asyncio.SelectorEventLoop):
    def __init__(self):
        self._turned = _Selector()
        super().__init__(self._turned)

    def time(self):
        return time.monotonic() + self._turned.ahead


def turned(walk):
    """Runs `walk(now)` to its end; `now()` is the time of day by the turned clock."""

    async def begin():
        loop, began = asyncio.get_running_loop(), time.time()
        base = loop.time()
        return await walk(lambda: began + loop.time() - base)

    with asyncio.Runner(loop_factory=TurnedLoop) as runner:
        return runner.run(begin())


async def pass_by(seconds, *pages, until=lambda: False):
    """So many seconds in which nobody presses anything, on pages that stay open and answer. Gives how many passed until `until` was true."""
    loop = asyncio.get_running_loop()
    began = loop.time()
    while loop.time() - began < seconds and not until():
        await asyncio.sleep(min(STEP, max(0.0, seconds - (loop.time() - began))))
        for page in pages:
            await page.heard_since(0)
    return loop.time() - began
