"""How many minutes of calls may be used up in a day. LiveKit counts everybody who is in a room, Svaram too, and when a month's
minutes are gone nobody can talk any more. So the server looks about once a minute who is in its rooms, by its own clock and
whatever a page says, and writes the minutes down. When a club, a person who reads alone, their address, or all of them together
have had their most of the day (`allowance.py`), their rooms are closed and no pass is given until the next one.

It also closes every room in which somebody is although nobody may be, and takes everybody out of a club's call who is not in
its room any more: a pass from before is good for two minutes, and LiveKit may have been silent when they left.
"""

import asyncio
import logging
import random

from server.limits import WHAT, Limits
from server.settings import identity

log = logging.getLogger("server")


def add_most(parser):
    """Two of the options of `limits.py`, for `run.py` until it takes all of them."""
    for name in ("minutes_a_day", "minutes_a_club"):
        parser.add_argument("--" + name.replace("_", "-"), type=float, default=getattr(Limits, name), help=WHAT[name])


class Minutes:
    """`rooms`: which ones to look at (`rooms.py`). `may_be_open(club, person)` says whether anybody may be in this one now;
    `person` is None for the club's own."""

    def __init__(self, store, calls, clock, every, allowance, rooms, may_be_open):
        self._store, self._calls, self._clock, self._every = store, calls, clock, every
        self._allowance, self._rooms, self._may_be_open = allowance, rooms, may_be_open
        self._crowd = {}  # as it was seen last

    def are_over(self, club):
        return self._allowance.minutes_are_over(club)

    async def watch(self, after):
        """Looks for ever, and calls `after()` each time. Not at even moments: nobody can be in a room just between two looks."""
        while True:
            began = self._clock()
            await asyncio.sleep(self._every * random.uniform(0.6, 1.0))
            try:
                await self._look(max(0.0, min(self._clock() - began, 2 * self._every)))
                after()
            except Exception as problem:  # whatever it is, the next look comes; only its kind may stand in a log
                log.warning("the calls could not be looked at: %s", type(problem).__name__)

    async def _look(self, seconds):
        rooms = self._rooms.to_look_at()
        try:
            self._crowd = await self._calls.crowd(set(rooms))
            self._rooms.livekit_says_open({rooms[room][1] for room in self._crowd if room in rooms})
        except Exception as problem:  # then they are taken to be as full as before
            log.warning("LiveKit does not say who is in the calls: %s", type(problem).__name__)
        for room, people in self._crowd.items():
            if room in rooms:
                self._allowance.count(*rooms[room], len(people) * seconds / 60)
        for room, people in self._crowd.items():
            if room in rooms:
                await self._put_right(*rooms[room], people)

    async def _put_right(self, club, person, people):
        if await self._close_unless_open(club, person) or person is not None:
            return
        for one in [one.id for one in self._store.people(club.id) if identity(one.id) in people]:
            if self._store.person(one).place != "room":  # as it is now: they may have come back while another was put out
                await self._ask(f"club {club.id}: person {one} is put out of its call again", self._calls.put_out, club.link, one)

    async def _close_unless_open(self, club, person):
        """Says whether it was closed."""
        if self._may_be_open(club.id, person) and not self.are_over(club.id):
            return False
        close, whose = (self._calls.close_club_room, ()) if person is None else (self._calls.close_own_room, (person,))
        await self._ask(f"club {club.id}: the call of {person or 'the room'} is closed again", close, club.link, *whose)
        return True

    async def _ask(self, what, livekit, *about):
        """Where LiveKit does not answer, it is asked again at the next look, and the others need not wait for that."""
        log.info(what)
        try:
            await livekit(*about)
        except Exception as problem:  # only its kind may stand in a log
            log.warning("LiveKit did not do it: %s", type(problem).__name__)
