"""A store of an earlier version is brought over in place: people keep their place, their cards and their club.

Only the server does it, before it looks at anything. A whole copy is written beside the store first, and stays. Then the steps come, from each version to the
next, all in one change: all of them or none, so that a program which is stopped half way leaves a store of the old version behind, and the next start begins anew.
"""

import hashlib
import os
import sqlite3
from pathlib import Path

from book.sarvam import Plain

OWNER_ONLY = 0o600

# A column can only be added at the end of its table, empty or with a default. schema.sql has the same ones, and says what each is.
FROM_5_TO_6 = (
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
FROM_6_TO_7 = (
    "ALTER TABLE clubs ADD COLUMN writes INTEGER NOT NULL DEFAULT 0",
    "ALTER TABLE clubs ADD COLUMN empty_at REAL",
    """CREATE TABLE letters (
      id INTEGER PRIMARY KEY,
      number INTEGER NOT NULL UNIQUE,
      club INTEGER NOT NULL REFERENCES clubs (id),
      night INTEGER NOT NULL DEFAULT 1,
      person INTEGER REFERENCES people (id),
      name TEXT NOT NULL,
      figure INTEGER NOT NULL,
      language TEXT NOT NULL,
      words TEXT NOT NULL,
      typed INTEGER NOT NULL,
      sent_at REAL NOT NULL,
      back_at REAL,
      UNIQUE (person, typed)
    )""",
    """CREATE TABLE letter_words (
      letter INTEGER NOT NULL REFERENCES letters (id),
      language TEXT NOT NULL,
      words TEXT,
      tries INTEGER NOT NULL DEFAULT 0,
      tried_at REAL,
      put_at REAL,
      UNIQUE (letter, language)
    )""",
    """CREATE TABLE letters_seen (
      person INTEGER NOT NULL REFERENCES people (id),
      club INTEGER NOT NULL REFERENCES clubs (id),
      letter INTEGER NOT NULL,
      UNIQUE (person, club)
    )""",
)
FROM_7_TO_8 = (
    "ALTER TABLE people ADD COLUMN book INTEGER NOT NULL DEFAULT 1",
    """CREATE TABLE places (
      person INTEGER NOT NULL REFERENCES people (id),
      book INTEGER NOT NULL,
      line INTEGER NOT NULL,
      furthest INTEGER NOT NULL,
      in_book INTEGER NOT NULL DEFAULT 0,
      UNIQUE (person, book)
    )""",
)
# Every club that stands was started among people who know each other, and so none of them can ever be found by anybody (`server/doors.py`).
FROM_8_TO_9 = (
    "ALTER TABLE clubs ADD COLUMN door TEXT NOT NULL DEFAULT 'invited' CHECK (door IN ('invited', 'open', 'off', 'shut', 'ours'))",
    "ALTER TABLE clubs ADD COLUMN about TEXT",
    "ALTER TABLE clubs ADD COLUMN language TEXT",
)
STEPS = {5: FROM_5_TO_6, 6: FROM_6_TO_7, 7: FROM_7_TO_8, 8: FROM_8_TO_9}  # by the version that each begins with, in their order. A new one goes to the end, and no old one is changed


def copy_of(path, version, nth=1):
    """What a copy of a store of this version is called: `entry.db.version-6`, and where that name is taken `entry.db.version-6.2`, `.3` and so on."""
    return Path(f"{path}.version-{version}{'' if nth == 1 else f'.{nth}'}")


def bring_over(db, path):
    """`db`: the open store, of a version in STEPS. The writer's lock is held from before the copy until the change is whole, so that nothing which another
    program writes is missing in the copy."""
    db.execute("BEGIN IMMEDIATE")
    try:
        found = db.execute("PRAGMA user_version").fetchone()[0]
        if found in STEPS:  # else another start was first
            _write_copy(path, found)
            for version in range(found, max(STEPS) + 1):
                for statement in STEPS[version]:
                    db.execute(statement)
                db.execute(f"PRAGMA user_version = {version + 1}")
        db.execute("COMMIT")
    except BaseException:
        if db.in_transaction:
            db.execute("ROLLBACK")
        raise


def _write_copy(path, version):
    """By SQLite's own backup, which holds what still stands in the file beside the store. Under another name until it is whole."""
    part = Path(f"{copy_of(path, version)}.part")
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
    _keep(part, path, version)


def _keep(part, path, version):
    """Under the first name that is free; none is ever written over. One that is there already and holds the very same, byte for byte, is this copy: a start that
    failed has left it, and without this a program that is started again and again would fill the disk. Every other one is older than the store's last
    change, or of another version, or no store at all."""
    nth = 1
    while (whole := copy_of(path, version, nth)).exists():
        if whole.is_file() and _sum(whole) == _sum(part):
            part.unlink()
            return
        nth += 1
    os.replace(part, whole)


def _sum(path):
    with open(path, "rb") as file:
        return hashlib.file_digest(file, "sha256").digest()
