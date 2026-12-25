"""The worker as a program: it ends within a few seconds when it is told to, also with a room open.

In a file of its own, and light: the worker's processes and this one share the memory that a test run may take.
"""

import os
import signal
import subprocess
import sys
import time
from pathlib import Path

import pytest

HOME = Path(__file__).parent.parent
ENOUGH = {
    "AGENT_NAME": "entry-test",
    "LIVEKIT_URL": "ws://127.0.0.1:9",
    "LIVEKIT_API_KEY": "key",
    "LIVEKIT_API_SECRET": "a-made-up-secret-that-is-long-enough",
    "SARVAM_API_KEY": "a-made-up-key",
    "PYTHONPATH": str(HOME),
}


@pytest.mark.parametrize("in_a_room, more", [(None, {}), ("person 1: in the room", {}), (": in the room", {"TEST_DISCUSSION": "yes"})])
def test_it_ends_within_a_few_seconds_also_with_a_room_open(tmp_path, in_a_room, more):
    command = [sys.executable, str(HOME / "tests" / "worker_in_a_room.py")] if in_a_room else [sys.executable, "-m", "worker"]
    log = tmp_path / "log"
    with log.open("w") as out:
        process = subprocess.Popen(
            [*command, "--limit", "1", "--db", str(tmp_path / "club.db")],
            cwd=HOME, env=os.environ | ENOUGH | more, stderr=out, stdout=out,
        )
        try:
            wait_for(log, in_a_room or "HTTP server listening", process)
            told = time.monotonic()
            process.send_signal(signal.SIGTERM)
            assert process.wait(timeout=8) == 0
            assert time.monotonic() - told < 6
        finally:
            process.kill()


def wait_for(log, line, process, seconds=30):
    until = time.monotonic() + seconds
    while line not in log.read_text():
        assert process.poll() is None and time.monotonic() < until, log.read_text()
        time.sleep(0.1)
