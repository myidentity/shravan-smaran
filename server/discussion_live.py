"""The discussions as they happen: noticing after every change that one has opened or ended, sending Svaram, the end that
only a clock brings, and what each page is told of it. The store knows everything here but for how long an end is explained.
"""

import logging

from server.state import milliseconds
from server.ways import EVENING, way_of

log = logging.getLogger("server")


class Talks:
    """`later(seconds, do, club)` makes a timer, `tell(club)` tells every page of the club on which something has changed,
    `send_svaram(club, number)` sends the worker to a discussion unless it is there."""

    def __init__(self, moves, clock, times, later, tell, send_svaram):
        self._moves, self._store, self._discussions = moves, moves.store, moves.discussions
        self._clock, self._times = clock, times
        self._later, self._tell, self._send_svaram = later, tell, send_svaram
        self._open = {}  # club: the discussion that was open when this was last looked at
        self._over = {}  # person: (why the discussion ended that they were in, until when that is said)
        self._timers = {}

    def stop(self):
        for timer in self._timers.values():
            timer.cancel()

    def start(self, club):
        """The server has just started. One that was open goes on; Svaram is sent when somebody comes back to it."""
        found = self._discussions.open_of(club)
        if found:
            self._open[club] = found.id
        self.follow(club)

    def follow(self, club):
        """After every change of the club, before anybody is told: the store may hold another discussion than a moment ago."""
        found, known, now = self._discussions.open_of(club), self._open.get(club), self._clock()
        room = self._store.in_room(club)
        if known and not (found and found.id == known):
            ended = self._discussions.one(known)
            log.info("club %s: discussion %s has ended: %s", club, ended.id, ended.why)
            self._over |= {person: (ended.why, ended.ended_at + self._times.says_why) for person in room}
            del self._open[club]
        if found and found.id != known:
            log.info("club %s: discussion %s is open", club, found.id)
            self._open[club] = found.id
            self._send_svaram(club, found.number)
        people = [person.id for person in self._store.people(club)]
        for person in people:
            if person in self._over and (found or person not in room or self._over[person][1] <= now):
                del self._over[person]
        self._keep_time(club, found, [self._over[person][1] for person in people if person in self._over])

    def _keep_time(self, club, found, ends):
        """One timer a club: until nobody has come, or until an end has been explained for long enough."""
        if club in self._timers:
            self._timers.pop(club).cancel()
        if found and self._discussions.came(found.id) < 2 and way_of(self._store.club(club)) != EVENING:  # there nobody else can come
            ends = [found.opened_at + self._times.nobody_came]
        if ends:
            self._timers[club] = self._later(min(ends) - self._clock(), self._time_is_over, club)

    def _time_is_over(self, club):
        self._moves.nobody_came(club, self._times.nobody_came)
        self._tell(club)

    def call_svaram(self, club):
        """Sent to the open discussion, if there is one and Svaram is missing."""
        found = self._discussions.open_of(club)
        if found:
            self._send_svaram(club, found.number)

    # For the clock of calls that nobody uses (rest.py)

    def held(self, club):
        """For how many seconds more the words that Svaram has heard hold the call of the club's room."""
        found = self._discussions.open_of(club)
        if found is None or found.heard_at is None:
            return 0
        return max(0, found.heard_at + self._times.rest - self._clock())

    def come_to_rest(self, club, why):
        self._moves.end_discussion(club, why)
        self._tell(club)

    # For the state

    def shown(self, people, person, here, enough):
        """What one reader is told: `discussion`, `may_discuss` and `over` of `MESSAGES.md`. `enough`: no call can be had today."""
        you = next((somebody for somebody in people if somebody.id == person), None)
        if you is None:
            return {"discussion": None, "may_discuss": False, "over": None}
        return {
            "discussion": self._discussion(you) if you.place in ("room", "reading", "paused") else None,
            "may_discuss": not enough and self._moves.may_discuss(people, you, here),
            "over": self._over.get(person, (None,))[0],
        }

    def _discussion(self, you):
        found, now = self._discussions.open_of(you.club), self._clock()
        if found is None:
            return None
        invited = self._discussions.invited_until(found.id, you.id) - now if you.place != "room" else 0
        return {
            "number": found.number,
            "line": found.line,
            "by": found.asked_by,
            "open_ms": milliseconds(now - found.opened_at),
            "invited_ms": milliseconds(invited),
        }
