"""Opening the app's one SQLite file. The server and the worker each open it; both may be running at once."""

import sqlite3
from pathlib import Path

SCHEMA = Path(__file__).parent / "schema.sql"
WAIT_FOR_THE_OTHER = 5.0  # seconds one process waits while the other writes


def open_db(path):
    """The file at `path`, made with its tables if it is not there yet. Each statement is its own transaction."""
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(path, timeout=WAIT_FOR_THE_OTHER, isolation_level=None)
    db.row_factory = sqlite3.Row
    db.execute("PRAGMA journal_mode = WAL")
    db.execute("PRAGMA foreign_keys = ON")
    db.executescript(SCHEMA.read_text(encoding="utf-8"))
    return db
