"""Start the server and the worker together, and stop them.

    python run.py start --limit RUPEES [--port 8810]
    python run.py stop

`--limit` is the sum the ledger may reach (`book/ledger.py`); without it nothing starts, for the worker spends money.
What they print goes to `data/run/`. `stop` also closes the calls that are still open.
"""

import argparse
import asyncio
import json
import os
import signal
import subprocess
import sys
import time
from pathlib import Path

from book.ledger import DATA
from book.sarvam import KEY_NAME, Plain, run_plainly, tell
from server.settings import DB, PORT, agent_name, keep_files_private, livekit

RUN = DATA / "run"
RUNNING = "running.json"
SETTLE = 4.0  # seconds in which a program that cannot run has said so
WAIT = 5.0  # seconds a program has to end by itself


def _began(pid):
    """When the process began, as the system counts it, or None if there is none (or it is dead and not yet cleared)."""
    try:
        fields = Path(f"/proc/{pid}/stat").read_text().rsplit(")", 1)[1].split()
    except FileNotFoundError:
        return None
    return None if fields[0] == "Z" else fields[19]


def _ours(folder):
    """{name: pid} of what this file started and what still runs. A number given to another program since is not ours."""
    file = folder / RUNNING
    rows = json.loads(file.read_text()) if file.exists() else {}
    return {name: row["pid"] for name, row in rows.items() if _began(row["pid"]) == row["began"]}


def start(programs, folder=RUN, settle=SETTLE, env=None):
    """Start each program in a group of its own; if one cannot run, end the others and say why."""
    if _ours(folder):
        raise Plain("It is already running: `python run.py stop` ends it.")
    folder.mkdir(parents=True, exist_ok=True)
    started = {}
    for name, command in programs.items():
        with (folder / f"{name}.log").open("w") as log:
            process = subprocess.Popen(command, stdout=log, stderr=log, stdin=subprocess.DEVNULL, start_new_session=True, env=env)
        started[name] = process
    rows = {name: {"pid": process.pid, "began": _began(process.pid)} for name, process in started.items()}
    (folder / RUNNING).write_text(json.dumps(rows))
    end = time.monotonic() + settle
    while time.monotonic() < end:
        for name, process in started.items():
            if process.poll() is not None:
                stop(folder)
                last = (folder / f"{name}.log").read_text(errors="replace").strip().splitlines()[-1:]
                raise Plain(f"The {name} did not start: {' '.join(last) or 'it said nothing'}")
        time.sleep(0.05)


def stop(folder=RUN, wait=WAIT):
    """End what runs, first by asking, then without asking; the names of what was ended."""
    running = _ours(folder)
    for pid in running.values():
        _signal(pid, signal.SIGTERM)
    end = time.monotonic() + wait
    while time.monotonic() < end and any(_began(pid) for pid in running.values()):
        time.sleep(0.05)
    for pid in running.values():
        _signal(pid, signal.SIGKILL)  # the whole group: a job of the worker's is a process of its own
    while any(_began(pid) for pid in running.values()):
        time.sleep(0.02)
    (folder / RUNNING).unlink(missing_ok=True)
    return list(running)


def _signal(pid, which):
    try:
        os.killpg(pid, which)
    except ProcessLookupError:
        pass


def _start(args, env):
    if not (env.get(KEY_NAME) or "").strip():
        raise Plain(f"No Sarvam key was found: put yours into the environment as {KEY_NAME} and run this again.")
    agent_name(env), livekit(env)
    here = [sys.executable, "-m"]
    start(
        {
            "server": [*here, "server", "--port", str(args.port), "--db", str(args.db)],
            "worker": [*here, "worker", "--limit", str(args.limit), "--db", str(args.db)],
        }
    )
    tell(f"It runs at http://127.0.0.1:{args.port}. Make a club: python -m server.club --help")


def _stop(args, env):
    ended = stop()
    tell(f"Ended: {', '.join(ended)}." if ended else "Nothing was running.")
    if args.db.exists():
        from server.close import close_calls  # LiveKit is only needed here

        tell(f"Calls closed: {asyncio.run(close_calls(livekit(env), args.db))}.")


def main(argv=None, env=None):
    keep_files_private()
    parser = argparse.ArgumentParser(prog="python run.py", description="Start or stop the server and the worker.")
    commands = parser.add_subparsers(dest="command", required=True)
    for name, does in (("start", _start), ("stop", _stop)):
        command = commands.add_parser(name)
        command.set_defaults(does=does)
        command.add_argument("--db", type=Path, default=DB, help="the app's one file")
        if name == "start":
            command.add_argument("--limit", type=float, required=True, help="the rupees the ledger may reach")
            command.add_argument("--port", type=int, default=PORT)
    args = parser.parse_args(argv)
    return run_plainly(lambda: args.does(args, os.environ if env is None else env))


if __name__ == "__main__":
    sys.exit(main())
