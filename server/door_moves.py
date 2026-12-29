"""Starting a club on the page, and coming into one at its door, in the store: `MESSAGES.md`, "Starting a club, and coming in". No web here, as in `moves.py`: each is one
change, made whole or not at all; all that decides it is looked at inside of it, so that of two who press at once only one can have a name, a figure or the last place.
"""

from book.day import day_of
from server.alone import NotNow
from server.doors import SHUT, may_be_found
from server.figures import figure_for
from server.hour import hour_on
from server.messages import is_word
from server.moves import MOST_PEOPLE, Refused
from server.names import clean_about, clean_name
from server.ways import LETTERS, STARTED_ON_THE_PAGE, way_of
from worker.contact import says_where

CLUBS_A_PERSON = 3  # in a day
CLUBS_AN_ADDRESS = 10
THE_SAME_PRESS = 600.0  # seconds within which the same club from the same person is the press before, whose answer was lost


class DoorMoves:
    """`moves`: a `server.moves.Moves`. `allowance`: a `server.allowance.Allowance`."""

    def __init__(self, store, moves, allowance):
        self.store, self.moves, self.allowance = store, moves, allowance

    # Starting a club

    def start_club(self, her, wanted, page, mark):
        """`her`: the number of her own row, or None for nobody yet. `wanted`: the message `start_club`. Gives (the link, her number, her browser's new secret or
        None). What cannot be is `NotNow` with its reason."""
        code, name, (own_name, own_figure), friends = self._read(wanted)
        way = wanted["kind"]
        with self.store.change():
            if link := self._started_just_now(her, name, wanted):
                return link, her, None
            self._must_start_one(her, mark)
            now, first = self.moves.clock(), self.moves.night.first
            club, link = self.store.start_club(name, way, self._hour(way, wanted.get("hour")), now)
            if wanted.get("open"):
                self.store.open_to_anybody(club, clean_about(wanted.get("about")))
            secret, figure = None, figure_for([], own_figure)
            if her is None:
                her = self.store.add_at_door(club, own_name, figure, first, inviter=True)
                secret = self.store.add_browser(her)
                self.store.add_new_person(self.allowance.day(), mark)
            else:
                self.store.move_to_club(her, club, own_name, figure, inviter=True)
            self._is_there(her, code, page)
            self.store.set_mark(her, mark)
            self.store.set_made_by(club, her)
            for friend, figure in friends:
                self.store.add_at_door(club, friend, figure_for(self.store.people(club), figure), first, named=True)
            self.store.add_address_club(self.allowance.day(), mark)
        return link, her, secret

    def is_made(self, her, wanted):
        """Whether this very press has made its club already."""
        return self._started_just_now(her, self._read(wanted)[1], wanted) is not None

    def may_start(self, her, wanted, mark):
        """Gives (the name, the sentence) of one that anybody may find, just as they would stand there. What cannot be started now is said here, before anybody looks at them, and once more when it is made."""
        _, name, _, _ = self._read(wanted)
        self._must_start_one(her, mark)
        self._hour(wanted["kind"], wanted.get("hour"))
        return name, clean_about(wanted.get("about"))

    def _read(self, wanted):
        her, friends = wanted.get("her"), wanted.get("friends")
        if wanted.get("kind") not in STARTED_ON_THE_PAGE or not isinstance(friends, list) or len(friends) >= MOST_PEOPLE or (friends and wanted.get("open")):
            raise Refused("no club that can be started")
        self._must_be_ready(wanted.get("code"), wanted["kind"])
        name, (own_name, own_figure) = _name(wanted.get("name")), _somebody(her)
        if not name or not own_name:
            raise NotNow("name")
        if wanted.get("open") and says_where(own_name):
            raise NotNow("words", which="her")
        return wanted["code"], name, (own_name, own_figure), [(friend, figure) for friend, figure in map(_somebody, friends) if friend]

    def _started_just_now(self, her, name, wanted):
        """The link of the club that this very press has made already, or None."""
        club = her and self.store.club(self.store.person(her).club)
        same = club and club.made_by == her and (club.name, way_of(club), may_be_found(club)) == (name, wanted["kind"], bool(wanted.get("open")))
        return club.link if same and self.moves.clock() - club.made_at < THE_SAME_PRESS else None

    def _must_start_one(self, her, mark):
        if her is not None and self.club_of(self.store.person(her)):
            raise NotNow("in_club")
        day = self.allowance.day()
        if her is not None and sum(day_of(club.made_at) == day for club in self.store.started_by(her)) >= CLUBS_A_PERSON:
            raise NotNow("clubs")
        if self.store.clubs_from(day, mark) >= CLUBS_AN_ADDRESS:
            raise NotNow("clubs")
        if her is None:
            try:
                self.allowance.must_take_somebody_new(mark)
            except NotNow:
                raise NotNow("clubs") from None

    def _hour(self, way, hour):
        """The moment, or None for no day. One that is over meanwhile is no hour, nor is one that no page offers. Who write to each other never meet: they have none,
        whatever is sent."""
        if hour is None or way == LETTERS:
            return None
        if not isinstance(hour, dict):
            raise Refused("no hour")
        try:
            return hour_on(hour.get("days"), hour.get("half_hour"), self.moves.clock())
        except Refused:
            raise NotNow("hour") from None

    def club_of(self, person):
        """The club that somebody is in, or None for whoever only reads alone."""
        club = person and self.store.club(person.club)
        return club if club and not club.alone else None

    # At its door

    def names(self, club):
        """The names that were given, and whether a browser has each: all that is told of the others to whoever is nobody here yet."""
        held = self.store.held(club)
        return [{"id": one.id, "name": one.name, "colour": one.colour, "taken": one.id in held} for one in self.store.people(club) if one.named]

    def be(self, club, said, page):
        """`said`: the message `be`. Gives (their number, their browser's new secret, or None for whoever has one)."""
        with self.store.change():
            self._must_be_ready(said.get("code"), way_of(self.store.club(club)))
            own = self.store.reader_of(said["own"]) if is_word(said.get("own")) else None
            if own and own.club == club:
                return own.id, None
            if self.club_of(own):
                raise NotNow("in_club")
            if self.store.club(club).door == SHUT:
                raise NotNow("shut")
            person = self._takes_a_name(club, said["who"], own) if said.get("who") is not None else self._somebody_else(club, said, own)
            self._is_there(person, said["code"], page)
            return person, None if own else self.store.add_browser(person)

    def _takes_a_name(self, club, who, own):
        waits = self.store.person(who) if type(who) is int else None
        if waits is None or waits.club != club or not waits.named:
            raise Refused("no name of this club")
        if waits.id in self.store.held(club):
            raise NotNow("taken")
        if own is None:
            return waits.id
        self.store.drop_name(waits.id, self.moves.clock())
        self.store.move_to_club(own.id, club, waits.name, waits.colour)
        self.store.set_named(own.id)
        return own.id

    def _somebody_else(self, club, said, own):
        """Under a name of their own; an empty one stays empty, and each page writes "Guest"."""
        if self.moves.is_full(club):
            raise NotNow("full")
        name, figure = _name(said.get("name", "")), self.moves.figure_in(club, said.get("colour"))
        if may_be_found(self.store.club(club)) and says_where(name):  # by code alone: nobody waits for a model at a door
            raise NotNow("words")
        if own is None:
            return self.store.add_at_door(club, name, figure, self.moves.night.first)
        self.store.move_to_club(own.id, club, name, figure)
        return own.id

    def _is_there(self, person, code, page):
        self.store.set_language(person, code)
        self.store.set_been(person)
        self.store.set_page(person, page)
        self.store.set_seen(person, self.moves.clock())

    def _must_be_ready(self, code, way):
        if code not in self.moves.offered.this_way(way):
            raise Refused("not one of the languages")


def _name(typed):
    if not isinstance(typed, str):
        raise Refused("a name is text")
    return clean_name(typed)


def _somebody(said):
    """(the name, the figure asked for) of `{name, colour}`."""
    if not isinstance(said, dict):
        raise Refused("nobody")
    return _name(said.get("name")), said.get("colour")
