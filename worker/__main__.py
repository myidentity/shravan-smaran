"""Svaram:  python -m worker --limit RUPEES [--db PATH] [--make-cards]

Waits until LiveKit calls it into a room by its name (AGENT_NAME). Hearing, answering and speaking cost money; the limit
is over everything the ledger holds; what a day may use up has options of its own (`--help`). Ends on SIGTERM or Ctrl-C.
"""

import argparse
import asyncio
import logging
import math
import os
import signal
import sys

from livekit.agents import AgentServer

from book.sarvam import Plain, client_from_environment, run_plainly
from server.db import open_db
from server.limits import add_limits, limits_of
from server.settings import DB, agent_name, keep_files_private, livekit
from worker import visit
from worker.asking import limit_of
from worker.smaran.maker import make_cards

ENDS_WITHIN = 3.0  # seconds that a job gets to leave its room
KIT_SPEAKS_UP = logging.INFO  # LiveKit's own lines of this process hold no words of a person: it hears nobody
FORCED_NAME = "LIVEKIT_AGENT_NAME_OVERRIDE"  # LiveKit's kit would take a name from here before the one it is given
KITS_OWN_MODELS = "LIVEKIT_AGENTS_PRELOAD_LOCAL_INFERENCE"  # some 450 MB of memory that nothing here uses


def _arguments(argv):
    parser = argparse.ArgumentParser(prog="python -m worker", description="Svaram, who hears and answers.")
    parser.add_argument("--limit", help="rupees: nothing is sent once the ledger's sum would pass them")
    parser.add_argument("--db", default=str(DB), help="the store's file, the same as the server's")
    parser.add_argument("--make-cards", action="store_true", help="make cards of what was read and said; no page shows them yet, and they cost money")
    add_limits(parser)
    return parser.parse_args(argv)


def _server(name, room_service):
    server = AgentServer(
        ws_url=room_service.url,
        api_key=room_service.key,
        api_secret=room_service.secret,
        num_idle_processes=1,
        load_threshold=math.inf,  # a busy machine is no reason to leave somebody without an answer
        shutdown_process_timeout=ENDS_WITHIN,
        host="127.0.0.1",
        port=0,
        setup_fnc=visit.prepare,
    )
    server.rtc_session(visit.visit, agent_name=name)
    return server


async def run_until_told(server, **how):
    loop = asyncio.get_running_loop()
    running = asyncio.create_task(server.run(**how))
    told = asyncio.Event()
    for number in (signal.SIGTERM, signal.SIGINT):
        loop.add_signal_handler(number, told.set)
    waiting = asyncio.create_task(told.wait())
    await asyncio.wait((running, waiting), return_when=asyncio.FIRST_COMPLETED)
    if told.is_set():
        await server.aclose()
    waiting.cancel()
    try:
        await running
    except Exception as problem:
        raise Plain(f"The worker stopped by itself ({type(problem).__name__}): could LiveKit be reached?") from None


async def _with(maker, running):
    """The making of cards belongs to no room, and so to no job of LiveKit's: it goes on here for as long as the worker runs."""
    making = asyncio.create_task(maker)
    try:
        await running
    finally:
        making.cancel()
        await asyncio.gather(making, return_exceptions=True)


def main(argv=None, env=None, run=run_until_told, maker=make_cards):
    keep_files_private()
    args = _arguments(argv)
    env = os.environ if env is None else env

    def start():
        limit = limit_of(args.limit)
        name, room_service = agent_name(env), livekit(env)
        client_from_environment(env)  # refuses in a plain sentence when there is no key
        open_db(args.db).close()  # so does this, and not the first job, whose log nobody reads
        os.environ.pop(FORCED_NAME, None)
        os.environ[KITS_OWN_MODELS] = "0"
        visit.hand_on(limit, limits_of(args), args.db)
        logging.basicConfig(level=logging.WARNING, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
        for logger in ("worker", "livekit.agents"):
            logging.getLogger(logger).setLevel(KIT_SPEAKS_UP)
        running = run(_server(name, room_service))
        asyncio.run(_with(maker(args.db, limit, limits_of(args)), running) if args.make_cards else running)

    return run_plainly(start)


if __name__ == "__main__":
    sys.exit(main())
