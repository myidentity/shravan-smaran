"""For the stand-in server of a club: in which night it is for whoever opens the page, and where everybody stands in it. It asks the server's own `server/nights.py` and
`server/state.py`, with the few things that a test says of the people."""

from types import SimpleNamespace

from server.nights import in_the_middle, night_for, night_of_the_room, place_in, told_no_further
from server.state import her_line, where

IN_THE_BOOK = ("reading", "paused", "asking")


class HasNights:
    """`self.book`, `self.you`, `self.people` and `self.discussion` are the stand-in's."""

    def _begin_nights(self):
        self.reached = {}  # number of somebody: how far they have come at home or in an earlier reading, where that is further than the line at which they stand here

    def has_reached(self, line, *people):
        """Their furthest line, which never goes back."""
        self.reached |= {one: max(line, self.reached.get(one, 0)) for one in people}
        return self

    def _in_store(self, one):
        """Somebody as the store has them. Who stands at the first line of all in the room or at the door has heard nothing yet."""
        has_begun = one["line"] > self.book.nights[0].first or one["place"] not in ("room", "door")
        furthest = max(one["line"] if has_begun else self.book.nights[0].first - 1, self.reached.get(one["id"], 0))
        return SimpleNamespace(**{"in_book": one["place"] in IN_THE_BOOK, **one, "furthest": furthest})

    def _club_night(self):
        """The one that the club is in for this reader."""
        return self.you and night_for(self.book, self._in_store(self.you), [self._in_store(one) for one in (self.you, *self.people)])

    def _her_line(self):
        return her_line(self.book, self.kind, self._club_night(), self._in_store(self.you))

    def _talk(self):
        """How far it goes is told to nobody further than they may open."""
        return self.discussion and {**self.discussion, "line": min(self.discussion["line"], told_no_further(self.book, self._in_store(self.you)))}

    def _where_all_begin(self):
        """The line at which the book begins for all of the room when the count is over."""
        there = [self._in_store(one) for one in (self.you, *self.people) if one["place"] == "room"]
        night = night_of_the_room(self.book, there) if self._club_night() else self.book.nights[0]
        return min((place_in(self.book, night, one) for one in there if in_the_middle(self.book, night, one)), default=night.first)
