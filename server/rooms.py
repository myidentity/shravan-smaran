"""Which rooms LiveKit is asked for. Anybody can begin to read alone, so not every room that anybody ever had: the own room of somebody
who reads alone is looked for from the moment it may be opened until ten minutes after it was last seen open. A pass from before is good for two
of them. The clubs are made by hand, and all their rooms are looked for.
"""

from server.settings import club_room, own_room

AFTER_LAST_SEEN = 600.0  # seconds
A_DAY = 24 * 60 * 60.0  # no call goes on for longer after the press that opened it


def rooms_of_clubs(store):
    """{the name of each room that a club can have: (the club, whose own it is or None)}."""
    rooms = {}
    for club in store.clubs():
        rooms[club_room(club.link)] = club, None
        for person in store.people(club.id):
            rooms[own_room(club.link, person.id)] = club, person.id
    return rooms


def rooms_of_readers(store, people):
    """The same for the own rooms of these, who read alone."""
    clubs = {person: store.club(store.person(person).club) for person in people}
    return {own_room(club.link, person): (club, person) for person, club in clubs.items()}


def rooms_of(store, now):
    """Every room of this store that may be open, for whoever knows nothing but the store."""
    return rooms_of_clubs(store) | rooms_of_readers(store, store.asked_aloud_since(now - A_DAY))


class Rooms:
    def __init__(self, store, clock):
        self._store, self._clock = store, clock
        self._last = {}  # who reads alone: when their room was last seen open, or could be opened

    def start(self):
        """What was open when the server stopped may be open still. Gives whose."""
        for person in self._store.asked_aloud_since(self._clock() - A_DAY):
            self.may_open(person)
        return list(self._last)

    def may_open(self, person):
        self._last[person] = self._clock()

    def to_look_at(self):
        return rooms_of_clubs(self._store) | rooms_of_readers(self._store, self._last)

    def livekit_says_open(self, people):
        """It has answered just now: only the own rooms of these have somebody in them."""
        now = self._clock()
        for person in set(people) & set(self._last):
            self._last[person] = now
        self._last = {person: last for person, last in self._last.items() if now - last <= AFTER_LAST_SEEN}
