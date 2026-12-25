"""Opening the app's one SQLite file. The server and the worker each open it; both may be running at once."""

import secrets
import sqlite3
from pathlib import Path

from book.sarvam import Plain

SCHEMA = Path(__file__).parent / "schema.sql"
OWNER_ONLY = 0o600  # it holds what people asked in private
VERSION = 1  # of the tables in schema.sql; the file holds its own as `user_version`. Every change of a table needs a new one
NUMBERS = 2**48  # so many random ones; a page counts exactly up to 2**53
WAIT_FOR_THE_OTHER = 5.0  # seconds one process waits while the other writes


def open_db(path):
    """The file at `path`, made with its tables if it is not there yet. Each statement is its own transaction. Raises Plain where
    it cannot be opened, or was made by another version of the app."""
    try:
        return _open(path)
    except OSError as problem:
        raise Plain(f"The store {path} cannot be opened: {problem.strerror}.") from None
    except sqlite3.DatabaseError as problem:
        raise Plain(f"The store {path} cannot be opened: {problem}.") from None


def _open(path):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    Path(path).touch(mode=OWNER_ONLY)
    Path(path).chmod(OWNER_ONLY)  # one that was there already; SQLite gives its two files beside it the same mode
    db = sqlite3.connect(path, timeout=WAIT_FOR_THE_OTHER, isolation_level=None)
    db.row_factory = sqlite3.Row
    _must_be_of_this_version(db, path)
    db.execute("PRAGMA journal_mode = WAL")
    db.execute("PRAGMA foreign_keys = ON")
    db.executescript(SCHEMA.read_text(encoding="utf-8"))
    db.execute(f"PRAGMA user_version = {VERSION}")
    return db


def _must_be_of_this_version(db, path):
    """An empty file has no version yet. A store of another one would open, and fail at the first person who comes in."""
    is_new = db.execute("SELECT 1 FROM sqlite_master LIMIT 1").fetchone() is None
    if not is_new and db.execute("PRAGMA user_version").fetchone()[0] != VERSION:
        db.close()
        raise Plain(f"The store {path} was made by another version of this app. Move it away, or give another one with --db.")


def new_number():
    """What a press or a question is called outside of the store: nothing can be learnt from it, also not how many there are."""
    return secrets.randbelow(NUMBERS)
