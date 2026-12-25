"""Everything the server reads and writes. Of a secret only its SHA-256 is kept.

The table of what people ask in private is not named here: it is the worker's alone.
"""

import hashlib
import secrets
from contextlib import contextmanager

from book.evening import PLAYED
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
        """The club of this link, or None. The book of somebody who reads alone has a link too, and so has an open evening: both open nothing."""
        return self.one("SELECT * FROM clubs WHERE link = ? AND alone = 0 AND kind <> 'evening'", link)

    def club(self, club):
        return self.one("SELECT * FROM clubs WHERE id = ?", club)

    def clubs(self):
        """Those in whose rooms several can be, the open evenings among them; none of somebody who reads alone."""
        return self.all("SELECT * FROM clubs WHERE alone = 0")

    def set_count(self, club, by, ends):
        self.db.execute("UPDATE clubs SET count_by = ?, count_ends = ? WHERE id = ?", (by, ends, club))

    # Who reads alone: the one person of a club that nobody can come into

    def add_reader(self, language, way, place, line, page, now):
        club = self._add_club_of_one(now)
        return self.db.execute(
            "INSERT INTO people (club, inviter, language, colour, place, line, furthest, way, page, in_book) VALUES (?, 1, ?, 0, ?, ?, ?, ?, ?, ?)",
            (club, language, place, line, line - 1, way, page, place != "door"),
        ).lastrowid

    def reader_of(self, secret):
        """Whose own book this is, by the secret of their browser: somebody who reads alone, or somebody of a club who has opened `/`. Nobody has one in an
        open evening."""
        return self.one(
            "SELECT people.* FROM people JOIN browsers ON browsers.person = people.id JOIN clubs ON clubs.id = people.club"
            " WHERE secret_hash = ? AND kind <> 'evening'",
            _hash(secret),
        )

    def home_of(self, person):
        """The club of one that stands for somebody's own book at `/`, by which their own room there is named and what they use up is counted: the one
        they are in, or, once they are in a club, the one that stayed behind. None for somebody of a club who has never opened `/`."""
        her = self.person(person)
        club = self.club(her.club)
        return club if club.alone else self.club(her.home) if her.home else None

    def whose_book(self, club):
        """Whoever has this club of one for their own book, wherever their row is now."""
        return self.one("SELECT * FROM people WHERE club = ? OR home = ?", club, club)

    def make_home(self, person, now):
        """For somebody who came into a club first and opens `/` now."""
        self.db.execute("UPDATE people SET home = ? WHERE id = ?", (self._add_club_of_one(now), person))

    def set_own_road(self, person, own):
        """Their newest page came to `/`, or to the club's address. On the other road than before they stand at the door; what was asked until now is another
        pause's, and being in the middle of the book is of one road."""
        self.db.execute(
            "UPDATE people SET own_road = ?, place = 'door', stop = stop + 1, in_book = 0 WHERE id = ? AND own_road <> ?", (own, person, own)
        )

    def move_to_club(self, person, club, name, figure, inviter=False):
        """Somebody who has read alone comes into a club: the ROW goes there, and with it their place, their furthest line, what they asked, their cards and the
        secret of their browser. The club of one stays behind, without anybody in it."""
        self.db.execute(
            "UPDATE people SET home = club, club = ?, name = ?, colour = ?, inviter = ?, been = 1, own_road = 0, place = 'door', stop = stop + 1,"
            " in_book = 0 WHERE id = ?",
            (club, name, figure, inviter, person),
        )

    def _add_club_of_one(self, now):
        return self.db.execute(
            "INSERT INTO clubs (link, name, inviter_key_hash, made_at, alone) VALUES (?, '', ?, ?, 1)",
            (secrets.token_urlsafe(32), _hash(secrets.token_urlsafe(32)), now),
        ).lastrowid

    def asked_aloud_since(self, moment):
        """Those who have a book of their own and have asked aloud since then, or ask now: only they can have a call of their own open."""
        sql = (
            "SELECT people.id FROM people JOIN clubs ON clubs.id = people.club WHERE (alone = 1 OR home IS NOT NULL) AND (place = 'asking'"
            " OR people.id IN (SELECT person FROM asks WHERE typed IS NULL AND pressed_at >= ?))"
        )
        return [row[0] for row in self.db.execute(sql, (moment,))]

    # The open evenings (evenings.py). Each is written inside a change that somebody else has begun

    def evenings(self):
        return self.all("SELECT * FROM clubs WHERE kind = 'evening' ORDER BY id")

    def add_evening(self, her, language, first, furthest, page, count_ends, now):
        """An evening for her, whose own row is `her`: a row of hers for this visit, in the room, and the three whom the app plays. Gives (the evening,
        the visit's row). The book begins at `first`; the talk may go as far as `furthest`."""
        nobody_knows = _hash(secrets.token_urlsafe(32))
        club = self.db.execute(
            "INSERT INTO clubs (link, name, inviter_key_hash, made_at, kind, made_by) VALUES (?, '', ?, ?, 'evening', ?)",
            (secrets.token_urlsafe(32), nobody_knows, now, her),
        ).lastrowid
        visitor = self.db.execute(
            "INSERT INTO people (club, inviter, language, colour, been, place, line, furthest, in_book, way, page)"
            " VALUES (?, 1, ?, 0, 1, 'room', ?, ?, 1, 'ear', ?)",
            (club, language, first, furthest, page),
        ).lastrowid
        for played, name in enumerate(PLAYED, 1):
            self.db.execute(
                "INSERT INTO people (club, name, language, colour, line, furthest, played) VALUES (?, ?, ?, ?, ?, ?, ?)",
                (club, name, language, played, first, furthest, played),
            )
        self.set_count(club, visitor, count_ends)
        return club, visitor

    def end_evening(self, club, now):
        """Over for good; says whether it was not over before."""
        return self.db.execute("UPDATE clubs SET over_at = ? WHERE id = ? AND over_at IS NULL", (now, club)).rowcount == 1

    def forget_evening(self, club):
        """All of it but what was said there, which is the worker's to delete, before this (`worker/handover.py`)."""
        self.set_count(club, None, None)
        talks = "SELECT id FROM discussions WHERE club = ?"
        for table in ("invitations", "attendances"):
            self.db.execute(f"DELETE FROM {table} WHERE discussion IN ({talks})", (club,))
        self.db.execute("DELETE FROM discussions WHERE club = ?", (club,))
        self.db.execute("DELETE FROM seen WHERE person IN (SELECT id FROM people WHERE club = ?)", (club,))
        self.db.execute("DELETE FROM minutes WHERE club = ?", (club,))
        self.db.execute("DELETE FROM people WHERE club = ?", (club,))
        self.db.execute("DELETE FROM clubs WHERE id = ?", (club,))

    # A club that is started on the page, and its door (door_moves.py). Each is written inside a change that somebody else has begun

    def start_club(self, name, kind, hour, now):
        """A club without anybody in it yet. Gives (its number, its link). Its inviter has no address of their own: their browser knows them."""
        link, nobody_knows = secrets.token_urlsafe(32), _hash(secrets.token_urlsafe(32))
        club = self.db.execute(
            "INSERT INTO clubs (link, name, hour, inviter_key_hash, made_at, kind) VALUES (?, ?, ?, ?, ?, ?)", (link, name, hour, nobody_knows, now, kind)
        ).lastrowid
        return club, link

    def set_made_by(self, club, person):
        self.db.execute("UPDATE clubs SET made_by = ? WHERE id = ?", (person, club))

    def started_by(self, person):
        return self.all("SELECT * FROM clubs WHERE made_by = ? AND kind <> 'evening'", person)

    def add_at_door(self, club, name, figure, first, *, inviter=False, named=False):
        """Somebody new, who has not begun. `named`: a name that waits for whoever it was given to."""
        return self.db.execute(
            "INSERT INTO people (club, inviter, name, colour, line, furthest, named) VALUES (?, ?, ?, ?, ?, ?, ?)",
            (club, inviter, name, figure, first, first - 1, named),
        ).lastrowid

    def set_named(self, person):
        self.db.execute("UPDATE people SET named = 1 WHERE id = ?", (person,))

    def held(self, club):
        """The numbers of those of the club whom a browser proves to be."""
        return {row[0] for row in self.db.execute("SELECT person FROM browsers JOIN people ON people.id = person WHERE club = ?", (club,))}

    def drop_name(self, person, now):
        """The row that waited, when whoever takes its name has brought their own. Nobody has ever come in under it: it goes. If somebody has, and the name was freed
        (`free_name`), it has a history: their place, their cards and what was said in a talk. Then the row stands apart from now on, in a club of one that no browser opens."""
        if self.person(person).been:
            self.db.execute("UPDATE people SET club = ?, inviter = 1, named = 0 WHERE id = ?", (self._add_club_of_one(now), person))
        else:
            self.db.execute("DELETE FROM people WHERE id = ?", (person,))

    def add_address_club(self, day, mark):
        self._add_to_address(day, mark, "clubs", 1)

    def clubs_from(self, day, mark):
        """How many clubs were started from there this day."""
        row = self.one("SELECT clubs FROM addresses WHERE day = ? AND mark = ?", day, mark)
        return row.clubs if row else 0

    # The club's page (club_page.py)

    def set_hour(self, club, hour):
        self.db.execute("UPDATE clubs SET hour = ? WHERE id = ?", (hour, club))

    def forget_cards_of_what_they_asked(self, person):
        """Those of the night stay."""
        self.db.execute("DELETE FROM my_cards WHERE person = ? AND question IS NOT NULL", (person,))

    def free_name(self, person):
        """No browser has it any more, and it waits at the door. Their place, how far they have come, their figure and the night's cards stay. Inside a change, and
        after what they asked has been deleted (`worker/notebook.py`), for that hangs on the presses. `been`: the row is never taken for a name
        that nobody has had."""
        self.db.execute("DELETE FROM asks WHERE person = ?", (person,))
        self.db.execute("DELETE FROM browsers WHERE person = ?", (person,))
        self.db.execute("UPDATE seen SET heard_at = NULL, mark = NULL WHERE person = ?", (person,))
        self.db.execute(
            "UPDATE people SET named = 1, been = 1, page = NULL, place = 'door', stop = stop + 1, in_book = 0, own_road = 0 WHERE id = ?", (person,)
        )

    # Addresses, by the mark that is made of each for one day

    def day_key(self, day):
        """The random key of this day, or None if it has none yet."""
        row = self.one("SELECT key FROM day_key WHERE day = ?", day)
        return row and row.key

    def begin_day(self, day, key):
        """A new key; those of every other day are thrown away, with all that was counted and marked by them."""
        self.db.execute("DELETE FROM day_key")
        self.db.execute("DELETE FROM addresses")
        self.db.execute("UPDATE seen SET mark = NULL WHERE mark IS NOT NULL")
        self.db.execute("INSERT INTO day_key (day, key) VALUES (?, ?)", (day, key))

    def set_mark(self, person, mark):
        """After `set_seen`: the mark of the address their newest page came from."""
        self.db.execute("UPDATE seen SET mark = ? WHERE person = ?", (mark, person))

    def mark_of(self, person):
        row = self.one("SELECT mark FROM seen WHERE person = ?", person)
        return row and row.mark

    def add_new_person(self, day, mark):
        self._add_to_address(day, mark, "people", 1)

    def add_address_minutes(self, day, mark, minutes):
        self._add_to_address(day, mark, "minutes", minutes)

    def add_address_evening(self, day, mark):
        self._add_to_address(day, mark, "evenings", 1)

    def _add_to_address(self, day, mark, column, more):
        self.db.execute(
            f"INSERT INTO addresses (day, mark, {column}) VALUES (?, ?, ?)"
            f" ON CONFLICT (day, mark) DO UPDATE SET {column} = {column} + excluded.{column}",
            (day, mark, more),
        )

    def from_address(self, day, mark):
        """(minutes, new people) that came from there this day."""
        row = self.one("SELECT minutes, people FROM addresses WHERE day = ? AND mark = ?", day, mark)
        return (row.minutes, row.people) if row else (0.0, 0)

    def evenings_from(self, day, mark):
        """How many open evenings were begun from there this day."""
        row = self.one("SELECT evenings FROM addresses WHERE day = ? AND mark = ?", day, mark)
        return row.evenings if row else 0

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

    def minutes_of_members(self, day, club):
        """What those of this club have used up this day over their own books."""
        sql = "SELECT total(used) FROM minutes WHERE day = ? AND club IN (SELECT home FROM people WHERE club = ?)"
        return self.db.execute(sql, (day, club)).fetchone()[0]

    def minutes_of_evenings(self, day):
        sql = "SELECT total(used) FROM minutes JOIN clubs ON clubs.id = minutes.club WHERE day = ? AND kind = 'evening'"
        return self.db.execute(sql, (day,)).fetchone()[0]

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

    def add_person(self, club, language, line, page, figure):
        return self.db.execute(
            "INSERT INTO people (club, language, line, furthest, page, colour) VALUES (?, ?, ?, ?, ?, ?)",
            (club, language, line, line - 1, page, figure),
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
        """The line being read to them; the furthest goes along."""
        self.set_numbers(person, line, line)

    def set_numbers(self, person, line, furthest):
        """Their place, and how far they have come: that never goes back, whatever is given here."""
        self.db.execute("UPDATE people SET line = ?, furthest = max(furthest, ?) WHERE id = ?", (line, furthest, person))

    def set_place_in_book(self, person, line):
        """Where the book goes on for them; how far they have come stays."""
        self.db.execute("UPDATE people SET line = ? WHERE id = ?", (line, person))

    def set_way(self, person, way):
        self.db.execute("UPDATE people SET way = ? WHERE id = ?", (way, person))

    def end_pause(self, person):
        self.db.execute("UPDATE people SET stop = stop + 1 WHERE id = ?", (person,))

    def set_begun(self, person):
        """The book is being read to them, at their line."""
        self.db.execute("UPDATE people SET in_book = 1, furthest = max(furthest, line) WHERE id = ?", (person,))

    def set_in_book(self, person, in_book):
        """Whether they are in the middle of the book, without a word on how far."""
        self.db.execute("UPDATE people SET in_book = ? WHERE id = ?", (in_book, person))

    def set_finished(self, person):
        self.db.execute("UPDATE people SET in_book = 0 WHERE id = ?", (person,))

    def set_place(self, person, place):
        """Leaving `reading` is a stop of the book, whatever the reason."""
        self.db.execute(
            "UPDATE people SET stop = stop + (place = 'reading' AND ? <> 'reading'), place = ? WHERE id = ?",
            (place, place, person),
        )

    # Presses on "Ask a question": that there was one, and at which line. Never what was said.

    def add_ask(self, person, now, typed=None):
        """A press, with the line, the language and the stop as they stand in the store at this moment. Who has their own book open is told
        what stands up to their furthest line. `typed`: the page's own number for a press that asks in writing."""
        self.db.execute(
            "INSERT INTO asks (number, person, stop, line, language, pressed_at, way, typed)"
            " SELECT ?, people.id, stop, CASE WHEN alone OR own_road THEN furthest ELSE line END, language, ?, coalesce(way, 'ear'), ?"
            " FROM people JOIN clubs ON clubs.id = people.club WHERE people.id = ?",
            (new_number(), now, typed, person),
        )

    def typed_ask(self, person, typed):
        return self.one("SELECT * FROM asks WHERE person = ? AND typed = ?", person, typed)

    def newest_ask(self, person):
        return self.one("SELECT * FROM asks WHERE person = ? ORDER BY id DESC LIMIT 1", person)


class _Row(dict):
    """A row as it was when it was read; its columns are read as `row.name`. Nobody changes one."""

    __getattr__ = dict.__getitem__

    @classmethod
    def of(cls, row):
        return None if row is None else cls(row)
