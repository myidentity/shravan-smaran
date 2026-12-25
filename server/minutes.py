"""How many minutes of calls may be used up in a day. LiveKit counts everybody who is in a room, Svaram too, and when a month's
minutes are gone nobody can talk any more. So the server looks about once a minute who is in the rooms of its clubs, by its own
clock and whatever a page says, and writes the minutes down. When a club, or all of them together, have had their most of the
day, their rooms are closed and no pass is given until the next one.

It also closes every room in which somebody is although nobody may be, and takes everybody out of a club's call who is not in
its room any more: a pass from before is good for two minutes, and LiveKit may have been silent when they left.
"""

import asyncio
import logging
import random
from dataclasses import dataclass
from datetime import datetime, timedelta

from server.hour import INDIA
from server.settings import club_room, identity, own_room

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


def rooms_of(store):
    """{the name of each room that a club of this store can have: (the club, whose own it is or None)}."""
    rooms = {}
    for club in store.clubs():
        rooms[club_room(club.link)] = club, None
        for person in store.people(club.id):
            rooms[own_room(club.link, person.id)] = club, person.id
    return rooms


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
        rooms = rooms_of(self._store)
        try:
            self._crowd = await self._calls.crowd(set(rooms))
        except Exception as problem:  # then they are taken to be as full as before
            log.warning("LiveKit does not say who is in the calls: %s", type(problem).__name__)
        for room, people in self._crowd.items():
            if room in rooms:
                self._store.add_minutes(day_of(self._clock()), rooms[room][0].id, len(people) * seconds / 60)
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
