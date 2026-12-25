"""On a machine that others use too, nobody else reads the store, the logs or the ledger."""

import os
import stat
import subprocess
import sys

import pytest

from book.ledger import Ledger
from server.db import open_db

EVERYBODY = 0o022  # the usual setting: every file that is made can be read by all


@pytest.fixture(autouse=True)
def an_open_machine():
    before = os.umask(EVERYBODY)
    yield
    os.umask(before)


def mode(path):
    return stat.S_IMODE(path.stat().st_mode)


def test_a_new_store_is_its_owners_alone(tmp_path):
    db = open_db(tmp_path / "club.db")
    db.execute("BEGIN IMMEDIATE")
    db.execute("INSERT INTO clubs (link, name, inviter_key_hash, made_at) VALUES ('a', 'b', 'c', 0)")
    db.execute("COMMIT")
    made = {path.name: mode(path) for path in tmp_path.iterdir()}
    assert made == {"club.db": 0o600, "club.db-wal": 0o600, "club.db-shm": 0o600}


def test_a_store_that_others_could_read_is_closed_to_them_when_it_is_opened(tmp_path):
    (tmp_path / "club.db").touch(mode=0o644)
    open_db(tmp_path / "club.db").close()
    assert mode(tmp_path / "club.db") == 0o600


@pytest.mark.parametrize(
    "program",
    [
        ("server.club", "--inviter", "Asha", "--club", "Readers"),
        ("server", "--port", "1"),  # it may not listen there, and has opened its files by then
        ("worker", "--limit", "1"),
        ("run",),
    ],
    ids=lambda program: program[0],
)
def test_whatever_a_program_makes_is_for_its_own_user(tmp_path, program):
    """Each program is asked, at its first look into the environment, to make a file of the plainest kind."""
    code = (
        "import os, runpy, sys\n"
        "sys.argv = sys.argv[1:]\n"
        "import atexit; atexit.register(lambda: open('made', 'w').close())\n"
        "import pathlib, book.ledger; book.ledger.DATA = pathlib.Path('data')\n"  # where `run.py` keeps what it knows
        "runpy.run_module(sys.argv[0], run_name='__main__', alter_sys=False)\n"
    )
    env = {"PATH": os.environ["PATH"], "PYTHONPATH": os.getcwd(), "PYTHONDONTWRITEBYTECODE": "1", "HOME": str(tmp_path)}
    arguments = [*program, *(["--db", str(tmp_path / "club.db")] if program != ("run",) else ["stop", "--db", str(tmp_path / "none.db")])]
    subprocess.run([sys.executable, "-c", code, *arguments], cwd=tmp_path, env=env, capture_output=True, timeout=30)
    assert mode(tmp_path / "made") == 0o600


def test_what_was_open_to_others_beside_the_store_is_closed_too(tmp_path):
    db = open_db(tmp_path / "club.db")  # still open, so that its two files stay
    beside = [tmp_path / "club.db-wal", tmp_path / "club.db-shm"]
    for path in beside:
        path.chmod(0o644)
    open_db(tmp_path / "club.db").close()
    assert [mode(path) for path in beside] == [0o600, 0o600]
    db.close()


def test_a_ledger_that_others_could_read_is_closed_to_them(tmp_path):
    ledger = tmp_path / "ledger.jsonl"
    ledger.touch(mode=0o644)
    ledger.chmod(0o644)
    with Ledger(ledger, limit=1).hold("a test", "something", 0.1) as entry:
        entry.settle("something", 0.1)
    assert {path.name: mode(path) for path in tmp_path.iterdir()} == {"ledger.jsonl": 0o600, "ledger.lock": 0o600}
