"""What becomes of an open evening in the store after it was begun (`evenings.py`): she comes back to it, the talk opens, it is over. Each is one change,
made whole or not at all. No web here.
"""

from server.moves import Refused

AT_A_TOP = "too_long"  # why the talk of an evening ended that a top, or its longest time, has ended


class EveningMoves:
    """`moves`: those of a club, on the same store. `evenings`: a `server.evenings.Evenings`."""

    def __init__(self, moves, evenings):
        self.store, self.night, self.clock, self.count_seconds = moves.store, moves.night, moves.clock, moves.count_seconds
        self.discussions, self.evenings = moves.discussions, evenings

    def is_open(self, club):
        """Whether its talk is open."""
        return self.discussions.open_of(club) is not None

    def back_in(self, person, page):
        """She has pressed "Join now" while hers is open: to where she was. Where the book had not begun yet the count begins anew."""
        with self.store.change():
            found = self.store.person(person)
            self.store.set_seen(person, self.clock())
            self.store.set_page(person, page)
            if found.place == "door" and found.line == self.night.evening().first:
                self.store.set_place(person, "room")
                self.store.set_count(found.club, person, self.clock() + self.count_seconds)
            elif found.place in ("door", "paused"):
                self.store.set_place(person, "reading")

    def talk_opens(self, person):
        """The last line is over. The talk goes as far as the visit's row, which is the night's end."""
        with self.store.change():
            self._begin_to_talk(person)

    def over_without_a_talk(self, person):
        """The last line is over, and nothing is left for a talk."""
        with self.store.change():
            self._begin_to_talk(person)
            self._end(self.store.person(person).club, AT_A_TOP)

    def over(self, club, why):
        """The talk ends, she stands at the night's end, and her own row gets the night's cards. Says whether it was not over before."""
        with self.store.change():
            if self.store.club(club).over_at is not None:
                return False
            self._end(club, why)
            return True

    def ended_at_a_top(self, club):
        last = self.store.one("SELECT why FROM discussions WHERE club = ? ORDER BY id DESC LIMIT 1", club)
        return last is not None and last.why == AT_A_TOP

    # Inside a change

    def _begin_to_talk(self, person):
        found = self.store.person(person)
        if found.place != "reading" or found.line != self.night.last:
            raise Refused("the book is not at its last line")
        self.store.set_place(person, "room")
        self.discussions.begin(found)
        self.discussions.follow(found.club)

    def _end(self, club, why):
        found = self.discussions.open_of(club)
        if found is not None:
            self.discussions.end(found, why)
        self.store.set_place(self.evenings.visitor(club).id, "ended")
        self.evenings.over(club)
