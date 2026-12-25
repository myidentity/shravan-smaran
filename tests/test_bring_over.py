"""A store of version 5 becomes one of version 6 in place, and nobody loses anything. `store_5.sql` was written by the code of that version."""

import re
import sqlite3
import stat
import threading
from pathlib import Path

import pytest

from book.reading import Night
from book.sarvam import Plain
from server import bring_over as over
from server.bring_over import copy_of
from server.db import VERSION, open_db
from server.smaran.cards import Cards
from server.store import Store
from tests.server_cards import FRIDAY, AskedAgain
from tests.server_club import Clock
from worker.smaran.own import Own

STORE_5 = Path(__file__).with_name("store_5.sql").read_text(encoding="utf-8")
SECRETS = dict(re.findall(r"^-- (.+): person (?:\d+|None): (\S+)$", STORE_5, re.MULTILINE))
MID, DONE, INVITER, VASANT, KAMALA = 1, 2, 3, 4, 5  # the people in it
SATURDAY = FRIDAY + 24 * 60 * 60


@pytest.fixture
def path(tmp_path):
    db = sqlite3.connect(tmp_path / "club.db")
    db.executescript(STORE_5)
    db.close()
    return tmp_path / "club.db"


@pytest.fixture
def store(path):
    open_db(path, may_bring_over=True).close()
    opened = Store(path)
    yield opened
    opened.close()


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


def test_every_row_is_there_and_every_old_column_says_what_it_said(path):
    before = everything(path)
    assert len(before["people"]) == 5 and len(before["my_cards"]) == 4 and before["said"], "this store has something to lose"
    open_db(path, may_bring_over=True).close()
    after = everything(path)
    assert after.keys() == before.keys() and version(path) == VERSION
    before["people"][MID - 1]["in_book"] = 1  # the one thing that was not kept for somebody who reads alone; see below
    for table, rows in before.items():
        assert [{name: row[name] for name in old} for old, row in zip(rows, after[table], strict=True)] == rows, table


def test_it_has_the_columns_of_a_new_store_in_the_same_order_and_with_the_same_defaults(path, tmp_path):
    open_db(path, may_bring_over=True).close()
    open_db(tmp_path / "new.db").close()
    old, new = sqlite3.connect(path), sqlite3.connect(tmp_path / "new.db")
    for table in everything(tmp_path / "new.db"):
        sql = f"PRAGMA table_info({table})"
        assert old.execute(sql).fetchall() == new.execute(sql).fetchall(), table
        assert old.execute(f"PRAGMA foreign_key_list({table})").fetchall().sort() == new.execute(f"PRAGMA foreign_key_list({table})").fetchall().sort()
    assert old.execute("PRAGMA foreign_key_check").fetchall() == [] and old.execute("PRAGMA integrity_check").fetchone() == ("ok",)
    old.close()
    new.close()


def test_every_secret_opens_what_it_opened_before(store):
    assert store.reader_of(SECRETS["alone in mid-book"]).id == MID
    assert store.reader_of(SECRETS["alone, has finished"]).id == DONE
    club = store.club_of(SECRETS["the club's link"])
    assert store.inviter_of(club.id, SECRETS["the inviter's key"]).id == INVITER
    for who, person in (("in the club: the inviter", INVITER), ("in the club: Vasant", VASANT), ("in the club: Kamala", KAMALA)):
        assert store.person_of(club.id, SECRETS[who]).id == person


def test_a_place_a_furthest_line_and_a_club_are_as_they_were(store):
    mid, done = store.person(MID), store.person(DONE)
    assert (mid.line, mid.furthest, mid.way, mid.language) == (290, 290, "ear", "en")
    assert (done.line, done.furthest, done.way, done.language) == (344, 354, "eye", "kn")
    club = store.club_of(SECRETS["the club's link"])
    assert club.kind == "together", "a club that stands reads together"
    assert [(one.name, one.line) for one in store.people(club.id)] == [("Sunanda", 280), ("Vasant", 300), ("Kamala", 252)]
    assert not any(one.played or one.named or one.own_road for one in store.people(club.id))


def test_each_card_is_there_the_forgotten_the_remembered_and_her_own(store):
    clock = Clock(SATURDAY)
    night = Night()
    cards = Cards(store, night, clock, Own(store.db, night), AskedAgain())
    rows = {row.card or "own": row for row in store.all("SELECT * FROM my_cards WHERE person = ?", DONE)}
    assert len(rows) == 4 and "own" in rows
    assert sorted((row.rung, row.pressed is not None) for row in rows.values()) == [(0, False), (0, False), (0, True), (1, True)]
    assert cards.summary(DONE)["has"] is True


def test_a_whole_copy_of_version_5_lies_beside_it_for_the_owner_only(path):
    before = everything(path)
    open_db(path, may_bring_over=True).close()
    copy = copy_of(path)
    assert copy.name == "club.db.version-5" and version(copy) == 5 and everything(copy) == before
    assert stat.S_IMODE(copy.stat().st_mode) == 0o600
    assert not [found for found in path.parent.iterdir() if ".part" in found.name], "nothing half written is left"


def test_the_copy_holds_what_still_stands_beside_the_store(path):
    """SQLite writes into a file of its own first (`-wal`), and a copy of the store's file alone would miss it."""
    other = sqlite3.connect(path)
    other.execute("PRAGMA journal_mode = WAL")
    other.execute("PRAGMA wal_autocheckpoint = 0")
    other.execute("UPDATE people SET line = 299 WHERE id = ?", (MID,))
    other.commit()
    assert Path(f"{path}-wal").stat().st_size > 0
    open_db(path, may_bring_over=True).close()
    other.close()
    assert everything(copy_of(path))["people"][MID - 1]["line"] == 299


def test_it_is_brought_over_once_and_the_copy_is_never_written_over(path):
    open_db(path, may_bring_over=True).close()
    db = open_db(path, may_bring_over=True)
    db.execute("UPDATE people SET line = 300 WHERE id = ?", (MID,))
    db.close()
    copy = copy_of(path).read_bytes()
    after = everything(path)
    open_db(path, may_bring_over=True).close()
    assert everything(path) == after and copy_of(path).read_bytes() == copy


@pytest.mark.parametrize("statement", range(len(over.STATEMENTS)))
def test_stopped_half_way_it_is_as_it_was_and_the_next_start_does_it(path, monkeypatch, statement):
    before = everything(path)
    whole = over.STATEMENTS
    monkeypatch.setattr(over, "STATEMENTS", (*whole[:statement], "ALTER TABLE nothing ADD COLUMN such INTEGER", *whole[statement:]))
    with pytest.raises(Plain):
        open_db(path, may_bring_over=True)
    assert version(path) == 5 and everything(path) == before
    copy = copy_of(path).read_bytes()
    monkeypatch.setattr(over, "STATEMENTS", whole)
    open_db(path, may_bring_over=True).close()
    assert version(path) == VERSION and copy_of(path).read_bytes() == copy


def test_a_whole_copy_from_a_start_that_failed_is_kept_as_the_older_one(path, monkeypatch):
    whole = over.STATEMENTS
    monkeypatch.setattr(over, "STATEMENTS", ("ALTER TABLE nothing ADD COLUMN such INTEGER",))
    with pytest.raises(Plain):
        open_db(path, may_bring_over=True)
    monkeypatch.setattr(over, "STATEMENTS", whole)
    old = sqlite3.connect(path)  # the version before runs on for a while
    old.execute("UPDATE people SET line = 291 WHERE id = ?", (MID,))
    old.commit()
    old.close()
    open_db(path, may_bring_over=True).close()
    assert everything(copy_of(path))["people"][MID - 1]["line"] == 290 and everything(path)["people"][MID - 1]["line"] == 291


def test_a_copy_that_was_not_finished_is_begun_anew(path):
    Path(f"{copy_of(path)}.part").write_bytes(b"half a copy")
    open_db(path, may_bring_over=True).close()
    assert version(copy_of(path)) == 5


def test_no_copy_no_change(path, monkeypatch):
    def full(path):
        raise OSError(28, "No space left on device")

    monkeypatch.setattr(over, "_write_copy", full)
    with pytest.raises(Plain, match="No space left"):
        open_db(path, may_bring_over=True)
    assert version(path) == 5


def test_the_worker_does_not_bring_it_over_and_says_who_does(path):
    with pytest.raises(Plain, match="Start the server first"):
        open_db(path)
    assert version(path) == 5 and not copy_of(path).exists()


def test_an_older_store_is_refused_by_the_server_too(tmp_path):
    db = sqlite3.connect(tmp_path / "old.db")
    db.executescript((Path(__file__).with_name("schema_4.sql")).read_text(encoding="utf-8") + "PRAGMA user_version = 4;")
    db.close()
    with pytest.raises(Plain, match="another version"):
        open_db(tmp_path / "old.db", may_bring_over=True)


def test_two_starts_at_the_same_moment_do_it_once(path):
    faults = []

    def start():
        try:
            open_db(path, may_bring_over=True).close()
        except Exception as problem:
            faults.append(problem)

    starts = [threading.Thread(target=start) for _ in range(6)]
    for one in starts:
        one.start()
    for one in starts:
        one.join()
    assert faults == [] and version(path) == VERSION and version(copy_of(path)) == 5


def test_who_reads_alone_is_in_the_middle_of_the_book_or_has_finished_it(path):
    """Version 5 kept that for a club only."""
    db = sqlite3.connect(path)
    db.execute("INSERT INTO clubs (id, link, name, inviter_key_hash, made_at, alone) VALUES (90, 'x', '', 'x', 0, 1), (91, 'y', '', 'y', 0, 1)")
    db.execute("INSERT INTO people (id, club, inviter, language, colour, place, line, furthest, way) VALUES (90, 90, 1, 'en', 0, 'door', 300, 354, 'ear')")
    db.execute("INSERT INTO my_cards (number, person, card, given, due) VALUES (90, 90, 1, '2027-01-15', '2027-01-15')")
    db.execute("INSERT INTO people (id, club, inviter, language, colour, place, line, furthest, way) VALUES (91, 91, 1, 'en', 0, 'door', 252, 251, 'ear')")
    db.commit()
    db.close()
    open_db(path, may_bring_over=True).close()
    in_book = {row["id"]: row["in_book"] for row in everything(path)["people"]}
    assert (in_book[MID], in_book[DONE]) == (1, 0)
    assert in_book[90] == 1, "has finished, and begun anew by ear since: her second place is kept too"
    assert in_book[91] == 0, "has not begun"
    assert (in_book[INVITER], in_book[KAMALA]) == (1, 1), "in a club it stays as it was"
