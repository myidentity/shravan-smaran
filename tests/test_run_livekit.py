"""Starting and stopping when LiveKit is there, when it is not, and when it says no: always in plain sentences."""

import asyncio
import json
import threading
from contextlib import contextmanager

import pytest

import run
from book.sarvam import KEY_NAME, Plain
from server.settings import club_room
from server.store import Store
from tests.server_livekit import KEY, SECRET, MadeLiveKit
from tests.test_run import QUIET, alive, pids, programs

NOWHERE = "ws://127.0.0.1:9"


@contextmanager
def livekit_that_runs():
    made, up = MadeLiveKit(), threading.Event()

    async def serve():
        made.over, made.loop = asyncio.Event(), asyncio.get_running_loop()
        made.url = (await made.run()).url
        up.set()
        await made.over.wait()
        await made.stop()

    thread = threading.Thread(target=lambda: asyncio.run(serve()), daemon=True)
    thread.start()
    assert up.wait(5)
    try:
        yield made
    finally:
        made.loop.call_soon_threadsafe(made.over.set)
        thread.join(5)


def keys(url):
    return {"LIVEKIT_URL": url, "LIVEKIT_API_KEY": KEY, "LIVEKIT_API_SECRET": SECRET, "AGENT_NAME": "entry-test", KEY_NAME: "a-key"}


@pytest.fixture
def folder(tmp_path, monkeypatch):
    monkeypatch.setattr(run, "RUN", tmp_path / "run")
    yield tmp_path / "run"
    run.stop(tmp_path / "run", wait=0.2)


@pytest.fixture
def store(tmp_path):
    """A store that is not where the app would look by itself, and the name of a call of its club."""
    store = Store(tmp_path / "elsewhere.db")
    link, _ = store.make_club("Sunanda", "The well readers", None, 4, 0.0)
    store.close()
    return tmp_path / "elsewhere.db", club_room(link)


@pytest.mark.parametrize(("refuses", "says"), [(False, "could not be reached"), (True, "refused")])
def test_without_livekit_nothing_is_started_and_it_is_said(folder, capsys, refuses, says):
    with livekit_that_runs() as made:
        made.refuses = True
        assert run.main(["start", "--limit", "1"], keys(made.url if refuses else NOWHERE)) == 1
    said = capsys.readouterr().err.splitlines()
    assert len(said) == 1 and "LiveKit" in said[0] and says in said[0] and SECRET not in said[0]
    assert not (folder / run.RUNNING).exists()


def test_a_server_that_never_answers_does_not_run(folder):
    with pytest.raises(Plain, match="did not answer"):
        run.start(programs(QUIET, QUIET), folder, settle=0.2, is_up=lambda: False, most=0.3)
    assert not (folder / run.RUNNING).exists()


def test_stop_closes_the_calls_of_the_store_that_was_started(folder, store, capsys):
    db, call = store
    run.start(programs(QUIET, QUIET), folder, settle=0.2, db=db)
    both = pids(folder)
    with livekit_that_runs() as made:
        made.rooms = {call: [], "somebody-elses": []}
        assert run.main(["stop"], keys(made.url)) == 0
        assert list(made.rooms) == ["somebody-elses"]
    assert "Calls closed: 1." in capsys.readouterr().err
    assert not any(alive(pid) for pid in both) and not (folder / run.RUNNING).exists()


def test_stop_without_livekit_ends_the_programs_and_says_what_is_left_to_do(folder, store, capsys):
    db, call = store
    run.start(programs(QUIET, QUIET), folder, settle=0.2, db=db)
    both = pids(folder)
    assert run.main(["stop"], keys(NOWHERE)) == 1
    said = capsys.readouterr().err.splitlines()
    assert said[0] == "Ended: server, worker." and len(said) == 2
    assert "LiveKit could not be reached" in said[1] and "again" in said[1]
    assert not any(alive(pid) for pid in both)
    with livekit_that_runs() as made:  # the second time it still knows which store it was
        made.rooms = {call: []}
        assert run.main(["stop"], keys(made.url)) == 0
        assert made.rooms == {}
    assert capsys.readouterr().err.splitlines() == ["Nothing was running.", "Calls closed: 1."]


@pytest.mark.parametrize("held", ["{", '{"server": {"pid": 1, "began": "1"}}'])
def test_a_note_that_cannot_be_read_ends_in_a_sentence(folder, store, capsys, held):
    folder.mkdir()
    (folder / run.RUNNING).write_text(held)
    code = run.main(["stop", "--db", str(store[0])], keys(NOWHERE))
    said = capsys.readouterr().err
    assert code == 1 and "Traceback" not in said and 1 <= len(said.splitlines()) <= 2
    (folder / run.RUNNING).unlink()


def test_a_file_that_is_no_store_ends_in_a_sentence(folder, tmp_path, capsys):
    (tmp_path / "no.db").write_text("this is a letter to my mother, and it is long enough to be taken for something else" * 20)
    assert run.main(["stop", "--db", str(tmp_path / "no.db")], keys(NOWHERE)) == 1
    assert "no.db" in capsys.readouterr().err.splitlines()[-1]


def test_a_store_that_was_moved_is_missed_and_not_forgotten(folder, store, capsys):
    db, call = store
    run.start(programs(QUIET, QUIET), folder, settle=0.2, db=db)
    db.rename(db.with_name("moved.db"))
    assert run.main(["stop"], keys(NOWHERE)) == 1
    said = capsys.readouterr().err.splitlines()
    assert said[0] == "Ended: server, worker." and len(said) == 2 and str(db) in said[1] and "no call was closed" in said[1]
    db.with_name("moved.db").rename(db)
    with livekit_that_runs() as made:
        made.rooms = {call: []}
        assert run.main(["stop"], keys(made.url)) == 0 and made.rooms == {}


def test_stop_without_any_store_is_no_fault(folder, monkeypatch, tmp_path, capsys):
    monkeypatch.setattr(run, "DB", tmp_path / "never.db")
    assert run.main(["stop"], keys(NOWHERE)) == 0
    assert capsys.readouterr().err.splitlines() == ["Nothing was running."]
