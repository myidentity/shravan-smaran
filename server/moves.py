"""What a person can do, and what the store holds after it. No web here: the live part tells people of it.

Each move is one change of the store, made whole or not at all. A move that is not allowed from the place where the
person is raises `Refused` and changes nothing.
"""

from server.discussions import Discussions
from server.doors import may_be_found
from server.figures import figure_for
from server.names import clean_name
from server.nights import in_the_middle, night_of_the_room, place_in
from server.offered import Offered
from server.ways import APART, EVENING, LETTERS, way_of
from worker.contact import says_where

READING_PLACES = ("reading", "paused", "asking")  # these have the person's own call room
MOST_PEOPLE = 12  # in one club, the inviter among them
MOST_BROWSERS = 48  # that may choose a language with one link: one person may open it in two
PLACE_IS_KEPT = 24 * 60 * 60.0  # seconds without a page; after them somebody new may have it


class Refused(Exception):
    """This move cannot be made from here, or not with this."""


class Full(Refused):
    """The club has all the people it can hold."""


class Moves:
    def __init__(self, store, night, clock, count_seconds, invitation_seconds=30.0, offered=None):
        """`offered`: in which languages somebody may be where, a `server.offered.Offered`."""
        self.store, self.night, self.clock, self.count_seconds = store, night, clock, count_seconds
        self.discussions = Discussions(store, clock, invitation_seconds)
        self.offered, self.ready, self.not_yet = offered or Offered(night), night.ready(), night.not_yet()

    # Who somebody is

    def new_person(self, club, code, page):
        """Somebody unknown has chosen a language: a new person, and the secret their browser keeps."""
        self._must_be_ready(code, club)
        if way_of(club) == LETTERS or may_be_found(club):
            raise Refused("whoever says no name there is a guest at the door")
        with self.store.change():
            self._must_have_a_place(club.id)
            if len(self.store.people(club.id)) - len(self._long_away(club.id)) >= MOST_BROWSERS:
                raise Full("too many have chosen a language")
            person = self.store.add_person(club.id, code, self.night.first, page, self.figure_in(club.id))
            self.store.set_seen(person, self.clock())
            return person, self.store.add_browser(person)

    def arrive(self, person, page, fresh, new_browser=False):
        """A page of theirs has connected. A fresh one becomes theirs, and finds the book standing: it has no sound
        that may play yet; after the night's end it finds the club's page. Gives the secret for a browser that has none, else None. Whoever comes back after a day to a club
        that has filled up meanwhile has no place in it, but still their line. Whoever has read at home in a language that is not offered here is spoken to in English from now on."""
        with self.store.change():
            self.store.set_own_road(person, False)
            found = self.store.person(person)
            if (spoken := self.offered.spoken(found.language, self.offered.at(self.store.club(found.club)))) != found.language:
                self.store.set_language(person, spoken)
            if found.been and not _keeps_a_place(found) and person in self._long_away(found.club) and self.is_full(found.club):
                self.store.set_been(person, False)
                self.store.set_place(person, "door")
            self.store.set_seen(person, self.clock())
            self.store.set_page(person, page)
            now = self.store.person(person)
            if fresh and now.place in ("reading", "asking"):
                self.store.set_place(person, "paused")
            elif fresh and now.place == "ended":
                self._leave_the_end(now)
                self.store.set_place(person, "door")
            return self.store.add_browser(person) if new_browser else None

    def see(self, people):
        """They have a page open now."""
        with self.store.change():
            for person in people:
                self.store.set_seen(person, self.clock())

    # At the door

    def language(self, person, code):
        with self.store.change():
            self._must_be_ready(code, self.store.club(self._from(person, "door").club))
            self.store.set_language(person, code)

    def come_in(self, person, name=None):
        if name is not None and not isinstance(name, str):
            raise Refused("a name is text")
        with self.store.change():
            found = self._from(person, "door", "ended")
            if found.language is None:
                raise Refused("no language yet")
            if way_of(self.store.club(found.club)) == LETTERS:
                raise Refused("a club that writes has no room")
            if not found.been and not _keeps_a_place(found):
                self._must_have_a_place(found.club)
            if name is not None:
                if may_be_found(self.store.club(found.club)) and says_where(name):
                    raise Refused("no name for a club that anybody may find")
                self.store.set_name(person, clean_name(name))
            self.store.set_been(person)
            self._leave_the_end(found)
            self.store.set_place(person, "room")
            self.discussions.follow(found.club)

    # In the club's room

    def start(self, person):
        """The count begins for everybody in the room. One that runs already goes on as it is."""
        with self.store.change():
            club = self.store.club(self._from(person, "room").club)
            if way_of(club) in (APART, LETTERS) or self.discussions.open_of(club.id):
                raise Refused("each reads alone, or they talk")
            if club.count_ends is None:
                self.store.set_count(club.id, person, self.clock() + self.count_seconds)

    def wait(self, person):
        """No count for anybody. Pressed when another has just stopped it, it has what it wants."""
        with self.store.change():
            self.store.set_count(self._from(person, "room").club, None, None)

    def end_count(self, club):
        """The count is over: the book begins for everybody who is in the room now, at ONE line of one night. Gives them; nobody if it is not over."""
        with self.store.change():
            found = self.store.club(club)
            if found.count_ends is None or self.clock() < found.count_ends:
                return []
            taken = self.store.in_room(club)
            line = self._line_for_all(found, [self.store.person(person) for person in taken])
            for person in taken:
                self.store.set_place_in_book(person, line)
                self._read_on(person)
            self.store.set_count(club, None, None)
            return taken

    # With the book

    def at(self, person, line):
        with self.store.change():
            if not self._keep_line(self._from(person, "reading"), line):
                raise Refused("not a line she can be at")

    def pause(self, person, line=None):
        with self.store.change():
            self._keep_line(self._from(person, "reading", "asking"), line)
            self.store.set_place(person, "paused")

    def go_on(self, person):
        """Back to the book, at their line; from the room whoever has begun it and not finished, alone and without a count."""
        with self.store.change():
            found = self._from(person, "paused", "asking", "room")
            if not found.in_book:
                raise Refused("no book to go on with")
            self._read_on(person)
            self._the_room_has_lost_somebody(found.club)

    def ask(self, person, line=None):
        with self.store.change():
            self._keep_line(self._from(person, *READING_PLACES), line)
            self.store.set_place(person, "asking")
            self.store.add_ask(person, self.clock())

    def ended(self, person):
        with self.store.change():
            found = self._from(person, "reading")
            if found.line != self.night.of(found.line).last:
                raise Refused("the night is not at its last line")
            self.store.set_place(person, "ended")
            self.store.set_finished(person)

    # Going

    def leave(self, person):
        with self.store.change():
            found = self._from(person, "room", "ended", *READING_PLACES)
            self._leave_the_end(found)
            self._to_door(found)

    def has_gone_home(self, club):
        """Somebody of the club has opened their own book instead: the room may have lost them."""
        with self.store.change():
            self._the_room_has_lost_somebody(club)

    def go_away(self, person):
        """No page of theirs has been open for a while. The room is for those who are there; a book waits."""
        with self.store.change():
            found = self.store.person(person)
            if found.place == "room":
                self._to_door(found)

    # What several moves need

    def _from(self, person, *places):
        found = self.store.person(person)
        if found is None or found.place not in places:
            raise Refused("not from here")
        return found

    def _to_door(self, person):
        self.store.set_place(person.id, "door")
        self._the_room_has_lost_somebody(person.club)

    def _the_room_has_lost_somebody(self, club):
        """An empty room counts for nobody, and a discussion needs two."""
        if not self.store.in_room(club):
            self.store.set_count(club, None, None)
        self.discussions.follow(club)

    def _line_for_all(self, club, people):
        """Where the book begins for all of them: in the night of the room, with whoever is least far of those who are in the middle of it. Who has finished it hears a part once
        more, and who has not begun it comes in there. With nobody in the middle it begins at the beginning. An open evening reads the end of Night One, whatever its visitor has read."""
        night = self.night.nights[0] if way_of(club) == EVENING else night_of_the_room(self.night, people)
        return min((place_in(self.night, night, one) for one in people if in_the_middle(self.night, night, one)), default=night.first)

    def _read_on(self, person):
        self.store.set_place(person, "reading")
        self.store.set_begun(person)

    def _leave_the_end(self, person):
        """At a night's end they stand at its last line; the next start begins at the first of that same night."""
        if person.place == "ended":
            self.store.set_line(person.id, self.night.of(person.line).first)

    def _must_have_a_place(self, club):
        if self.is_full(club):
            raise Full("nobody new can come in")

    def is_full(self, club):
        """Names that wait count too: they were given to somebody."""
        return len(self.store.people(club)) - len(self._without_a_place(club)) >= MOST_PEOPLE

    def figure_in(self, club, wanted=0):
        """The figure of somebody new there, inside the change that makes them."""
        return figure_for(self.store.people(club), wanted, self._without_a_place(club))

    def _without_a_place(self, club):
        away = self._long_away(club)
        return {one.id for one in self.store.people(club) if not _keeps_a_place(one) and (not one.been or one.id in away)}

    def _long_away(self, club):
        """Those who have had no page open for so long that somebody else may have their place."""
        return self.store.not_seen_since(club, self.clock() - PLACE_IS_KEPT)

    def _must_be_ready(self, code, club):
        if code not in self.offered.at(club):
            raise Refused("not one of the languages")

    def _keep_line(self, person, line):
        """Keeps a line of the night in which theirs stands, and none before it: no night runs on into the next. Says whether it was one."""
        if type(line) is not int or line < person.line or line not in self.night.of(person.line).starts(person.language):
            return False
        self.store.set_line(person.id, line)
        self.store.set_begun(person.id)
        return True


def _keeps_a_place(person):
    """However long they stay away, or have not come yet: who started the club, and whoever she has given a name."""
    return bool(person.inviter or person.named)
