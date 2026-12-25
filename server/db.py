"""Opening the app's one SQLite file. The server and the worker each open it; both may be running at once."""

import secrets
import sqlite3
import time
from pathlib import Path

from book.sarvam import Plain

SCHEMA = Path(__file__).parent / "schema.sql"
VERSION = 1  # the shape that schema.sql describes; the file holds its own as `user_version`
OWNER_ONLY = 0o600  # it holds what people asked in private
NUMBERS = 2**48  # so many random ones; a page counts exactly up to 2**53
WAIT_FOR_THE_OTHER = 5.0  # seconds one process waits while the other writes
TRY_AGAIN = 0.02


def open_db(path):
    """The file at `path`, made with its tables if it is not there yet, and brought to today's shape if it is older. Each
    statement is its own transaction."""
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    Path(path).touch(mode=OWNER_ONLY)
    Path(path).chmod(OWNER_ONLY)  # one that was there already; SQLite gives its two files beside it the same mode
    db = sqlite3.connect(path, timeout=WAIT_FOR_THE_OTHER, isolation_level=None)
    db.row_factory = sqlite3.Row
    _write_ahead(db)
    if _version(db) != VERSION:
        _bring_up_to_date(db, path)
    db.execute("PRAGMA foreign_keys = ON")
    return db


def _write_ahead(db):
    """SQLite waits for the other program with every statement but this one, so here it is tried again."""
    until = time.monotonic() + WAIT_FOR_THE_OTHER
    while True:
        try:
            return db.execute("PRAGMA journal_mode = WAL")
        except sqlite3.OperationalError:
            if time.monotonic() > until:
                raise
            time.sleep(TRY_AGAIN)


def new_number():
    """What a press or a question is called outside of the store: nothing can be learnt from it, also not how many there are."""
    return secrets.randbelow(NUMBERS)


def _version(db):
    return db.execute("PRAGMA user_version").fetchone()[0]


def _bring_up_to_date(db, path):
    """All of it or nothing. Whoever comes second waits, and finds it done. The checks of references are off meanwhile (as they
    are in a new connection), for a table is built anew and put in the place of the old one."""
    db.execute("BEGIN IMMEDIATE")
    try:
        found = _version(db)
        if found > VERSION:
            raise Plain(f"{path} was made by a newer version of this app.")
        if found < VERSION:
            is_old = db.execute("SELECT 1 FROM sqlite_master WHERE name = 'people'").fetchone()
            if is_old:
                _people_of_version_0(db, path)
            for statement in _statements(SCHEMA.read_text(encoding="utf-8")):
                db.execute(statement)
            if is_old:
                _fill_people(db)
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


# From version 0: a person had five places, and nothing knew how far they had come.

PEOPLE_0 = "id, club, inviter, name, language, colour, been, place, line, stop, page"


def _people_of_version_0(db, path):
    columns = {row["name"] for row in db.execute("PRAGMA table_info(people)")}
    if not set(PEOPLE_0.split(", ")) <= columns:
        raise Plain(f"{path} was made by an early version of this app that is not read any more: begin a new one.")
    db.execute(f"CREATE TEMP TABLE people_0 AS SELECT {PEOPLE_0} FROM people")
    db.execute("DROP TABLE people")


def _fill_people(db):
    """Whoever has moved on from their club's first line, or has the book open, has begun it. Nobody's line is known to be the
    part's first but the lowest that anybody stands at."""
    first = "(SELECT min(line) FROM temp.people_0)"
    begun = f"(place IN ('reading', 'paused', 'asking') OR line > {first})"
    db.execute(
        f"INSERT INTO people ({PEOPLE_0}, furthest, in_book)"
        f" SELECT {PEOPLE_0}, CASE WHEN {begun} THEN line ELSE {first} - 1 END, {begun} FROM temp.people_0"
    )
    db.execute("DROP TABLE temp.people_0")
