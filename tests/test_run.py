"""One command starts the server and the worker, one stops both."""

import json
import os
import sys
import time

import pytest

import run
from book.sarvam import Plain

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
