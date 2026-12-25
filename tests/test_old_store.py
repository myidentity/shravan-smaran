"""A store that was made before the discussions and the cards opens whole, or stays as it was."""

import re
import sqlite3
import threading
import time
from pathlib import Path

import pytest

from book.sarvam import Plain
from server import db as database
from server.db import VERSION, open_db

OLD = Path(__file__).with_name("schema_0.sql")
PEOPLE = [  # id, club, inviter, name, language, colour, been, place, line, stop, page
    (1, 1, 1, "Sunanda", "en", 0, 1, "reading", 9, 2, "a"),
    (2, 1, 0, "ರವಿ", "kn", 1, 1, "room", 4, 0, "b"),
    (3, 1, 0, "", None, 2, 0, "door", 4, 0, None),
    (4, 1, 0, "Asha", "en", 3, 1, "door", 7, 5, "c"),
    (5, 1, 0, "Bina", "kn", 4, 1, "paused", 4, 1, "d"),
]


@pytest.fixture(params=[0, 1])
def old(tmp_path, request):
    """A store of a shape before, with everything in it that such a one could hold. From version 1 on it counts minutes."""
    path = tmp_path / "club.db"
    db = sqlite3.connect(path)
    db.executescript(OLD.read_text(encoding="utf-8"))
    db.execute("INSERT INTO clubs VALUES (1, 'a-link', 'The well readers', NULL, 'a-hash', 1, 17.5, 3.0)")
    db.executemany(f"INSERT INTO people ({database.PEOPLE_BEFORE}) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)", PEOPLE)
    db.execute("INSERT INTO browsers VALUES ('another-hash', 2)")
    db.execute("INSERT INTO asks VALUES (1, 77, 1, 2, 9, 'en', 5.0)")
    db.execute("INSERT INTO questions VALUES (1, 88, 1, 1, 'Who?', 6.0, 'answer', 'His mother.', 7.0)")
    if request.param == 1:
        db.execute("CREATE TABLE minutes (day TEXT NOT NULL, club INTEGER NOT NULL REFERENCES clubs (id), used REAL NOT NULL, PRIMARY KEY (day, club))")
        db.execute("INSERT INTO minutes VALUES ('2026-12-25', 1, 12.5)")
        db.execute("PRAGMA user_version = 1")
    db.commit()
    db.close()
    return path


def everything(db):
    names = [row[0] for row in db.execute("SELECT name FROM sqlite_master WHERE type = 'table' AND name NOT LIKE 'sqlite_%' ORDER BY name")]
    return {name: [tuple(row) for row in db.execute(f"SELECT * FROM {name} ORDER BY 1")] for name in names}


def test_an_old_store_opens_with_all_that_was_in_it(old):
    db = open_db(old)
    assert [tuple(row) for row in db.execute(f"SELECT {database.PEOPLE_BEFORE} FROM people ORDER BY id")] == PEOPLE
    held = everything(db)
    assert held["clubs"][0][:4] == (1, "a-link", "The well readers", None) and held["browsers"] == [("another-hash", 2)]
    assert held["asks"] == [(1, 77, 1, 2, 9, "en", 5.0)] and held["questions"][0][:5] == (1, 88, 1, 1, "Who?")
    assert held["minutes"] == ([("2026-12-25", 1, 12.5)] if "minutes" in held and held["minutes"] else [])
    assert db.execute("PRAGMA user_version").fetchone()[0] == VERSION


def test_who_has_begun_keeps_the_line_as_the_furthest_and_who_has_not_stands_before_the_first(old):
    rows = open_db(old).execute("SELECT id, furthest, in_book FROM people ORDER BY id").fetchall()
    assert [tuple(row) for row in rows] == [(1, 9, 1), (2, 3, 0), (3, 3, 0), (4, 7, 1), (5, 4, 1)]


def test_the_sixth_place_can_be_stood_at_and_a_seventh_cannot(old):
    db = open_db(old)
    db.execute("UPDATE people SET place = 'ended' WHERE id = 1")
    with pytest.raises(sqlite3.IntegrityError):
        db.execute("UPDATE people SET place = 'elsewhere' WHERE id = 1")
    with pytest.raises(sqlite3.IntegrityError):  # the other tables still point at the people
        db.execute("INSERT INTO browsers VALUES ('x', 99)")


def test_a_new_store_has_the_same_tables_as_an_old_one_that_was_opened(old, tmp_path):
    def shape(db):
        rows = db.execute("SELECT name, sql FROM sqlite_master WHERE sql IS NOT NULL")
        return {name: re.sub(r"\s+", "", re.sub(r"--.*", "", sql)) for name, sql in rows}

    assert shape(open_db(old)) == shape(open_db(tmp_path / "new.db"))


def test_two_that_open_it_at_once_find_it_whole(old):
    found, start = [], threading.Barrier(6)

    def open_it():
        start.wait()
        db = open_db(old)
        found.append(everything(db))
        db.close()

    threads = [threading.Thread(target=open_it) for _ in range(6)]
    [thread.start() for thread in threads], [thread.join() for thread in threads]
    assert len(found) == 6 and all(one == found[0] for one in found) and len(found[0]["people"]) == 5


@pytest.mark.parametrize("where", ["_people_before", "_fill_people", "_statements"])
def test_what_fails_half_way_leaves_it_as_it_was(old, monkeypatch, where):
    with sqlite3.connect(old) as db:
        before, version = everything(db), db.execute("PRAGMA user_version").fetchone()[0]

    real = getattr(database, where)

    def breaks(*given):
        result = real(*given)
        if where == "_statements":
            yield next(result)
        raise RuntimeError("the light went out")

    def breaks_at_once(*given):
        real(*given)
        raise RuntimeError("the light went out")

    monkeypatch.setattr(database, where, breaks if where == "_statements" else breaks_at_once)
    with pytest.raises(RuntimeError):
        open_db(old)
    with sqlite3.connect(old) as db:
        assert everything(db) == before and db.execute("PRAGMA user_version").fetchone()[0] == version
    monkeypatch.undo()
    assert len(everything(open_db(old))["people"]) == 5


def test_a_store_of_another_time_is_refused_in_a_sentence(tmp_path):
    newer = open_db(tmp_path / "newer.db")
    newer.execute(f"PRAGMA user_version = {VERSION + 1}")
    newer.close()
    with pytest.raises(Plain, match="another version"):
        open_db(tmp_path / "newer.db")
    with sqlite3.connect(tmp_path / "early.db") as early:
        early.execute("CREATE TABLE people (id INTEGER PRIMARY KEY, name TEXT)")
    with pytest.raises(Plain, match="another version"):
        open_db(tmp_path / "early.db")


def test_a_store_of_the_version_before_keeps_everything_and_nobody_in_it_has_been_away(tmp_path):
    path = tmp_path / "club.db"
    db = open_db(path)
    db.execute("DROP TABLE seen")
    db.execute("INSERT INTO clubs VALUES (1, 'a-link', 'The well readers', NULL, 'a-hash', NULL, NULL, 3.0)")
    db.execute("INSERT INTO people (id, club, colour, line, furthest, in_book, place) VALUES (1, 1, 0, 9, 12, 1, 'ended')")
    db.execute("PRAGMA user_version = 2")
    db.close()
    began = time.time()
    db = open_db(path)
    assert tuple(db.execute("SELECT line, furthest, in_book, place FROM people").fetchone()) == (9, 12, 1, "ended")
    ((person, at, heard_at),) = db.execute("SELECT person, at, heard_at FROM seen").fetchall()
    assert person == 1 and at >= began and heard_at is None
    assert db.execute("PRAGMA user_version").fetchone()[0] == VERSION
