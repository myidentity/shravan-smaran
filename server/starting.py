"""Starting a club on the page, and coming into one at its door: `MESSAGES.md`, "Starting a club, and coming in". What it does to the store: `door_moves.py`."""

import logging

from server.alone import NotNow
from server.door_moves import DoorMoves
from server.doors import SHUT
from server.figures import free
from server.hour import in_india
from server.moves import Refused
from server.pages import CLUB

log = logging.getLogger("server")  # numbers, never a name or a link


class Starting:
    """`live`: the `Live` that this belongs to. `addresses`: whence a page comes."""

    def __init__(self, live, addresses):
        self._live, self._store, self._addresses = live, live.store, addresses
        self._allowance = live.alone.allowance
        self._moves = DoorMoves(live.store, live.moves, self._allowance)

    def told(self, her):
        """What stands in `visit` beside the evening's: whether clubs are started here, in which one she is already, what day it is. `her`: her own row, or None."""
        club = self._moves.club_of(her)
        return {"clubs": True, "club": club and {"name": club.name}, "india": in_india(self._live.clock())}

    def start(self, page, message):
        """`start_club`: tells `who` and `started`; the `ok` comes from whoever called this. Raises `Refused`, or `NotNow` with the reason."""
        if page.word is None or page.person is not None:
            raise Refused("no hello yet, or in an evening")
        mark = self._addresses.mark(page.address)
        if message.get("open"):
            raise NotNow("wait")  # nobody has looked at its name yet
        link, page.her, secret = self._moves.start_club(page.her, message, page.word, mark)
        self._live.comes_by(CLUB, page.her)  # one of her own book is hers no more, and its call ends
        log.info("person %s has started a club", page.her)
        if secret:
            self._allowance.somebody_began(mark)
            page.tell("who", secret=secret)
        page.tell("started", link=link)

    def be(self, page, message):
        """`be`, at the door of the club whose page this is."""
        if page.person is not None:
            raise Refused("somebody already")
        person, secret = self._moves.be(page.club, message, page.word)
        log.info("club %s: person %s has come to the door", page.club, person)
        self._live.comes_by(CLUB, person)
        self._live.cards.look(person)  # they may have come along
        self._live.make_theirs(page, page.club, person, page.word, secret)
        self._live.letters.tell_open(page.club)  # who will read them is another thing now

    def door(self, club, people):
        """`state.door`, for whoever is nobody here yet."""
        return {"names": self._moves.names(club.id), "free": free(people), "full": self._live.moves.is_full(club.id), "shut": club.door == SHUT}
