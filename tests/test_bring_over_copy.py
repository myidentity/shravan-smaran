"""The whole copy that is laid beside a store before it is brought over: what it is called, that each bringing-over has one of its own, and that none is ever written over."""

import sqlite3
import stat
from pathlib import Path

import pytest

from book.sarvam import Plain
from server import bring_over as over
from server.bring_over import copy_of
from server.db import VERSION, open_db
from tests.older_stores import Older, everything, lay, line_in, read_on, version


@pytest.fixture(params=[5, 6, 7, 8])
def old(request, tmp_path):
    return Older(tmp_path, request.param)


@pytest.fixture
def name(old):
    return f"club.db.version-{old.version}"


def bring_over(old):
    open_db(old.path, may_bring_over=True).close()
    assert version(old.path) == VERSION


def fails(old, monkeypatch):
    """A start that lays its copy and then cannot change the store."""
    with monkeypatch.context() as broken:
        broken.setitem(over.STEPS, old.version, ("ALTER TABLE nothing ADD COLUMN such INTEGER",))
        with pytest.raises(Plain):
            open_db(old.path, may_bring_over=True)


def go_back(old, name):
    """As `deploy/README.md` says it: the store is moved away, and the copy is copied to its place."""
    for end in ("", "-wal", "-shm"):
        Path(f"{old.path}{end}").unlink(missing_ok=True)
    old.path.write_bytes(old.path.with_name(name).read_bytes())


def test_it_is_named_after_what_it_holds_and_is_for_the_owner_only(old, name):
    before = everything(old.path)
    bring_over(old)
    copy = copy_of(old.path, old.version)
    assert copy.name == name and version(copy) == old.version and everything(copy) == before
    assert stat.S_IMODE(copy.stat().st_mode) == 0o600
    assert old.beside() == [name], "nothing half written is left"


def test_it_holds_what_still_stands_beside_the_store(old):
    """SQLite writes into a file of its own first (`-wal`), and a copy of the store's file alone would miss it."""
    other = sqlite3.connect(old.path)
    other.execute("PRAGMA journal_mode = WAL")
    other.execute("PRAGMA wal_autocheckpoint = 0")
    other.execute("UPDATE people SET line = 299 WHERE id = 1")
    other.commit()
    assert Path(f"{old.path}-wal").stat().st_size > 0
    bring_over(old)
    other.close()
    assert line_in(copy_of(old.path, old.version)) == 299


def test_starts_that_fail_one_after_the_other_leave_one_copy(old, name, monkeypatch):
    """A machine starts a program that has ended again and again: a copy each time would fill it."""
    fails(old, monkeypatch)
    copy = old.path.with_name(name).read_bytes()
    for _ in range(3):
        fails(old, monkeypatch)
    bring_over(old)
    assert old.beside() == [name] and old.path.with_name(name).read_bytes() == copy


def test_what_was_written_since_the_copy_gets_a_copy_of_its_own(old, name, monkeypatch):
    fails(old, monkeypatch)
    read_on(old.path, 291)
    fails(old, monkeypatch)
    read_on(old.path, 292)
    bring_over(old)
    assert old.beside() == [name, f"{name}.2", f"{name}.3"]
    assert [line_in(old.path.with_name(one)) for one in old.beside()] == [290, 291, 292] and line_in(old.path) == 292


def test_a_file_of_that_name_that_holds_another_version_stays_and_the_copy_gets_the_next_name(old, name):
    before, other = everything(old.path), old.path.with_name(name)
    lay(other, 5 if old.version > 5 else 6)
    there = other.read_bytes()
    bring_over(old)
    second = old.path.with_name(f"{name}.2")
    assert old.beside() == [name, second.name] and other.read_bytes() == there
    assert version(second) == old.version and everything(second) == before and stat.S_IMODE(second.stat().st_mode) == 0o600


def test_a_file_of_that_name_that_is_no_store_stays_too(old, name):
    old.path.with_name(name).write_bytes(b"what somebody has laid there")
    bring_over(old)
    assert old.beside() == [name, f"{name}.2"] and old.path.with_name(name).read_bytes() == b"what somebody has laid there"


def test_who_goes_back_to_a_copy_and_reads_on_gets_a_second_one_beside_it(old, name):
    bring_over(old)
    go_back(old, name)
    assert version(old.path) == old.version and line_in(old.path) == 290
    read_on(old.path, 293)
    bring_over(old)
    assert old.beside() == [name, f"{name}.2"]
    assert [line_in(old.path.with_name(one)) for one in old.beside()] == [290, 293]


def test_who_goes_back_and_changes_nothing_has_that_copy_still(old, name):
    bring_over(old)
    go_back(old, name)
    bring_over(old)
    assert old.beside() == [name] and line_in(old.path.with_name(name)) == 290


def test_who_has_moved_the_copy_away_gets_the_first_name_again(old, name):
    bring_over(old)
    go_back(old, name)
    old.path.with_name(name).rename(old.path.with_name("put-away.db"))
    read_on(old.path, 293)
    bring_over(old)
    assert old.beside() == [name] and line_in(old.path.with_name(name)) == 293 and line_in(old.path.with_name("put-away.db")) == 290


def test_one_that_was_not_finished_is_begun_anew(old, name):
    old.path.with_name(f"{name}.part").write_bytes(b"half a copy")
    bring_over(old)
    assert old.beside() == [name] and version(old.path.with_name(name)) == old.version


def test_no_copy_no_change(old, monkeypatch):
    def full(path, version):
        raise OSError(28, "No space left on device")

    monkeypatch.setattr(over, "_write_copy", full)
    with pytest.raises(Plain, match="No space left"):
        open_db(old.path, may_bring_over=True)
    assert version(old.path) == old.version
