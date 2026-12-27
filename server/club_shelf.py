"""The shelf of clubs, as a page of `/club` is told it, and "Come along": `MESSAGES.md`, "The shelf of clubs". A row says how a club reads and what it is for, and nothing of who reads there."""

import secrets
from collections import Counter

from book.day import day_of
from server.alone import NotNow
from server.doors import OURS
from server.moves import Refused
from server.ours import OURS as THE_APPS_OWN
from server.ways import way_of

ALONG_AN_ADDRESS = 10  # in a day
A_WORD = 8  # bytes


class ClubShelf:
    """`live`: the `Live` that this belongs to. `addresses`: whence a page comes."""

    def __init__(self, live, addresses):
        self._live, self._store, self._moves, self._clock, self._addresses = live, live.store, live.moves, live.clock, addresses
        self._words = {}  # {the number of a club: the random word by which its row is called}, until the server stops
        self._along, self._day = Counter(), None  # {the mark of an address: how often it was given an address of a club today}

    # What stands there

    def standing(self):
        """The clubs, in their order: those that readers started, the newest first, then the app's own."""
        found = [club for club in self._store.clubs_with_a_shelf_door() if not self._moves.is_full(club.id)]
        own = [club for club in found if club.door == OURS]
        return [club for club in reversed(found) if club.door != OURS] + own

    def row(self, club):
        """All that is told of it to somebody who is not in it."""
        there = [one for one in self._store.people(club.id) if one.been or one.inviter]
        return {
            "id": self._words.setdefault(club.id, secrets.token_urlsafe(A_WORD)),
            "name": club.name,
            "kind": way_of(club),
            "languages": self._languages(club, there),
            "night": self._night(there),
            "about": club.about,
            "ours": club.door == OURS,
        }

    def _languages(self, club, there):
        read = {one.language for one in there} if there else set((club.language or "").split(","))
        return [code for code in self._moves.ready if code in read]

    def _night(self, there):
        """The first that not everybody in it has finished, by their furthest lines; the last one where all of it is behind everybody."""
        nights = self._moves.night.nights
        least = min((one.furthest for one in there), default=0)
        return next((night.number for night in nights if least < night.last), nights[-1].number)

    def shown(self, her):
        """`visit.shelf`. `her`: the row of whoever has the page, or None. A person is in one club, so whoever is in one is told of none."""
        if her and not self._store.club(her.club).alone:
            return {"clubs": [], "examples": self._examples(()), "asks": False}
        standing = self.standing()
        return {"clubs": [self.row(club) for club in standing], "examples": self._examples(standing), "asks": bool(standing) and self.can_be_asked()}

    def _examples(self, standing):
        names = {club.name for club in standing if club.door == OURS}
        return {code: [own.asked[code] for own in THE_APPS_OWN if own.asked and own.name in names] for code in self._moves.ready}

    def can_be_asked(self):
        """Whether the shelf can be asked for a club now."""
        return False

    # Telling

    def visited(self, page, her):
        """What a new page is told; it is held against what stands there at its next press."""
        page.clubs_told = self.shown(her)
        return page.clubs_told

    def tell(self, page):
        """The shelf as it is now, if that is another one than this page was told."""
        her = page.her and self._store.person(page.her)
        if (now := self.shown(her)) != page.clubs_told:
            page.clubs_told = now
            page.tell("clubs", **now)

    # "Come along"

    def come_along(self, page, word):
        """The address of the club that is called so."""
        if page.word is None or page.person is not None:
            raise Refused("no hello yet, or in an evening")
        her = page.her and self._store.person(page.her)
        if her and not self._store.club(her.club).alone:
            raise NotNow("in_club")
        club = next((club for club in self.standing() if isinstance(word, str) and self._words.get(club.id) == word), None)
        if club is None:
            self.tell(page)
            raise NotNow("gone")
        self._must_be_left(self._addresses.mark(page.address))
        return club.link

    def _must_be_left(self, mark):
        if self._day != (today := day_of(self._clock())):
            self._along, self._day = Counter(), today
        if self._along[mark] >= ALONG_AN_ADDRESS:
            raise NotNow("day")
        self._along[mark] += 1
