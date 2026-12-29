"""One command starts the server and the worker, one stops both."""

import json
import os
import sys
import time

import pytest

import run
from book.sarvam import KEY_NAME, Plain
from server.limits import Limits, as_options

STUBBORN = "import signal,time; signal.signal(signal.SIGTERM, signal.SIG_IGN); print('up', flush=True); time.sleep(60)"
QUIET = "import time; print('up', flush=True); time.sleep(60)"
DIES = "import sys; print('no key here'); sys.exit(1)"


def programs(*codes):
    return {name: [sys.executable, "-c", code] for name, code in zip(("server", "worker"), codes)}


@pytest.fixture
def started(tmp_path):
    yield tmp_path
    run.stop(tmp_path, wait=0.2)


def alive(pid):
    return run._began(pid) is not None  # a dead child that nobody has cleared yet is not alive


def pids(folder):
    return [row["pid"] for row in json.loads((folder / run.RUNNING).read_text())["programs"].values()]


def test_stop_ends_both_also_one_that_does_not_want_to(started):
    run.start(programs(QUIET, STUBBORN), started, settle=0.3)
    both = pids(started)
    assert all(alive(pid) for pid in both)
    begun = time.monotonic()
    assert run.stop(started, wait=0.5) == ["server", "worker"]
    assert time.monotonic() - begun < 3
    assert not any(alive(pid) for pid in both)
    assert not (started / run.RUNNING).exists()


def test_when_one_dies_at_once_the_other_is_ended_too_and_it_is_said(started):
    with pytest.raises(Plain, match="worker.*no key here"):
        run.start(programs(QUIET, DIES), started, settle=0.6)
    assert not (started / run.RUNNING).exists()


def test_a_second_start_starts_nothing(started):
    run.start(programs(QUIET, QUIET), started, settle=0.2)
    before = pids(started)
    with pytest.raises(Plain, match="already"):
        run.start(programs(QUIET, QUIET), started, settle=0.2)
    assert pids(started) == before


def test_a_number_that_now_belongs_to_another_program_is_left_alone(started):
    """After a restart of the machine an old file may name a process that is somebody else's."""
    run.start(programs(QUIET, QUIET), started, settle=0.2)
    file = started / run.RUNNING
    rows = json.loads(file.read_text())
    ours = [row["pid"] for row in rows["programs"].values()]
    rows["programs"]["server"]["began"] = "1"
    file.write_text(json.dumps(rows))
    assert run.stop(started, wait=0.5) == ["worker"]
    assert alive(ours[0])
    os.kill(ours[0], 9)


def test_stop_with_nothing_running_is_no_fault(tmp_path):
    assert run.stop(tmp_path) == []


def test_every_number_that_may_be_used_up_goes_to_both_programs(monkeypatch, tmp_path):
    seen = {}
    monkeypatch.setattr(run, "start", lambda programs, *_, **__: seen.update(programs))
    monkeypatch.setattr(run, "_ours", lambda folder: {"server": 1})  # so that LiveKit is not asked
    env = {KEY_NAME: "a-key", "AGENT_NAME": "entry-test"}
    options = ["--rupees-a-day", "7.5", "--calls-at-once", "2", "--minutes-a-club", "33"]
    assert run.main(["start", "--limit", "9", "--db", str(tmp_path / "a.db"), "--behind-a-proxy", "--help-site", "https://help.example/", *options], env) == 0
    numbers = as_options(Limits(rupees_a_day=7.5, calls_at_once=2, minutes_a_club=33.0))
    for name in ("server", "worker"):
        command = seen[name]
        assert command[command.index("--limit") + 1] == "9.0" and command[-len(numbers) :] == numbers
    assert "--behind-a-proxy" in seen["server"] and "--behind-a-proxy" not in seen["worker"]
    assert seen["server"][seen["server"].index("--help-site") + 1] == "https://help.example/" and "--help-site" not in seen["worker"], "the worker makes no page"
