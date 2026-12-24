"""An alarm that can be held: a count that stops while she speaks and goes on where it was."""

import asyncio


def now():
    return asyncio.get_running_loop().time()


class Alarm:
    def __init__(self, ring):
        self._ring = ring
        self._due = self._handle = None

    def set(self, seconds):
        """Ring in so many seconds; what was set before is forgotten."""
        self._due = now() + seconds
        self.go_on()

    def hold(self):
        """Do not ring for now, but remember when it was due."""
        if self._handle:
            self._handle.cancel()
            self._handle = None

    def go_on(self):
        """Ring when it was due, or at once if that has passed. An alarm that was not set stays silent."""
        self.hold()
        if self._due is not None:
            self._handle = asyncio.get_running_loop().call_at(self._due, self._rings)

    def stop(self):
        self.hold()
        self._due = None

    def _rings(self):
        self.stop()
        self._ring()
