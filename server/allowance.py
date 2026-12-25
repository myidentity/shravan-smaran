"""How much is left, but for the rupees, which `worker/written.py` and the worker count: the minutes of a day, the calls of a moment, and
how many new people may come from one address. The numbers stand in `limits.py`.
"""

from collections import deque

from book.day import day_of
from server.alone import NotNow
from server.ways import EVENING, way_of

A_MINUTE = 60.0
A_VISIT_TAKES = 6.0  # minutes in calls: what a whole visit to the open evening is expected to use up. So much is set aside for each when it begins


class Allowance:
    def __init__(self, store, clock, limits):
        self._store, self._clock, self._limits = store, clock, limits
        self._began = deque()  # (when, from which mark) of whoever has begun to read alone in the last minute

    def day(self):
        return day_of(self._clock())

    # New people

    def must_take_somebody_new(self, mark):
        if self._store.from_address(self.day(), mark)[1] >= self._limits.people_a_day:
            raise NotNow("people_today")
        while self._began and self._began[0][0] <= self._clock() - A_MINUTE:
            self._began.popleft()
        if sum(from_there == mark for _, from_there in self._began) >= self._limits.people_a_minute:
            raise NotNow("people")

    def somebody_began(self, mark):
        self._began.append((self._clock(), mark))

    # Minutes

    def count(self, club, person, minutes):
        """Minutes in a call of this club; `person`: in whose own room, or None for the club's."""
        self._store.add_minutes(self.day(), club.id, minutes)
        mark = self._store.mark_of(person) if club.alone else None
        if mark is not None:
            self._store.add_address_minutes(self.day(), mark, minutes)

    def minutes_are_over(self, club):
        """For whoever is in this club. One that stands for somebody's own book ends with their own most and their address's, and with that of the club they
        are in, for which it counts too."""
        club, day, limits = self._store.club(club), self.day(), self._limits
        if self._store.minutes(day) >= limits.minutes_a_day:
            return True
        used = self._store.minutes(day, club.id)
        if way_of(club) == EVENING:
            return used >= limits.minutes_a_visit or self._store.minutes_of_evenings(day) >= limits.minutes_for_visits
        if not club.alone:
            return used + self._store.minutes_of_members(day, club.id) >= limits.minutes_a_club
        reader = self._store.whose_book(club.id)
        from_there = self._store.from_address(day, self._store.mark_of(reader.id))[0]
        if used >= limits.minutes_a_person or from_there >= limits.minutes_an_address:
            return True
        return reader.club != club.id and self.minutes_are_over(reader.club)

    def a_visit_is_left(self, open_ones):
        """Whether one more visit to the open evening can have its minutes today. `open_ones`: the evenings that are not over: what each has not used
        yet is set aside for it."""
        day, limits = self.day(), self._limits
        aside = sum(max(0.0, A_VISIT_TAKES - self._store.minutes(day, club.id)) for club in open_ones)
        left = min(limits.minutes_for_visits - self._store.minutes_of_evenings(day), limits.minutes_a_day - self._store.minutes(day))
        return left - aside >= A_VISIT_TAKES

    # Calls

    def must_have_a_call_for(self, person, open_now):
        """`open_now`: whoever reads alone and has a call open. One person has one room, so a call of hers is counted once."""
        others = set(open_now) - {person}
        mark = self._store.mark_of(person)
        from_there = [other for other in others if self._store.mark_of(other) == mark]
        limits = self._limits
        if limits.calls_a_person < 1 or len(from_there) >= limits.calls_an_address or len(others) >= limits.calls_at_once:
            raise NotNow("calls")
