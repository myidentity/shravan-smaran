"""How many minutes of calls may be used up in a day. LiveKit counts everybody who is in a room, Svaram too, and when a month's
minutes are gone nobody can talk any more. So the server looks about once a minute who is in the rooms of its clubs, by its own
clock and whatever a page says, and writes the minutes down. When a club, or all of them together, have had their most of the
day, their rooms are closed and no pass is given until the next one.

It also closes every room in which somebody is although nobody may be: a pass from before is good for two minutes more.
"""

import asyncio
import logging
import random
from dataclasses import dataclass
from datetime import datetime, timedelta

from server.hour import INDIA
from server.settings import club_room, own_room

log = logging.getLogger("server")

DAY_BEGINS = timedelta(hours=5)


@dataclass(frozen=True)
class Most:
    """Minutes a day, those of all people in all rooms added up."""

    club: float = 150.0
    everybody: float = 300.0


def add_most(parser):
    """The two options of whoever starts the server."""
    everybody = "minutes of calls that all clubs together may use up in a day, everybody in a call and Svaram counted"
    parser.add_argument("--minutes-a-day", type=float, default=Most.everybody, help=everybody)
    parser.add_argument("--minutes-a-club", type=float, default=Most.club, help="the same for each club")


def day_of(moment):
    """The day that a moment belongs to: in India, and from five in the morning on."""
    return str((datetime.fromtimestamp(moment, INDIA) - DAY_BEGINS).date())


class Minutes:
    """`may_be_open(club, person)` says whether anybody may be in this room now; `person` is None for the club's own."""

    def __init__(self, store, calls, clock, every, most, may_be_open):
        self._store, self._calls, self._clock, self._every, self._most = store, calls, clock, every, most
        self._may_be_open = may_be_open
        self._crowd = {}  # as it was seen last

    def are_over(self, club):
        day = day_of(self._clock())
        return self._store.minutes(day, club) >= self._most.club or self._store.minutes(day) >= self._most.everybody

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
        rooms = self._rooms()
        try:
            self._crowd = await self._calls.crowd(set(rooms))
        except Exception as problem:  # then they are taken to be as full as before
            log.warning("LiveKit does not say who is in the calls: %s", type(problem).__name__)
        for room, people in self._crowd.items():
            if room in rooms:
                self._store.add_minutes(day_of(self._clock()), rooms[room][0].id, people * seconds / 60)
        for room in [room for room in self._crowd if room in rooms]:
            await self._close_unless_open(*rooms[room])

    def _rooms(self):
        """{the name of each room that a club of ours can have: (the club, whose own it is or None)}."""
        rooms = {}
        for club in self._store.clubs():
            rooms[club_room(club.link)] = club, None
            for person in self._store.people(club.id):
                rooms[own_room(club.link, person.id)] = club, person.id
        return rooms

    async def _close_unless_open(self, club, person):
        if self._may_be_open(club.id, person) and not self.are_over(club.id):
            return
        if person is None:
            await self._calls.close_club_room(club.link)
        else:
            await self._calls.close_own_room(club.link, person)
        log.info("club %s: the call of %s was closed again", club.id, person or "the room")
