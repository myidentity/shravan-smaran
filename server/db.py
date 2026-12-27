"""Opening the app's one SQLite file. The server and the worker each open it; both may be running at once."""

import secrets
import sqlite3
import time
from contextlib import suppress
from pathlib import Path

from book.sarvam import Plain
from server.bring_over import STEPS, bring_over

SCHEMA = Path(__file__).parent / "schema.sql"
OWNER_ONLY = 0o600  # it holds what people asked in private
VERSION = 9  # of the tables in schema.sql; the file holds its own as `user_version`. Every change of a table needs a new one
BESIDE = ("-wal", "-shm")  # what SQLite keeps next to the file while it is open
NUMBERS = 2**48  # so many random ones; a page counts exactly up to 2**53
WAIT_FOR_THE_OTHER = 5.0  # seconds one process waits while the other writes


def open_db(path, may_bring_over=False):
    """The file at `path`, made with its tables if it is not there yet. Each statement is its own transaction. Raises Plain where
    it cannot be opened, or was made by another version of the app. `may_bring_over`: only the server says it; a store of an earlier
    version that `bring_over.py` knows becomes one of this version then."""
    try:
        return _open(path, may_bring_over)
    except OSError as problem:
        raise Plain(f"The store {path} cannot be opened: {problem.strerror}.") from None
    except sqlite3.DatabaseError as problem:
        raise Plain(f"The store {path} cannot be opened: {problem}.") from None


def _open(path, may_bring_over):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    Path(path).touch(mode=OWNER_ONLY)
    Path(path).chmod(OWNER_ONLY)  # one that was there already
    for end in BESIDE:  # those that SQLite makes itself take the mode of the store
        with suppress(FileNotFoundError):  # there are none, or another program has just closed the store and taken them away
            Path(f"{path}{end}").chmod(OWNER_ONLY)
    db = sqlite3.connect(path, timeout=WAIT_FOR_THE_OTHER, isolation_level=None)
    db.row_factory = sqlite3.Row
    _write_ahead(db)
    if _version(db) in STEPS and may_bring_over:
        bring_over(db, path)
    if _version(db) != VERSION:
        _make_tables(db, path)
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


def _version(db):
    return db.execute("PRAGMA user_version").fetchone()[0]


def _make_tables(db, path):
    """All of them or none. Whoever comes second waits, and finds them there. A store of another version would open, and fail at
    the first person who comes in, so it is refused."""
    db.execute("BEGIN IMMEDIATE")
    try:
        if _version(db) != VERSION:
            if _version(db) in STEPS:
                raise Plain(f"The store {path} is of an earlier version of this app. Start the server first: it brings it over.")
            if db.execute("SELECT 1 FROM sqlite_master LIMIT 1").fetchone():
                raise Plain(f"The store {path} was made by another version of this app. Move it away, or give another one with --db.")
            for statement in _statements(SCHEMA.read_text(encoding="utf-8")):
                db.execute(statement)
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


def new_number():
    """What a press or a question is called outside of the store: nothing can be learnt from it, also not how many there are."""
    return secrets.randbelow(NUMBERS)
