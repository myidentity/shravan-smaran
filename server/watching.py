"""What changes without a press of anybody's: what the worker has written, the minute that goes by, the count that ends, and people who have no page open any more.
A part of `Live` (`live.py`), which inherits it and holds all that is named here by `self`.
"""

import asyncio
import logging
import sqlite3

from server.ways import EVENING, way_of

log = logging.getLogger("server")  # numbers of clubs and people, never a name


class Watching:
    async def _watch_store(self):
        """The worker does not call the server: it writes, and what it has written may show on a page."""
        seen = self.store.written_by_others()
        while True:
            await asyncio.sleep(self.times.look_at_store)
            try:
                written = self.store.written_by_others()
                if written != seen:
                    seen = written
                    self._tell_everybody()
            except sqlite3.Error as problem:
                log.error("the store could not be looked at: %s", type(problem).__name__)

    def _calls_were_looked_at(self):
        """About once a minute. A club that has had its most of the day has no call left in which a discussion could go on."""
        for club in self.store.clubs():
            if way_of(club) != EVENING and self.minutes.are_over(club.id):  # an evening is over as a whole: open_evening.py
                self.moves.end_discussion(club.id, "too_long")
        self.moves.see(self.page_of)
        for person in self.page_of:  # a day may have turned
            self.cards.look(person)
        self._tell_everybody()
        self.alone.looked_at()
        self.open_evening.looked_at({page.club for page in self.pages})

    # The count

    def _keep_time(self, club):
        timer = self.counts.pop(club.id, None)
        if timer is not None:
            timer.cancel()
        if club.count_ends is not None and not self.stopped:
            self.counts[club.id] = self._later(club.count_ends - self.clock(), self._count_over, club.id)

    def _count_over(self, club):
        taken = self.moves.end_count(club)
        for person in taken:
            self.rest.stirred(self.store.person(person))
            self._ask_livekit(self.calls.put_out, club, person)
            self._ask_livekit(self.calls.send_worker, club, person)
        if taken:
            log.info("club %s: the count has ended with %s people", club, len(taken))
        self.tell_club(club)

    # People without a page

    def have_a_page(self):
        """Also whoever has lost their line only for a moment."""
        return {*self.page_of, *(self.absent.keys() - self.gone)}

    def _watch_absence(self, person):
        if not self.stopped:
            self.absent[person] = [
                self._later(self.times.leaves_room, self._go_away, person),
                self._later(self.times.left_out, self._leave_out, person),
            ]

    def _end_absence(self, person):
        self.left_out.discard(person)
        self.gone.discard(person)
        for timer in self.absent.pop(person, []):
            timer.cancel()

    def _go_away(self, person):
        before = self.store.person(person)
        if before is None:
            return  # an evening of an earlier day, which is deleted
        self.open_evening.gone(before)
        self.moves.go_away(person)
        self.gone.add(person)
        if before.place == "room":
            self._ask_livekit(self.calls.put_out, before.club, person)
        self.tell_club(before.club)

    def _leave_out(self, person):
        self.left_out.add(person)
        if left := self.store.person(person):
            self.tell_club(left.club)
