"""What a discussion leaves in the store, and the wall around it."""

import re
import sqlite3
from pathlib import Path

import pytest

from tests.made_talk import LINE, SAID, talk_in
from tests.worker_stand_ins import ANNA, BINA, CHITRA, CLUB, club_in
from worker.handover import FACT, REMARK, read_talk, write_said

CODE = Path(__file__).parent.parent


@pytest.fixture
def db(tmp_path):
    return club_in(tmp_path)


def test_what_was_said_is_read_back_in_order_with_who_said_it(db):
    talk = read_talk(db, talk_in(db, CLUB, (ANNA, BINA)))
    assert (talk.line, talk.people) == (LINE, (ANNA, BINA))
    assert [one.english for one in talk.said] == [row[2] for row in SAID]
    assert [one.person for one in talk.said] == [ANNA, BINA, None, ANNA, None, BINA]
    fact = talk.said[2]
    assert (fact.kind, fact.line, fact.about) == (FACT, 5, talk.said[1].number)


def test_a_talk_holds_nothing_of_another(db):
    first = talk_in(db, CLUB, (ANNA, BINA))
    second = talk_in(db, CLUB, (BINA, CHITRA), said=SAID[:1])
    assert len(read_talk(db, first).said) == 6
    assert [one.person for one in read_talk(db, second).said] == [BINA] and read_talk(db, second).people == (BINA, CHITRA)
    assert read_talk(db, 99) is None


def test_who_came_twice_was_in_it_once(db):
    discussion = talk_in(db, CLUB, (ANNA, BINA))
    db.execute("INSERT INTO attendances VALUES (?, ?, 300, 310)", (discussion, ANNA))
    assert read_talk(db, discussion).people == (ANNA, BINA)


def test_the_server_learns_that_something_was_said_in_the_same_change(db):
    discussion = talk_in(db, CLUB, (ANNA, BINA), ended=False, said=[])
    assert db.execute("SELECT spoken FROM discussions").fetchone()[0] == 0
    with pytest.raises(sqlite3.IntegrityError):
        write_said(db, discussion, ANNA, "a song", "la la")
    assert db.execute("SELECT spoken FROM discussions").fetchone()[0] == 0
    write_said(db, discussion, ANNA, REMARK, "I liked the well.")
    assert db.execute("SELECT spoken FROM discussions").fetchone()[0] == 1


def names(table, folder):
    """The files under `folder` that read or write this table."""
    uses = re.compile(rf"\b(?:FROM|INTO|JOIN|UPDATE|TABLE)\s+{table}\b", re.IGNORECASE)
    return {str(path.relative_to(CODE)) for path in (CODE / folder).rglob("*.py") if uses.search(path.read_text(encoding="utf-8"))}


def test_only_its_own_file_touches_what_was_said_and_what_was_asked_in_private():
    assert names("said", "server") == names("questions", "server") == set()
    assert names("said", "worker") == {"worker/handover.py"}
    assert names("questions", "worker") == {"worker/notebook.py"}
