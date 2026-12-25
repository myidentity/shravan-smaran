"""`python -m server`: the server, on this machine only; whatever makes it public stands in front of it."""

import argparse
import logging
import os
import sys

from aiohttp import web

from book.reading import Night
from book.sarvam import Plain, run_plainly, tell
from server.app import create_app
from server.calls import Calls
from server.live import Times
from server.minutes import Most, add_most
from server.settings import DB, PORT, agent_name, keep_files_private, livekit

HOST = "127.0.0.1"
STOPPING = 0.5  # seconds that what is still being sent is given when the server is stopped


def _arguments(argv):
    parser = argparse.ArgumentParser(prog="python -m server", description="Run the server of the book club.")
    parser.add_argument("--port", type=int, default=PORT)
    parser.add_argument("--db", default=DB, help="the app's SQLite file")
    add_most(parser)
    return parser.parse_args(argv)


def _serve(args, env, night, times):
    calls = Calls(livekit(env), agent_name(env))
    if not night.ready():
        tell("No language has its sound on this machine yet, so nobody can choose one.")
    app = create_app(night=night, db_path=args.db, calls=calls, times=times, most=Most(args.minutes_a_club, args.minutes_a_day))
    try:
        web.run_app(
            app,
            host=HOST,
            port=args.port,
            shutdown_timeout=STOPPING,
            access_log=None,  # an address holds the club's link, which is the key to the club
            print=lambda _: tell(f"The server listens on http://{HOST}:{args.port}"),
        )
    except OSError as problem:
        raise Plain(f"The server cannot listen on port {args.port}: {problem.strerror}.") from None


def main(argv=None, env=None, night=None, times=Times()):
    keep_files_private()
    args = _arguments(argv)
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(name)s: %(message)s")
    env = os.environ if env is None else env
    return run_plainly(lambda: _serve(args, env, night or Night(), times))


if __name__ == "__main__":
    sys.exit(main())
