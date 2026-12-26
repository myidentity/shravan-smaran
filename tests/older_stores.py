"""Stores of earlier versions, each written by the code of its time with made-up people: `store_5.sql`, `store_6.sql` and `store_7.sql`. And how a test looks at a store as a file."""

import re
import sqlite3
from pathlib import Path

DUMPS = {version: Path(__file__).with_name(f"store_{version}.sql").read_text(encoding="utf-8") for version in (5, 6, 7)}


class Older:
    """A store of this version at `path`."""

    def __init__(self, folder, version):
        self.path, self.version = folder / "club.db", version
        self.secrets = dict(re.findall(r"^-- (.+): person (?:\d+|None): (\S+)$", DUMPS[version], re.MULTILINE))
        lay(self.path, version)

    def beside(self):
        """The names of the copies, as they stand in the folder."""
        return sorted(found.name for found in self.path.parent.iterdir() if ".version-" in found.name)


def lay(path, version):
    db = sqlite3.connect(path)
    db.executescript(DUMPS[version])
    db.close()


def everything(path):
    """{table: its rows, each {column: value}}."""
    db = sqlite3.connect(path)
    db.row_factory = sqlite3.Row
    tables = [row[0] for row in db.execute("SELECT name FROM sqlite_master WHERE type = 'table'")]
    found = {table: [dict(row) for row in db.execute(f"SELECT * FROM {table} ORDER BY rowid")] for table in tables}
    db.close()
    return found


def version(path):
    db = sqlite3.connect(path)
    found = db.execute("PRAGMA user_version").fetchone()[0]
    db.close()
    return found


def read_on(path, line, person=1):
    """The older version runs on for a while, and somebody comes to another line."""
    db = sqlite3.connect(path)
    db.execute("UPDATE people SET line = ? WHERE id = ?", (line, person))
    db.commit()
    db.close()


def line_in(path, person=1):
    return everything(path)["people"][person - 1]["line"]
