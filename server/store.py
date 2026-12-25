"""Everything the server reads and writes. Of a secret only its SHA-256 is kept.

The table of what people ask in private is not named here: it is the worker's alone.
"""

import hashlib
import secrets
from contextlib import contextmanager

from server.db import new_number, open_db


def _hash(secret):
    return hashlib.sha256(secret.encode()).hexdigest()


class Store:
    def __init__(self, path):
        self.db = open_db(path)

    def close(self):
        self.db.close()

    @contextmanager
    def change(self):
        """Everything written inside is written together, or nothing of it."""
        self.db.execute("BEGIN IMMEDIATE")
        try:
            yield
            self.db.execute("COMMIT")
        except BaseException:
            if self.db.in_transaction:
                self.db.execute("ROLLBACK")
            raise

    def one(self, sql, *values):
        return _Row.of(self.db.execute(sql, values).fetchone())

    def all(self, sql, *values):
        return [_Row.of(row) for row in self.db.execute(sql, values)]

    def write(self, sql, *values):
        return self.db.execute(sql, values)

    def written_by_others(self):
        """A number that is another one when a program other than this has written to the file."""
        return self.db.execute("PRAGMA data_version").fetchone()[0]

    # Clubs

    def make_club(self, inviter, name, hour, first_line, now):
        """A club and its inviter, who stands at the door. Gives the club's link and the inviter's secret."""
        link, key = secrets.token_urlsafe(32), secrets.token_urlsafe(32)
        with self.change():
            club = self.db.execute(
                "INSERT INTO clubs (link, name, hour, inviter_key_hash, made_at) VALUES (?, ?, ?, ?, ?)",
                (link, name, hour, _hash(key), now),
            ).lastrowid
            self.db.execute(
                "INSERT INTO people (club, inviter, name, colour, line, furthest) VALUES (?, 1, ?, 0, ?, ?)",
                (club, inviter, first_line, first_line - 1),
            )
        return link, key

    def club_of(self, link):
        return self.one("SELECT * FROM clubs WHERE link = ?", link)

    def club(self, club):
        return self.one("SELECT * FROM clubs WHERE id = ?", club)

    def clubs(self):
        return self.all("SELECT * FROM clubs")

    def set_count(self, club, by, ends):
        self.db.execute("UPDATE clubs SET count_by = ?, count_ends = ? WHERE id = ?", (by, ends, club))

    # The minutes of the calls

    def add_minutes(self, day, club, minutes):
        self.db.execute(
            "INSERT INTO minutes (day, club, used) VALUES (?, ?, ?)"
            " ON CONFLICT (day, club) DO UPDATE SET used = used + excluded.used",
            (day, club, minutes),
        )

    def minutes(self, day, club=None):
        """Of one club, or of all of them together."""
        sql = "SELECT total(used) FROM minutes WHERE day = ?" + ("" if club is None else " AND club = ?")
        return self.db.execute(sql, (day,) if club is None else (day, club)).fetchone()[0]

    # People

    def person(self, person):
        return self.one("SELECT * FROM people WHERE id = ?", person)

    def people(self, club):
        """Everybody of the club, in the order they came."""
        return self.all("SELECT * FROM people WHERE club = ? ORDER BY colour", club)

    def in_room(self, club):
        return [person.id for person in self.people(club) if person.place == "room"]

    def person_of(self, club, secret):
        return self.one(
            "SELECT people.* FROM people JOIN browsers ON browsers.person = people.id WHERE secret_hash = ? AND club = ?",
            _hash(secret), club,
        )

    def inviter_of(self, club, key):
        """The inviter, if `key` is the secret of their own address."""
        return self.one(
            "SELECT people.* FROM people JOIN clubs ON clubs.id = people.club"
            " WHERE clubs.id = ? AND inviter_key_hash = ? AND inviter = 1",
            club, _hash(key),
        )

    def add_person(self, club, language, line, page):
        return self.db.execute(
            "INSERT INTO people (club, language, line, furthest, page, colour)"
            " SELECT ?, ?, ?, ?, ?, max(colour) + 1 FROM people WHERE club = ?",
            (club, language, line, line - 1, page, club),
        ).lastrowid

    def add_browser(self, person):
        """A new secret, by which one more browser proves to be this person."""
        secret = secrets.token_urlsafe(32)
        self.db.execute("INSERT INTO browsers (secret_hash, person) VALUES (?, ?)", (_hash(secret), person))
        return secret

    def set_language(self, person, language):
        self.db.execute("UPDATE people SET language = ? WHERE id = ?", (language, person))

    def set_name(self, person, name):
        self.db.execute("UPDATE people SET name = ? WHERE id = ?", (name, person))

    def set_been(self, person, been=True):
        self.db.execute("UPDATE people SET been = ? WHERE id = ?", (been, person))

    def set_seen(self, person, now):
        """They have a page open."""
        self.db.execute(
            "INSERT INTO seen (person, at) VALUES (?, ?) ON CONFLICT (person) DO UPDATE SET at = excluded.at", (person, now)
        )

    def heard_at(self, person):
        """When Svaram last heard words of theirs in private, or None. The worker writes it, and the server never learns which."""
        row = self.one("SELECT heard_at FROM seen WHERE person = ?", person)
        return row and row.heard_at

    def not_seen_since(self, club, moment):
        """The numbers of those of the club who have had no page open since then."""
        sql = "SELECT person FROM seen JOIN people ON people.id = seen.person WHERE club = ? AND at < ?"
        return {row[0] for row in self.db.execute(sql, (club, moment))}

    def set_page(self, person, page):
        self.db.execute("UPDATE people SET page = ? WHERE id = ?", (page, person))

    def set_line(self, person, line):
        self.db.execute("UPDATE people SET line = ? WHERE id = ?", (line, person))

    def set_begun(self, person):
        """The book is being read to them, at their line."""
        self.db.execute("UPDATE people SET in_book = 1, furthest = max(furthest, line) WHERE id = ?", (person,))

    def set_finished(self, person):
        self.db.execute("UPDATE people SET in_book = 0 WHERE id = ?", (person,))

    def want_cards_of_a_night(self, person, line, now):
        """Once for each person: a second hearing makes no second set."""
        self.db.execute("INSERT OR IGNORE INTO card_sets (person, line, wanted_at) VALUES (?, ?, ?)", (person, line, now))

    def set_place(self, person, place):
        """Leaving `reading` is a stop of the book, whatever the reason."""
        self.db.execute(
            "UPDATE people SET stop = stop + (place = 'reading' AND ? <> 'reading'), place = ? WHERE id = ?",
            (place, place, person),
        )

    # Presses on "Ask a question": that there was one, and at which line. Never what was said.

    def add_ask(self, person, now):
        """A press, with the line, the language and the stop as they stand in the store at this moment."""
        self.db.execute(
            "INSERT INTO asks (number, person, stop, line, language, pressed_at)"
            " SELECT ?, id, stop, line, language, ? FROM people WHERE id = ?",
            (new_number(), now, person),
        )

    def newest_ask(self, person):
        return self.one("SELECT * FROM asks WHERE person = ? ORDER BY id DESC LIMIT 1", person)


class _Row(dict):
    """A row as it was when it was read; its columns are read as `row.name`. Nobody changes one."""

    __getattr__ = dict.__getitem__

    @classmethod
    def of(cls, row):
        return None if row is None else cls(row)
