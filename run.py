"""Start the server and the worker together, and stop them.

    python run.py start --limit RUPEES [--port 8810]
    python run.py stop

`--limit` is the sum the ledger may reach (`book/ledger.py`); without it nothing starts, for both spend money. What may be used up
in a day has an option each (`server/limits.py`).
What they print goes to `data/run/`. Nothing starts when LiveKit cannot be reached. `stop` also closes the calls that are
still open, of the store that was started.
"""

import argparse
import asyncio
import json
import os
import signal
import socket
import subprocess
import sys
import time
from pathlib import Path

from book.ledger import DATA
from book.sarvam import KEY_NAME, Plain, run_plainly, tell
from server.limits import add_limits, as_options, limits_of
from server.settings import DB, PORT, agent_name, keep_files_private, livekit

RUN = DATA / "run"
RUNNING = "running.json"
SETTLE = 4.0  # seconds in which a program that cannot run has said so
ANSWERS = 15.0  # seconds the server has, after that, until it must answer
WAIT = 5.0  # seconds a program has to end by itself


def _began(pid):
    """When the process began, as the system counts it, or None if there is none (or it is dead and not yet cleared)."""
    try:
        fields = Path(f"/proc/{pid}/stat").read_text().rsplit(")", 1)[1].split()
    except FileNotFoundError:
        return None
    return None if fields[0] == "Z" else fields[19]


def _note(folder):
    """What was started, and with which store: {"programs": {name: {pid, began}}, "db": path or None}."""
    file = folder / RUNNING
    if not file.exists():
        return {"programs": {}, "db": None}
    try:
        note = json.loads(file.read_text())
        return {"programs": note["programs"], "db": note["db"] and Path(note["db"])}
    except (ValueError, KeyError, TypeError):
        raise Plain(f"{file} cannot be read. End the server and the worker by hand, then delete it.") from None


def _write_note(folder, programs, db):
    folder.mkdir(parents=True, exist_ok=True)
    (folder / RUNNING).write_text(json.dumps({"programs": programs, "db": db and str(Path(db).absolute())}))


def _ours(folder):
    """{name: pid} of what this file started and what still runs. A number given to another program since is not ours."""
    rows = _note(folder)["programs"]
    return {name: row["pid"] for name, row in rows.items() if _began(row["pid"]) == row["began"]}


def start(programs, folder=RUN, settle=SETTLE, env=None, db=None, is_up=lambda: True, most=ANSWERS):
    """Start each program in a group of its own; if one cannot run, or they are not up in time, end them all and say why."""
    if _ours(folder):
        raise Plain("It is already running: `python run.py stop` ends it.")
    folder.mkdir(parents=True, exist_ok=True)
    started = {}
    for name, command in programs.items():
        with (folder / f"{name}.log").open("w") as log:
            process = subprocess.Popen(command, stdout=log, stderr=log, stdin=subprocess.DEVNULL, start_new_session=True, env=env)
        started[name] = process
    rows = {name: {"pid": process.pid, "began": _began(process.pid)} for name, process in started.items()}
    _write_note(folder, rows, db)
    began = time.monotonic()
    while time.monotonic() < began + settle or not is_up():
        if time.monotonic() > began + settle + most:
            stop(folder)
            raise Plain("The server did not answer: nothing runs now.")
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


def _listens(port):
    try:
        socket.create_connection(("127.0.0.1", port), timeout=0.5).close()
    except OSError:
        return False
    return True


def _start(args, env):
    if not (env.get(KEY_NAME) or "").strip():
        raise Plain(f"No Sarvam key was found: put yours into the environment as {KEY_NAME} and run this again.")
    agent_name(env)
    from server.close import must_answer  # LiveKit is only needed here

    if not _ours(RUN):
        asyncio.run(must_answer(livekit(env)))
    db = args.db or DB
    proxy = ["--behind-a-proxy"] if args.behind_a_proxy else []
    leads = ["--help-site", args.help_site] if args.help_site else []
    both = ["--db", str(db), "--limit", str(args.limit), *as_options(limits_of(args))]
    here = [sys.executable, "-m"]
    start(
        {
            "server": [*here, "server", "--port", str(args.port), *proxy, *leads, *both],
            "worker": [*here, "worker", *both],
        },
        RUN,
        db=db,
        is_up=lambda: _listens(args.port),
    )
    tell(f"It runs at http://127.0.0.1:{args.port}. To read with others, make a club: python -m server.club --help")


def _is_there(path):
    try:
        return path.exists()
    except PermissionError:  # whoever opens it is told so in a sentence
        return True


def _stop(args, env):
    known = args.db or _note(RUN)["db"]
    db = known or DB
    ended = stop(RUN)
    tell(f"Ended: {', '.join(ended)}." if ended else "Nothing was running.")
    if not known and not db.exists():
        return
    from server.close import close_calls

    _write_note(RUN, {}, db)  # until its calls are closed: a second `stop` must know it too
    if not _is_there(db):
        raise Plain(f"The store {db} is not there any more, so no call was closed. Give its new place with --db.")
    try:
        closed = asyncio.run(close_calls(livekit(env), db))
    except Plain as problem:
        raise Plain(f"Calls may still be open. {problem} Then run `python run.py stop` again.") from None
    (RUN / RUNNING).unlink()
    tell(f"Calls closed: {closed}.")


def main(argv=None, env=None):
    keep_files_private()
    parser = argparse.ArgumentParser(prog="python run.py", description="Start or stop the server and the worker.")
    commands = parser.add_subparsers(dest="command", required=True)
    for name, does in (("start", _start), ("stop", _stop)):
        command = commands.add_parser(name)
        command.set_defaults(does=does)
        command.add_argument("--db", type=Path, help="the app's one file; `stop` knows by itself which one was started")
        if name == "start":
            command.add_argument("--limit", type=float, required=True, help="the rupees the ledger may reach")
            command.add_argument("--port", type=int, default=PORT)
            command.add_argument("--behind-a-proxy", action="store_true", help="believe the last X-Forwarded-For about who comes")
            command.add_argument("--help-site", default="", help="the address of a site that says how the app is used; without it no page leads to one")
            add_limits(command)
    args = parser.parse_args(argv)
    return run_plainly(lambda: args.does(args, os.environ if env is None else env))


if __name__ == "__main__":
    sys.exit(main())
