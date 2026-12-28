"""Requests that are on their way to Sarvam. One that nobody waits for any more still comes to its end: only then is its true
cost known."""

import asyncio


class UnderWay:
    def __init__(self):
        self._tasks = set()

    def __iter__(self):
        return iter(self._tasks)

    def __len__(self):
        return len(self._tasks)

    def begin(self, request, silent):
        """Start a request, and count it as failed after so many silent seconds. Wait for it with `asyncio.shield`."""
        task = asyncio.create_task(asyncio.wait_for(request, silent))
        self._tasks.add(task)
        task.add_done_callback(self._ended)
        return task

    def _ended(self, task):
        self._tasks.discard(task)
        if not task.cancelled():
            task.exception()  # looked at here, so that asyncio does not write it into the log

    async def close(self):
        for task in list(self._tasks):
            task.cancel()
        await asyncio.gather(*self._tasks, return_exceptions=True)
