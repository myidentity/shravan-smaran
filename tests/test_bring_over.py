"""A store of version 5, 6, 7 or 8 becomes one of this version in place, whole or not at all, and nobody loses anything. Who is in the four: `test_bring_over_people.py`; the
copy that is laid beside it: `test_bring_over_copy.py`."""

import os
import re
import sqlite3
import subprocess
import sys
import threading
from pathlib import Path

import pytest

from book.sarvam import Plain
from server import bring_over as over
from server.db import VERSION, open_db
from tests.older_stores import Older, everything, version

MID = 1  # who reads alone, in the middle of the book, in every store
LETTERS = {"letters", "letter_words", "letters_seen"}  # since version 7
STOPS = [(old, step, at) for old in over.STEPS for step in over.STEPS if step >= old for at in range(len(over.STEPS[step]) + 1)]


@pytest.fixture(params=[5, 6, 7, 8])
def old(request, tmp_path):
    return Older(tmp_path, request.param)


def shape(path):
    """What each table and each index is: its columns, whom they point to, and what it was made with, without the comments and the spaces."""
    db = sqlite3.connect(path)
    found = {}
    for name, kind, sql in db.execute("SELECT name, type, sql FROM sqlite_master").fetchall():
        made = re.sub(r"\s+|\"", "", re.sub(r"--[^\n]*", "", sql or ""))
        found[name] = (kind, made, db.execute(f"PRAGMA table_info({name})").fetchall(), sorted(db.execute(f"PRAGMA foreign_key_list({name})").fetchall()))
    db.close()
    return found


def test_there_is_a_step_from_each_earlier_version_to_the_next():
    assert list(over.STEPS) == list(range(5, VERSION))


def test_every_row_is_there_and_every_old_column_says_what_it_said(old):
    before = everything(old.path)
    assert len(before["people"]) >= 5 and len(before["my_cards"]) >= 4 and before["said"], "this store has something to lose"
    open_db(old.path, may_bring_over=True).close()
    after = everything(old.path)
    assert after.keys() == before.keys() | LETTERS | {"places"} and version(old.path) == VERSION
    if old.version == 5:
        before["people"][MID - 1]["in_book"] = 1  # the one thing that was not kept for somebody who reads alone
    for table, rows in before.items():
        assert [{name: row[name] for name in was} for was, row in zip(rows, after[table], strict=True)] == rows, table
    assert bool(before.get("letters")) == bool(after["letters"]), "who had written has, and else nobody"


def test_everybody_has_the_first_book_open_and_no_place_in_another_but_who_had_it(old):
    open_db(old.path, may_bring_over=True).close()
    after = everything(old.path)
    if old.version < 8:
        assert {row["book"] for row in after["people"]} == {1} and after["places"] == []
    else:
        assert {row["id"]: row["book"] for row in after["people"] if row["book"] != 1} == {18: 2, 19: 2} and len(after["places"]) == 2


def test_a_club_that_stands_writes_no_letters_and_is_not_empty(old):
    open_db(old.path, may_bring_over=True).close()
    wrote = {(1, None)} if old.version >= 7 else set()
    assert {(club["writes"], club["empty_at"]) for club in everything(old.path)["clubs"]} == {(0, None)} | wrote


def test_no_club_that_stands_comes_onto_the_shelf_of_clubs(old):
    """Its people wrote among people they know: nobody finds it, whoever has started it, for ever."""
    open_db(old.path, may_bring_over=True).close()
    clubs = everything(old.path)["clubs"]
    assert len(clubs) >= 3 and {(club["door"], club["about"], club["language"]) for club in clubs} == {("invited", None, None)}


def test_it_is_made_as_a_new_store_is_table_for_table_and_column_for_column(old, tmp_path):
    open_db(old.path, may_bring_over=True).close()
    open_db(tmp_path / "new.db").close()
    brought, new = shape(old.path), shape(tmp_path / "new.db")
    assert brought.keys() == new.keys()
    for name in new:
        assert brought[name] == new[name], name
    db = sqlite3.connect(old.path)
    assert db.execute("PRAGMA foreign_key_check").fetchall() == [] and db.execute("PRAGMA integrity_check").fetchone() == ("ok",)
    db.close()


def test_it_is_brought_over_once(old):
    open_db(old.path, may_bring_over=True).close()
    db = open_db(old.path, may_bring_over=True)
    db.execute("UPDATE people SET line = 300, in_book = 0 WHERE id = ?", (MID,))
    db.close()
    after, copies = everything(old.path), old.beside()
    open_db(old.path, may_bring_over=True).close()
    assert everything(old.path) == after and old.beside() == copies and len(copies) == 1


@pytest.mark.parametrize("number, step, at", STOPS)
def test_stopped_at_any_statement_it_is_as_it_was_and_the_next_start_does_it(tmp_path, monkeypatch, number, step, at):
    """Also between the two steps: at the first statement of the second one."""
    old = Older(tmp_path, number)
    before, whole = everything(old.path), over.STEPS[step]
    with monkeypatch.context() as broken:
        broken.setitem(over.STEPS, step, (*whole[:at], "ALTER TABLE nothing ADD COLUMN such INTEGER", *whole[at:]))
        with pytest.raises(Plain):
            open_db(old.path, may_bring_over=True)
    assert version(old.path) == number and everything(old.path) == before
    open_db(old.path, may_bring_over=True).close()
    assert version(old.path) == VERSION


def test_a_program_that_is_killed_between_the_two_steps_leaves_the_old_store(tmp_path):
    old = Older(tmp_path, 5)
    before = everything(old.path)
    code = (
        "import os, sys; from server import bring_over as over; from server.db import open_db\n"
        "class Killed:\n    def __iter__(self): os._exit(9)\n"
        "over.STEPS[6] = Killed(); open_db(sys.argv[1], may_bring_over=True)"
    )
    env = {"PATH": os.environ["PATH"], "PYTHONDONTWRITEBYTECODE": "1"}
    assert subprocess.run([sys.executable, "-c", code, str(old.path)], env=env, timeout=30).returncode == 9
    assert version(old.path) == 5 and everything(old.path) == before
    open_db(old.path, may_bring_over=True).close()
    assert version(old.path) == VERSION and old.beside() == ["club.db.version-5"]


def test_the_worker_does_not_bring_it_over_and_says_who_does(old):
    with pytest.raises(Plain, match="Start the server first"):
        open_db(old.path)
    assert version(old.path) == old.version and old.beside() == []


def test_an_older_store_is_refused_by_the_server_too(tmp_path):
    db = sqlite3.connect(tmp_path / "old.db")
    db.executescript((Path(__file__).with_name("schema_4.sql")).read_text(encoding="utf-8") + "PRAGMA user_version = 4;")
    db.close()
    with pytest.raises(Plain, match="another version"):
        open_db(tmp_path / "old.db", may_bring_over=True)


def test_several_starts_at_the_same_moment_do_it_once(old):
    faults = []

    def start():
        try:
            open_db(old.path, may_bring_over=True).close()
        except Exception as problem:
            faults.append(problem)

    starts = [threading.Thread(target=start) for _ in range(6)]
    for one in starts:
        one.start()
    for one in starts:
        one.join()
    assert faults == [] and version(old.path) == VERSION and old.beside() == [f"club.db.version-{old.version}"]
