"""Opening the app's one SQLite file. The server and the worker each open it; both may be running at once."""

import secrets
import sqlite3
import time
from pathlib import Path

from book.sarvam import Plain

SCHEMA = Path(__file__).parent / "schema.sql"
VERSION = 3  # of the tables in schema.sql; the file holds its own as `user_version`. Every change of a table needs a new one
OWNER_ONLY = 0o600  # it holds what people asked in private
BESIDE = ("-wal", "-shm")  # what SQLite keeps next to the file while it is open
NUMBERS = 2**48  # so many random ones; a page counts exactly up to 2**53
WAIT_FOR_THE_OTHER = 5.0  # seconds one process waits while the other writes


def open_db(path):
    """The file at `path`, made with its tables if it is not there yet, and brought to today's shape if it is older. Each
    statement is its own transaction. Raises Plain where it cannot be opened, or is of a version that is not read here."""
    try:
        return _open(path)
    except OSError as problem:
        raise Plain(f"The store {path} cannot be opened: {problem.strerror}.") from None
    except sqlite3.DatabaseError as problem:
        raise Plain(f"The store {path} cannot be opened: {problem}.") from None


def _open(path):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    Path(path).touch(mode=OWNER_ONLY)
    for found in (Path(path), *(Path(f"{path}{end}") for end in BESIDE)):
        if found.exists():
            found.chmod(OWNER_ONLY)  # one that was there already; those that SQLite makes itself take the mode of the store
    db = sqlite3.connect(path, timeout=WAIT_FOR_THE_OTHER, isolation_level=None)
    db.row_factory = sqlite3.Row
    _write_ahead(db)
    if _version(db) != VERSION:
        _bring_up_to_date(db, path)
    db.execute("PRAGMA foreign_keys = ON")
    return db


def _write_ahead(db):
    """One writes while others read. The change to it is refused at once while another has the file open, without the wait
    that everything else has; so it waits here."""
    end = time.monotonic() + WAIT_FOR_THE_OTHER
    while db.execute("PRAGMA journal_mode").fetchone()[0] != "wal":
        try:
            db.execute("PRAGMA journal_mode = WAL")
        except sqlite3.OperationalError:
            if time.monotonic() > end:
                raise
            time.sleep(0.02)


def new_number():
    """What a press or a question is called outside of the store: nothing can be learnt from it, also not how many there are."""
    return secrets.randbelow(NUMBERS)


def _of_another_version(path):
    return Plain(f"The store {path} was made by another version of this app. Move it away, or give another one with --db.")


def _version(db):
    return db.execute("PRAGMA user_version").fetchone()[0]


def _bring_up_to_date(db, path):
    """All of it or nothing. Whoever comes second waits, and finds it done. The checks of references are off meanwhile (as they
    are in a new connection), for a table is built anew and put in the place of the old one."""
    db.execute("BEGIN IMMEDIATE")
    try:
        found = _version(db)
        if found > VERSION:
            raise _of_another_version(path)
        if found < VERSION:
            is_old = db.execute("SELECT 1 FROM sqlite_master WHERE name = 'people'").fetchone()
            had_five_places = is_old and found < 2
            if had_five_places:
                _people_before(db, path)
            for statement in _statements(SCHEMA.read_text(encoding="utf-8")):
                db.execute(statement)
            if had_five_places:
                _fill_people(db)
            db.execute("INSERT OR IGNORE INTO seen (person, at) SELECT id, ? FROM people", (time.time(),))
            if db.execute("PRAGMA foreign_key_check").fetchone():
                raise Plain(f"{path} could not be brought to today's shape: nothing in it was changed.")
            db.execute(f"PRAGMA user_version = {VERSION}")
        db.execute("COMMIT")
    except BaseException:
        if db.in_transaction:
            db.execute("ROLLBACK")
        raise


def _statements(script):
    """`executescript` would end the transaction, so its statements are given one by one."""
    statement = ""
    for line in script.splitlines(keepends=True):
        statement += line
        if sqlite3.complete_statement(statement):
            yield statement
            statement = ""


# From versions 0 and 1: a person had five places, and nothing knew how far they had come.

PEOPLE_BEFORE = "id, club, inviter, name, language, colour, been, place, line, stop, page"


def _people_before(db, path):
    columns = {row["name"] for row in db.execute("PRAGMA table_info(people)")}
    if not set(PEOPLE_BEFORE.split(", ")) <= columns:
        raise _of_another_version(path)
    db.execute(f"CREATE TEMP TABLE people_before AS SELECT {PEOPLE_BEFORE} FROM people")
    db.execute("DROP TABLE people")


def _fill_people(db):
    """Whoever has moved on from their club's first line, or has the book open, has begun it. Nobody's line is known to be the
    part's first but the lowest that anybody stands at."""
    first = "(SELECT min(line) FROM temp.people_before)"
    begun = f"(place IN ('reading', 'paused', 'asking') OR line > {first})"
    db.execute(
        f"INSERT INTO people ({PEOPLE_BEFORE}, furthest, in_book)"
        f" SELECT {PEOPLE_BEFORE}, CASE WHEN {begun} THEN line ELSE {first} - 1 END, {begun} FROM temp.people_before"
    )
    db.execute("DROP TABLE temp.people_before")
