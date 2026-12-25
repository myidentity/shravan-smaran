"""A made-up club for the server's tests: the store, the moves, and a clock that a test turns by hand."""

from server.discussion_moves import ClubMoves
from server.store import Store

INVITER, CLUB = "Sunanda", "The well readers"
NOON = 1_800_000_000.0
COUNT = 5.0


class Clock:
    def __init__(self, now=NOON):
        self.now = now

    def __call__(self):
        return self.now


class MadeClub:
    """One club in a store of its own, and everything a test does to it."""

    def __init__(self, path, night, hour=None):
        self.path, self.night, self.clock = path, night, Clock()
        self.store = Store(path)
        self.link, self.key = self.store.make_club(INVITER, CLUB, hour, night.first, self.clock())
        self.moves = ClubMoves(self.store, night, self.clock, COUNT)

    @property
    def club(self):
        return self.store.club_of(self.link)

    @property
    def inviter(self):
        return next(person for person in self.store.people(self.club.id) if person.inviter)

    def person(self, who):
        return self.store.person(getattr(who, "id", who))

    def guest(self, language="en", name=None, page="a-page"):
        """Somebody who has chosen a language and come in."""
        guest, _ = self.moves.new_person(self.club, language, page)
        self.moves.come_in(guest, name)
        return guest

    def reader(self, line=None, **about):
        guest = self.guest(**about)
        self.read()
        if line:
            self.moves.at(guest, line)
        return guest

    def read(self):
        """The count, from the press to its end, for everybody in the room."""
        somebody = next(person for person in self.store.people(self.club.id) if person.place == "room")
        self.moves.start(somebody.id)
        self.clock.now += COUNT
        return self.moves.end_count(self.club.id)

    def discuss(self, who, line=None):
        """Everybody of the club has a page open."""
        self.moves.discuss(who, line, {person.id for person in self.store.people(self.club.id)})

    def again(self):
        """The same file, opened by a server that has just been started."""
        self.store.close()
        self.store = Store(self.path)
        self.moves = ClubMoves(self.store, self.night, self.clock, COUNT)
