"""The shelf of clubs, as a page of `/club` is told it, asking it, and "Come along": `MESSAGES.md`, "The shelf of clubs". A row says how a club reads and what it is for, and nothing of who reads
there but whether anybody does. What is asked goes by the road of the shelf of books (`shelf.py`) to `worker/clubs_asked.py`, and is kept nowhere."""

import secrets
from collections import Counter

from book.day import day_of
from server.alone import NotNow
from server.doors import OURS
from server.limits import CLUBS
from server.moves import Refused
from server.ours import OURS as THE_APPS_OWN
from server.ours import own_of, word_of
from server.readers import _must_be_typed as must_be_typed
from server.settings import own_room
from server.ways import way_of
from worker.shelf import FOUND, NONE
from worker.spending import AtTheShelf

ALONG_AN_ADDRESS = 10  # in a day
A_WORD = 8  # bytes


class ClubShelf:
    """`live`: the `Live` that this belongs to. `addresses`: whence a page comes."""

    def __init__(self, live, addresses):
        self._live, self._store, self._moves, self._clock, self._addresses = live, live.store, live.moves, live.clock, addresses
        self._words = {}  # {the number of a club: the random word by which its row is called}, until the server stops
        self._along, self._day = Counter(), None  # {the mark of an address: how often it was given an address of a club today}
        self._asking = getattr(live.alone.written, "clubs", None)  # a `worker.clubs_asked.ClubsAsked`; a stand-in for the answers in writing may have none
        self._road = live.alone.shelf.beside(self._asking, self._found)
        if self._asking:
            self._asking.stands = lambda: [self.row(club) for club in self.standing()]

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
            "ours": word_of(club),
            "empty": not there,
        }

    def _languages(self, club, there):
        let_in, own = self._moves.offered.in_(CLUBS), own_of(club)
        if not there and own and own.of_every_language:
            return list(let_in)
        read = {one.language for one in there} if there else set((club.language or "").split(","))
        return [code for code in let_in if code in read]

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
        return {code: [own.asked[code] for own in THE_APPS_OWN if own.asked and own.name in names] for code in self._moves.offered.in_(CLUBS)}

    def can_be_asked(self):
        """Whether the shelf can be asked for a club now."""
        return self._asking is not None and self._asking.is_open()

    def look(self):
        """When the server starts, about once a minute, and when somebody comes: what a club is found by is made for those that are new there, and forgotten of those that have gone."""
        if self._asking:
            self._asking.look()

    # Telling

    def visited(self, page, her):
        """What a new page is told; it is held against what stands there at its next press."""
        self.look()
        page.clubs_told = self.shown(her)
        return page.clubs_told

    def tell(self, page):
        """The shelf as it is now, if that is another one than this page was told."""
        her = page.her and self._store.person(page.her)
        if (now := self.shown(her)) != page.clubs_told:
            page.clubs_told = now
            page.tell("clubs", **now)

    # Asking

    def _who_looks(self, page):
        """Her own row, or None for who is nobody yet. Whoever is in an evening does not look along the shelf, nor who is in a club."""
        if page.word is None or page.person is not None:
            raise Refused("no hello yet, or in an evening")
        her = page.her and self._store.person(page.her)
        if her and not self._store.club(her.club).alone:
            raise NotNow("in_club")
        return her

    def asked(self, page, message):
        """What is answered to `ask_clubs`, or to `hear_shelf` at `/club`. She pays as at `/`: it is one sum for asking, of books or of clubs."""
        her = self._who_looks(page)
        if message["t"] == "ask_clubs":
            must_be_typed(message.get("text"))
        room = her and own_room(self._store.home_of(her.id).link, her.id)
        return self._road.take(page, message, AtTheShelf(room, self._addresses.mark(page.address)))

    def _found(self, page, number, told):
        """`clubs_found`, to the page that asked. Only clubs that stand there at this moment, whatever stood there when she asked; and a page knows each of them before."""
        if page.clubs_told is None or page.person is not None:
            return  # she is in the evening by now
        self.tell(page)
        there = {row["id"] for row in page.clubs_told["clubs"]}
        clubs = [club for club in told["clubs"] if club["id"] in there]
        page.tell("clubs_found", q=number, how=NONE if told["how"] == FOUND and not clubs else told["how"], clubs=clubs)

    # "Come along"

    def come_along(self, page, word):
        """The address of the club that is called so."""
        self._who_looks(page)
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
