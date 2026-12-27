"""Starting a club on the page, and coming into one at its door: `MESSAGES.md`, "Starting a club, and coming in", and "Starting one that anybody may find". What it does to the store: `door_moves.py`."""

import asyncio
import logging
import sqlite3
from collections import defaultdict
from contextlib import contextmanager
from dataclasses import dataclass

from book.day import day_of
from server.alone import NotNow
from server.door_moves import DoorMoves
from server.doors import SHUT
from server.figures import free
from server.guarded import WHY, asker_of
from server.hour import in_india
from server.moves import Refused
from server.ours import word_of
from server.pages import CLUB, Page
from worker.guard import NOT, OVER, PASSES

log = logging.getLogger("server")  # numbers, never a name or a link

LOOKS_AN_ADDRESS = 5  # in a day, at the names of clubs that anybody may find
IN_THIS_ORDER = ("name", "about")  # the two are looked at: `DoorMoves.may_start` gives them so


@dataclass(eq=False)
class _Press:
    """One "Start the club" whose words are being looked at."""

    page: Page
    word: str
    is_over: bool = False  # its page has said hello anew: it has forgotten this press


class Starting:
    """`live`: the `Live` that this belongs to. `addresses`: whence a page comes."""

    def __init__(self, live, addresses):
        self._live, self._store, self._addresses, self._clock = live, live.store, addresses, live.clock
        self._allowance = live.alone.allowance
        self._moves = DoorMoves(live.store, live.moves, self._allowance)
        self._presses = []
        self._looked, self._day = defaultdict(set), None  # {the mark of an address: the words, as numbers that nobody can read, that were looked at for it today}

    def told(self, her):
        """What stands in `visit` beside the evening's: whether clubs are started here, in which one she is already, what day it is. `her`: her own row, or None."""
        club = self._moves.club_of(her)
        return {"clubs": True, "club": club and {"name": club.name, "ours": word_of(club)}, "india": in_india(self._clock())}

    # Starting one

    def take(self, page, message):
        """`start_club`, and its answer: `who` and `started` come before the `ok`. One that anybody may find is answered later, once the guard has looked at its name and its sentence."""
        with self._says_why_not(page, message["n"]):
            if page.word is None or page.person is not None:
                raise Refused("no hello yet, or in an evening")
            if message.get("open") and not self._moves.is_made(page.her, message):
                return self._begin_to_look(page, message)
            self._start(page, message)

    @contextmanager
    def _says_why_not(self, page, n):
        try:
            yield
        except NotNow as no:
            page.tell("sorry", n=n, why=no.why, **({"which": no.which} if no.which else {}))
        except Refused:
            page.tell("sorry", n=n)
        except sqlite3.Error as problem:
            log.error("a club could not be written: %s", type(problem).__name__)
            page.tell("sorry", n=n)

    def _start(self, page, message):
        """All of it is one change, whatever was looked at before."""
        mark = self._addresses.mark(page.address)
        link, page.her, secret = self._moves.start_club(page.her, message, page.word, mark)
        self._live.comes_by(CLUB, page.her)  # one of her own book is hers no more, and its call ends
        log.info("person %s has started a club", page.her)
        if secret:
            self._allowance.somebody_began(mark)
            page.tell("who", secret=secret)
        page.tell("started", link=link)
        page.tell("ok", n=message["n"])

    # One that anybody may find: nothing of it is written before its name and its sentence have passed

    def _begin_to_look(self, page, message):
        if self._live.guard is None:
            raise NotNow("wait")
        mark = self._addresses.mark(page.address)
        words = self._moves.may_start(page.her, message, mark)
        self._must_have_a_look_left(mark, words)
        press = _Press(page, page.word)
        self._presses.append(press)
        self._live.runs(self._looks_and_starts(press, message, words, asker_of(self._store, page.her, mark)))

    async def _looks_and_starts(self, press, message, words, asker):
        """Her page may have gone while the guard looked, or have said hello anew: then nobody waits for this club, and nothing is made."""
        guard = self._live.guard
        try:  # each by itself: so the page can be told which of them cannot stand there, and a name that has passed is not looked at again with another sentence
            looked = await asyncio.gather(*(guard.look((text,), asker) for text in words if text))
        finally:
            self._presses.remove(press)
        page = press.page
        if press.is_over or page not in self._live.pages:
            return
        with self._says_why_not(page, message["n"]):
            if NOT in looked:
                return page.tell("sorry", n=message["n"], why=WHY[NOT], which=IN_THIS_ORDER[looked.index(NOT)])
            if any(answer != PASSES for answer in looked):
                raise NotNow(WHY[OVER] if OVER in looked else "wait")
            self._start(page, message)

    def says_hello(self, word):
        """A page says hello anew, on this line or on another. `word`: its own, as it has sent it."""
        for press in self._presses:
            press.is_over = press.is_over or press.word == word

    def _must_have_a_look_left(self, mark, words):
        """The same words are one look, however often nobody has answered."""
        if all(self._live.guard.knows((text,)) for text in words if text):
            return
        if self._day != (today := day_of(self._clock())):
            self._looked, self._day = defaultdict(set), today
        looked, these = self._looked[mark], hash(words)
        if these not in looked and len(looked) >= LOOKS_AN_ADDRESS:
            raise NotNow("day")
        looked.add(these)

    # At its door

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
