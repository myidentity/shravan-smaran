"""What a person can do about a discussion, beside the moves of `moves.py`, and the ends that no press brings."""

from server.moves import Moves, Refused
from server.ways import APART, way_of

WITH_THE_BOOK = ("reading", "paused")


class ClubMoves(Moves):
    """All the moves there are."""

    def discuss(self, person, line, here):
        """Opens a discussion, or joins the open one. `here`: everybody who has a page open."""
        with self.store.change():
            found = self._from(person, "room", *WITH_THE_BOOK)
            if not self.may_discuss(self.store.people(found.club), found, here):
                raise Refused("nobody to talk with, or nothing to talk about")
            self._to_the_room(found, line)
            if self.discussions.open_of(found.club) is None:
                self.store.set_count(found.club, None, None)
                self.discussions.begin(self.store.person(person))
            self.discussions.follow(found.club)

    def join(self, person, line=None):
        with self.store.change():
            found = self._from(person, *WITH_THE_BOOK)
            self._to_the_room(found, line)
            self.discussions.follow(found.club)

    def not_now(self, person):
        with self.store.change():
            found = self.discussions.open_of(self._from(person, *WITH_THE_BOOK).club)
            if found is not None:
                self.discussions.put_away(found.id, person)

    def call_svaram(self, person):
        """Nothing changes in the store: what is asked for here, LiveKit does."""
        if self.discussions.open_of(self._from(person, "room").club) is None:
            raise Refused("Svaram is in the club's room for a discussion only")

    def nobody_came(self, club, after):
        """Ends the discussion if it has been open for so many seconds with one person alone."""
        with self.store.change():
            found = self.discussions.open_of(club)
            if found and self.clock() >= found.opened_at + after and self.discussions.came(found.id) < 2:
                self.discussions.end(found, "nobody_came")

    def end_discussion(self, club, why):
        """Ends the open one, if there is one."""
        with self.store.change():
            found = self.discussions.open_of(club)
            if found:
                self.discussions.end(found, why)

    def may_discuss(self, people, you, here):
        """Somebody else of the club has a page open, and she who reads, or somebody in the room with her, has begun the book. Where they read apart the other one has to be in
        the room too: whoever looks at the club's page only is not taken for somebody to talk with."""
        if you.place in WITH_THE_BOOK:
            tell_of_it = [you]
        elif you.place == "room":
            tell_of_it = [person for person in people if person.place == "room"]
        else:
            return False
        others = [person for person in people if person.id != you.id and person.id in here and (person.been or person.inviter)]
        if you.place == "room" and way_of(self.store.club(you.club)) == APART:
            others = [person for person in others if person.place == "room"]
        return bool(others) and any(person.furthest >= self.night.first for person in tell_of_it)

    def _to_the_room(self, person, line):
        """`line`: the one marked on her screen. Who is in the room already has no book open, and none is taken from there."""
        if person.place != "room":
            self._keep_line(person, line)
            self.store.set_place(person.id, "room")
