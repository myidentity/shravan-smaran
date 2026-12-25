"""Whose page an open one of a club is: the hello by which it becomes somebody's, the road by which they come, and letting it go. A part of `Live` (`live.py`), which
inherits it and holds all that is named here by `self`.
"""

from server.leaving import has_left
from server.messages import is_word
from server.moves import READING_PLACES, Refused
from server.pages import CLUB, OWN, make_theirs


class WhosePage:
    def _hello(self, page, message):
        link, word, fresh = message.get("link"), message.get("page"), message.get("fresh") is True
        if not is_word(link) or not is_word(word):
            raise Refused("a hello without a link or a page")
        self.let_go(page)
        club = self.store.club_of(link)
        if club is None:
            page.tell("no_club")
            raise Refused("no such club")
        person, new_browser = self._who(club, message)
        if person is None and has_left(self.store, club.id, message.get("secret")):
            page.tell("left")
            raise Refused("in this club no more")
        if person is None:
            page.club, page.word = club.id, word
            return self.tell_club(club.id, page)
        if not fresh and person.page not in (None, word):
            page.tell("replaced")
            raise Refused("a newer page is theirs")
        self.comes_by(CLUB, person.id)
        secret = self.moves.arrive(person.id, word, fresh, new_browser)
        self.cards.look(person.id)
        self.cards.ask_again(person.id, lambda: self._cards_came(person.id))
        if fresh:
            self._stirred(self.store.person(person.id))
        self.make_theirs(page, club.id, person.id, word, secret)

    def _who(self, club, message):
        """The person whose secret this is, and whether their browser still needs a secret of its own."""
        secret, key = message.get("secret"), message.get("inviter")
        known = self.store.person_of(club.id, secret) if is_word(secret) else None
        inviter = self.store.inviter_of(club.id, key) if is_word(key) else None
        if inviter is None:
            return known, False
        return inviter, known is None or known.id != inviter.id

    def comes_by(self, road, person):
        """They have opened a page by this road. They are one person with one page: one of the other road is theirs no more. Its call ends, and who comes
        from the club to their own book is gone from there."""
        before = self.store.person(person)
        older = (self.page_of if road == OWN else self.alone.page_of).pop(person, None)
        if older is not None:
            older.tell("replaced")
            older.free()
        if road == CLUB:
            return self.her_calls.close(person)
        self._end_absence(person)
        if self.store.club(before.club).alone or before.own_road:
            return
        self._later(0.0, self.gone_home, (person, before.club, before.place))

    def is_nobodys(self, before):
        """No browser has this name any more. `before`: the row as it was. Whatever page was theirs, on either road, is nobody's, and no call of theirs is open."""
        for page_of in (self.page_of, self.alone.page_of):
            older = page_of.pop(before.id, None)
            if older is not None:
                older.tell("replaced")
                older.free()
        self._end_absence(before.id)
        self.her_calls.close(before.id)
        self._later(0.0, self.gone_home, (before.id, before.club, before.place))

    def gone_home(self, who):
        """After the change that took them there: the others are told, and no call of the club's is open for them."""
        person, club, place = who
        if place == "room":
            self._ask_livekit(self.calls.put_out, club, person)
        if place in READING_PLACES:
            self._ask_livekit(self.calls.close_own_room, club, person)
        self.moves.has_gone_home(club)
        self.tell_club(club)

    def make_theirs(self, page, club, person, word, secret):
        make_theirs(self.page_of, page, person, word)
        page.club = club
        self._end_absence(person)
        if secret is not None:
            page.tell("who", secret=secret)
        self.tell_club(club, page)
        if self.store.person(person).place == "room":
            self.talks.call_svaram(club)

    def let_go(self, page):
        """The page is closed, or says hello anew: until it does, its person has no page."""
        person = page.person
        page.free()
        if person is not None and self.page_of.get(person) is page:
            del self.page_of[person]
            self._watch_absence(person)
