"""A store of the version before this one is brought over in place: people keep their place, their cards and their club.

Only the server does it, before it looks at anything. A whole copy is written beside the store first, and stays. Then the new columns come in one change:
all of them or none, so that a program which is stopped half way leaves a store of the old version behind, and the next start begins anew.
"""

import os
import sqlite3
from pathlib import Path

from book.sarvam import Plain

OWNER_ONLY = 0o600
FROM, TO = 5, 6

# A column can only be added at the end of its table, empty or with a default. schema.sql has the same ones, and says what each is.
STATEMENTS = (
    "ALTER TABLE clubs ADD COLUMN kind TEXT NOT NULL DEFAULT 'together' CHECK (kind IN ('together', 'apart', 'evening'))",
    "ALTER TABLE clubs ADD COLUMN made_by INTEGER REFERENCES people (id)",
    "ALTER TABLE clubs ADD COLUMN turn INTEGER NOT NULL DEFAULT 0",
    "ALTER TABLE clubs ADD COLUMN over_at REAL",
    "ALTER TABLE people ADD COLUMN named INTEGER NOT NULL DEFAULT 0",
    "ALTER TABLE people ADD COLUMN played INTEGER NOT NULL DEFAULT 0",
    "ALTER TABLE people ADD COLUMN own_road INTEGER NOT NULL DEFAULT 0",
    "ALTER TABLE people ADD COLUMN home INTEGER REFERENCES clubs (id)",
    "ALTER TABLE addresses ADD COLUMN evenings INTEGER NOT NULL DEFAULT 0",
    "ALTER TABLE addresses ADD COLUMN clubs INTEGER NOT NULL DEFAULT 0",
    # Whoever reads alone was not marked as being in the middle of the book. They are, if they have begun; but whoever has the night's cards has finished it,
    # unless their place has gone back by ear since, which only "From the beginning" does.
    """UPDATE people SET in_book = 1 WHERE club IN (SELECT id FROM clubs WHERE alone = 1) AND furthest >= line
       AND (NOT EXISTS (SELECT 1 FROM my_cards WHERE person = people.id AND card IS NOT NULL) OR (way = 'ear' AND line < furthest))""",
)


def copy_of(path):
    """Where the copy lies that was written before the change."""
    return Path(f"{path}.version-{FROM}")


def bring_over(db, path):
    """`db`: the open store, of version FROM. The writer's lock is held from before the copy until the change is whole, so that nothing which another
    program writes is missing in the copy."""
    db.execute("BEGIN IMMEDIATE")
    try:
        if db.execute("PRAGMA user_version").fetchone()[0] == FROM:  # else another start was first
            _write_copy(path)
            for statement in STATEMENTS:
                db.execute(statement)
            db.execute(f"PRAGMA user_version = {TO}")
        db.execute("COMMIT")
    except BaseException:
        if db.in_transaction:
            db.execute("ROLLBACK")
        raise


def _write_copy(path):
    """By SQLite's own backup, which holds what still stands in the file beside the store. Under another name until it is whole; a whole one that is
    there is kept, for it is the older."""
    whole = copy_of(path)
    if whole.exists():
        return
    part = Path(f"{whole}.part")
    part.unlink(missing_ok=True)
    part.touch(mode=OWNER_ONLY)
    source, copy = sqlite3.connect(path), sqlite3.connect(part)
    try:
        source.backup(copy)
        if copy.execute("PRAGMA integrity_check").fetchone()[0] != "ok":
            raise Plain(f"The copy of the store {path} is not whole, so nothing was changed.")
    finally:
        copy.close()
        source.close()
    os.replace(part, whole)
