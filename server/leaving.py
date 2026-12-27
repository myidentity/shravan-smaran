"""Leaving a club, and being taken out of one: `MESSAGES.md`, "Leaving a club" and "Taking somebody out". What it does to the store is one change, made whole or not at all; then her page is told, and
the others'.

Her row goes back to a book of her own, with her place, her cards, what she asked and the secret of her browser. What she wrote to the others stays with them.
"""

import logging
import secrets
import sqlite3

from server.messages import is_count, is_word
from server.moves import Refused
from server.ways import EVENING, way_of

log = logging.getLogger("server")  # numbers of clubs and people, never a name


class Leaving:
    """`live`: the `Live` that this belongs to."""

    def __init__(self, live):
        self._live, self._store = live, live.store

    def take(self, page, message):
        """`leave_club`. The answer comes before `left`, for with that her page goes."""
        try:
            before, is_over = self._leaves(page.person)
        except Refused:
            return page.tell("sorry", n=message["n"])
        except sqlite3.Error as problem:
            log.error("leave_club of person %s could not be written: %s", page.person, type(problem).__name__)
            return page.tell("sorry", n=message["n"])
        log.info("club %s: person %s has left it%s", before.club, before.id, ", and it is over" if is_over else "")
        self._live.page_of.pop(before.id, None)  # it is told `left`, not that a newer one is hers
        page.free()
        page.tell("ok", n=message["n"])
        page.tell("left")
        if is_over:
            self._nobody_is_at_the_door(before.club)
        self._live._ask_livekit(self._live.calls.put_out, before.club, before.id)  # a pass of a moment ago opens the club's call no more
        self._live.is_nobodys(before)  # her calls end, and the others are told
        self._live.letters.tell_open(before.club)

    def take_out(self, page, person):
        """By whoever started the club, of anybody else in it, wherever they are. `person`: their number. Raises `Refused`. The one who pressed is told by whoever called this."""
        before = self._is_taken_out(self._live.club_page.must_have_started_it(page), person)
        log.info("club %s: person %s was taken out by %s", before.club, before.id, page.person)
        if before.own_road:
            self._reads_on_at_her_own_book(before.id)
        else:
            self._goes_from_wherever_she_is(before)
        self._live.letters.tell_open(before.club)

    def _reads_on_at_her_own_book(self, person):
        """She has opened it at `/`: nothing of the club's is open for her, and the book she reads there is hers. So its page only forgets the club."""
        page = self._live.alone.page_of.get(person)
        if page is not None:
            page.tell("left")
        self._live.alone.tell_light(person)

    def _goes_from_wherever_she_is(self, before):
        page = self._live.page_of.pop(before.id, None)  # it is told `left`, not that a newer one is hers
        if page is not None:
            page.free()
            page.tell("left")
        self._live.is_nobodys(before)  # her calls end, the room has lost her, and the others are told

    def _nobody_is_at_the_door(self, club):
        """Whoever looks at the door of a club that is over: the link opens nothing for them either."""
        for page in [page for page in self._live.pages if page.club == club]:
            page.free()
            page.tell("no_club")

    # The one change

    def _leaves(self, person):
        """Gives (her row as it was, whether the club is over)."""
        with self._store.change():
            her = person and self._store.person(person)
            if not her or her.place != "door":
                raise Refused("nobody, or not from here")
            club = self._store.club(her.club)
            if club.alone or way_of(club) == EVENING:
                raise Refused("in no club")
            self._live.letters.kept.nobodys(her.id)
            self._goes_home(her)
            if her.named:
                self._store.add_at_door(club.id, her.name, her.colour, self._live.moves.night.first, named=True)
            return her, bool(her.inviter) and not self._somebody_takes_her_place(club.id)

    def _is_taken_out(self, club, person):
        """Gives their row as it was. A name that nobody has come under is nobody to be taken out, and no name of theirs waits afterwards."""
        with self._store.change():
            them = self._store.person(person) if is_count(person) else None
            if them is None or them.club != club or them.inviter or them.id not in self._store.held(club):
                raise Refused("nobody whom she can take out of this club")
            self._live.letters.kept.nobodys(them.id)
            self._goes_home(them)
            return them

    def _goes_home(self, her):
        """What was asked until now is another pause's, and being in the middle of the book is of one road, as whenever she goes from one to the other. Whoever is at her own book already stays
        where she is in it."""
        if her.home is None:
            self._store.make_home(her.id, self._live.clock())
        self._store.write("UPDATE people SET club = home, home = NULL, inviter = 0, named = 0, own_road = 0 WHERE id = ?", her.id)
        if not her.own_road:
            self._store.write("UPDATE people SET place = 'door', stop = stop + 1, in_book = 0 WHERE id = ?", her.id)

    def _somebody_takes_her_place(self, club):
        """She had started it. Whoever came first of those whom a browser proves to be somebody starts things there now; one who has only chosen a language at the
        door is the last to be asked. With nobody left the club is over: names that wait are nobody. Says whether there is somebody. When they came
        is known by their first browser: the store keeps these in the order in which they were made."""
        self._store.write("UPDATE clubs SET inviter_key_hash = ? WHERE id = ?", secrets.token_hex(32), club)  # of no secret: her own address is nobody's
        self._store.off_the_shelf(club)
        first = self._store.one(
            "SELECT people.id FROM people JOIN browsers ON browsers.person = people.id WHERE club = ?"
            " GROUP BY people.id ORDER BY max(been, named) DESC, min(browsers.rowid) LIMIT 1", club,
        )  # fmt: skip
        if first is None:
            self._store.write("UPDATE clubs SET empty_at = ? WHERE id = ?", self._live.clock(), club)
            return False
        self._store.write("UPDATE people SET inviter = 1 WHERE id = ?", first.id)
        return True


def has_left(store, club, secret):
    """Whether whoever has this secret is somebody, but not in this club: they were in it, for a page sends the secret that it keeps for the club. Their
    page may have lost the answer to `leave_club`, or be an older one."""
    her = store.reader_of(secret) if is_word(secret) else None
    return her is not None and her.club != club
