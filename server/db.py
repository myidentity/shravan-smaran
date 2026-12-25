"""Opening the app's one SQLite file. The server and the worker each open it; both may be running at once."""

import secrets
import sqlite3
from pathlib import Path

SCHEMA = Path(__file__).parent / "schema.sql"
OWNER_ONLY = 0o600  # it holds what people asked in private
NUMBERS = 2**48  # so many random ones; a page counts exactly up to 2**53
WAIT_FOR_THE_OTHER = 5.0  # seconds one process waits while the other writes


def open_db(path):
    """The file at `path`, made with its tables if it is not there yet. Each statement is its own transaction."""
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    Path(path).touch(mode=OWNER_ONLY)
    Path(path).chmod(OWNER_ONLY)  # one that was there already; SQLite gives its two files beside it the same mode
    db = sqlite3.connect(path, timeout=WAIT_FOR_THE_OTHER, isolation_level=None)
    db.row_factory = sqlite3.Row
    db.execute("PRAGMA journal_mode = WAL")
    db.execute("PRAGMA foreign_keys = ON")
    db.executescript(SCHEMA.read_text(encoding="utf-8"))
    return db


def new_number():
    """What a press or a question is called outside of the store: nothing can be learnt from it, also not how many there are."""
    return secrets.randbelow(NUMBERS)
