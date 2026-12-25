"""One discussion in the store, for Svaram who is in it. What was said is written and read by `handover.py`; nothing here knows
of what somebody asked in private.
"""

from dataclasses import dataclass
from time import time
from types import SimpleNamespace

from server.ways import EVENING, way_of
from worker.handover import read_talk, write_said

HEARD_EVERY = 3.0  # seconds: the moment at which words were heard is written no oftener


@dataclass(frozen=True)
class Friend:
    """Somebody of the club, as far as Svaram must know them here."""

    name: str
    language: str


class Record:
    def __init__(self, db, number):
        self._db = db
        row = db.execute("SELECT id, club, number FROM discussions WHERE number = ?", (number,)).fetchone()
        self.number = number if row else None  # None: there is no such discussion
        self._id, self._club = (row["id"], row["club"]) if row else (None, None)
        self._heard_at = None

    def link(self):
        """The link of the club, after which its room is named, or None."""
        row = self._db.execute("SELECT link FROM clubs WHERE id = ?", (self._club,)).fetchone()
        return row["link"] if row else None

    def is_evening(self):
        """Whether this is the talk of an open evening, in which the app plays three (`played.py`)."""
        row = self._db.execute("SELECT kind, writes FROM clubs WHERE id = ?", (self._club,)).fetchone()
        return row is not None and way_of(SimpleNamespace(**row)) == EVENING

    def played(self):
        """{1, 2 or 3 of `book.evening.PLAYED`: the number under which that one says something here}."""
        rows = self._db.execute("SELECT played, id FROM people WHERE club = ? AND played > 0", (self._club,))
        return {row["played"]: row["id"] for row in rows}

    def turns_over(self):
        """How many of the turns of the three are over."""
        return self._db.execute("SELECT turn FROM clubs WHERE id = ?", (self._club,)).fetchone()["turn"]

    def turn_is_over(self, number):
        """For good: no worker says it again."""
        self._db.execute("UPDATE clubs SET turn = max(turn, ?) WHERE id = ?", (number, self._club))

    def is_open(self):
        row = self._db.execute("SELECT ended_at FROM discussions WHERE id = ?", (self._id,)).fetchone()
        return row is not None and row["ended_at"] is None

    def friend(self, person):
        """Somebody of this club, or None."""
        sql = "SELECT name, language FROM people WHERE id = ? AND club = ? AND language IS NOT NULL"
        row = self._db.execute(sql, (person, self._club)).fetchone()
        return Friend(*row) if row else None

    def names(self):
        rows = self._db.execute("SELECT id, name FROM people WHERE club = ?", (self._club,))
        return {row["id"]: row["name"] for row in rows}

    def languages(self):
        """The languages of everybody who has been in the club, and English, in which it is checked and kept."""
        sql = "SELECT DISTINCT language FROM people WHERE club = ? AND been = 1 AND language IS NOT NULL ORDER BY language"
        return ("en", *(row["language"] for row in self._db.execute(sql, (self._club,)) if row["language"] != "en"))

    def furthest(self, person):
        """How far they have come themselves; before the first line for somebody who is not of this club."""
        row = self._db.execute("SELECT furthest FROM people WHERE id = ? AND club = ?", (person, self._club)).fetchone()
        return row["furthest"] if row else 0

    def line(self):
        """How far this discussion goes now: as far as whoever of those who are in it is least far."""
        return self._db.execute("SELECT line FROM discussions WHERE id = ?", (self._id,)).fetchone()["line"]

    def others_are_further(self):
        """Whether somebody who is in it now has come further than it goes."""
        sql = """SELECT max(furthest) AS most FROM people JOIN attendances ON attendances.person = people.id
                 WHERE discussion = ? AND left_at IS NULL"""
        most = self._db.execute(sql, (self._id,)).fetchone()["most"]
        return most is not None and most > self.line()

    def talk(self):
        return read_talk(self._db, self._id)

    def write(self, person, kind, english, line=None, about=None):
        """Write down what was said; gives back its number. `person` is None for Svaram."""
        return write_said(self._db, self._id, person, kind, english, line, about)

    def heard(self):
        """Words were heard: a sign of life for the server, which learns only the moment."""
        moment = time()
        if self._heard_at is None or moment - self._heard_at >= HEARD_EVERY:
            self._db.execute("UPDATE discussions SET heard_at = ? WHERE id = ?", (moment, self._id))
            self._heard_at = moment
