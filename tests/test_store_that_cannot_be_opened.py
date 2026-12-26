"""A store of another version, or one that may not be opened, ends every command in one plain sentence."""

import os
import sqlite3
import subprocess
import sys
from pathlib import Path

import pytest

from book.sarvam import Plain
from server.db import VERSION, open_db
from tests.server_commands_env import ENV, RUN_ELSEWHERE

SCHEMA_4 = Path(__file__).with_name("schema_4.sql")


@pytest.fixture
def earlier(tmp_path):
    """As the app made it before a person had a number of their own for each press."""
    path = tmp_path / "club.db"
    with sqlite3.connect(path) as db:
        db.execute("CREATE TABLE people (id INTEGER PRIMARY KEY, name TEXT)")
        db.execute("INSERT INTO people (name) VALUES ('Sunanda')")
    return path


@pytest.fixture
def closed(tmp_path):
    """A store in a folder that this user may not look into."""
    folder = tmp_path / "theirs"
    open_db(folder / "club.db").close()
    folder.chmod(0o000)
    yield folder / "club.db"
    folder.chmod(0o700)


def test_a_new_store_holds_its_version_and_opens_again(tmp_path):
    for _ in range(2):
        db = open_db(tmp_path / "club.db")
        assert db.execute("PRAGMA user_version").fetchone()[0] == VERSION
        db.close()


def test_a_store_of_another_version_is_refused_and_not_touched(earlier):
    with pytest.raises(Plain, match="another version"):
        open_db(earlier)
    with sqlite3.connect(earlier) as db:
        assert [row[0] for row in db.execute("SELECT name FROM sqlite_master")] == ["people"]
        assert db.execute("SELECT name FROM people").fetchall() == [("Sunanda",)]
        db.execute(f"PRAGMA user_version = {VERSION + 1}")
    with pytest.raises(Plain, match="another version"):
        open_db(earlier)


ONE_PERSON = "CREATE TABLE people (id INTEGER PRIMARY KEY, name TEXT, way TEXT); CREATE TABLE addresses (day TEXT, mark TEXT);"
A_TALK = "CREATE TABLE people (id INTEGER PRIMARY KEY, name TEXT, in_book INTEGER); CREATE TABLE discussions (id INTEGER PRIMARY KEY);"


@pytest.mark.parametrize("tables", [ONE_PERSON, A_TALK])
def test_a_store_of_version_3_is_refused_whichever_of_the_two_it_is(tmp_path, tables):
    """Two shapes of the store were called 3: one knew whoever reads alone, the other knew the talk of a club."""
    with sqlite3.connect(tmp_path / "club.db") as db:
        db.executescript(f"{tables} PRAGMA user_version = 3;")
    with pytest.raises(Plain, match="another version"):
        open_db(tmp_path / "club.db")


def test_a_store_of_version_4_is_refused(tmp_path):
    """As it was made before anybody had cards: `schema_4.sql` is the schema of that time."""
    with sqlite3.connect(tmp_path / "club.db") as db:
        db.executescript(f"{SCHEMA_4.read_text(encoding='utf-8')} PRAGMA user_version = 4;")
        db.execute("INSERT INTO clubs (link, name, inviter_key_hash, made_at) VALUES ('a', 'b', 'c', 0)")
    with pytest.raises(Plain, match="another version"):
        open_db(tmp_path / "club.db")
    with sqlite3.connect(tmp_path / "club.db") as db:
        assert db.execute("SELECT count(*) FROM clubs").fetchone() == (1,), "and not touched"
        assert db.execute("SELECT count(*) FROM sqlite_master WHERE name = 'my_cards'").fetchone() == (0,)


COMMANDS = {
    "server": ["-m", "server", "--port", "0", "--limit", "1"],
    "worker": ["-m", "worker", "--limit", "1"],
    "club": ["-m", "server.club", "--inviter", "Asha", "--club", "Readers"],
    "stop": ["-c", RUN_ELSEWHERE, "{here}", "stop"],
}


def said_by(command, path, here):
    env = {**ENV, "SARVAM_API_KEY": "a-key", "PATH": os.environ["PATH"], "PYTHONDONTWRITEBYTECODE": "1"}
    arguments = [str(here / "run") if part == "{here}" else part for part in COMMANDS[command]]
    done = subprocess.run([sys.executable, *arguments, "--db", str(path)], env=env, capture_output=True, text=True, timeout=30)
    return done.returncode, done.stderr.strip().splitlines()


@pytest.mark.parametrize("command", COMMANDS)
@pytest.mark.parametrize("kind", ["earlier", "closed"])
def test_each_command_ends_in_a_sentence_and_not_in_a_trace(request, tmp_path, command, kind):
    if kind == "closed" and os.geteuid() == 0:
        pytest.skip("nothing is closed to root")
    path = request.getfixturevalue(kind)
    code, said = said_by(command, path, tmp_path)
    assert code == 1 and "Traceback" not in "".join(said)
    beside = ("Nothing was running.", "No language has its sound")  # said before the store is looked at
    assert str(path) in said[-1] and len([line for line in said if not line.startswith(beside)]) == 1


def test_programs_that_open_a_new_store_at_the_same_moment_all_get_it(tmp_path):
    """`run.py start` starts the server and the worker at once, and the first of them makes the store."""
    code = "import sys; from server.db import open_db; [open_db(f'{sys.argv[1]}/{n}.db').close() for n in range(40)]"
    env = {"PATH": os.environ["PATH"], "PYTHONDONTWRITEBYTECODE": "1"}
    started = [
        subprocess.Popen([sys.executable, "-c", code, str(tmp_path)], env=env, stderr=subprocess.PIPE, text=True) for _ in range(4)
    ]
    said = [one.communicate(timeout=60)[1].strip().splitlines()[-1:] for one in started]
    assert said == [[]] * 4


@pytest.mark.parametrize("beside", ["-wal", "-shm"])
def test_a_file_beside_the_store_that_another_program_has_just_taken_away_stops_nobody(tmp_path, monkeypatch, beside):
    """Whoever closes the store last takes both away, also in the moment between another one's look and its next step."""
    open_db(tmp_path / "club.db").close()
    (tmp_path / f"club.db{beside}").touch()
    change = Path.chmod

    def too_late(path, mode):
        if path.name.endswith(beside):
            path.unlink()
        change(path, mode)

    monkeypatch.setattr(Path, "chmod", too_late)
    open_db(tmp_path / "club.db").close()
