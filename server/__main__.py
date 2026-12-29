"""`python -m server --limit RUPEES`: the server, on this machine only; whatever makes it public stands in front of it. It answers what is
asked in writing, which costs money; the limit is over everything the ledger holds.
"""

import argparse
import logging
import math
import os
import sys
import time
from functools import partial

from aiohttp import web

from book.languages import EVERYWHERE, LANGUAGES
from book.night import NIGHTS
from book.reading import Night
from book.sarvam import KEY_NAME, Plain, run_plainly, tell
from server.app import create_app
from server.calls import Calls
from server.db import open_db
from server.help_site import checked
from server.keeper import keepers_page
from server.limits import add_limits, limits_of
from server.live import Times
from server.settings import DB, PORT, agent_name, keep_files_private, keepers_word, livekit
from worker.written import written_answers

HOST = "127.0.0.1"
STOPPING = 0.5  # seconds that what is still being sent is given when the server is stopped


def _arguments(argv):
    parser = argparse.ArgumentParser(prog="python -m server", description="Run the server.")
    parser.add_argument("--limit", help="rupees: nothing is asked of Sarvam once the ledger's sum would pass them")
    parser.add_argument("--port", type=int, default=PORT)
    parser.add_argument("--db", default=DB, help="the app's SQLite file")
    parser.add_argument(
        "--behind-a-proxy", action="store_true", help="believe the last address in X-Forwarded-For; only where a proxy of yours writes it"
    )
    parser.add_argument("--help-site", default="", help="the address of a site that says how the app is used, like https://example.org/help/; without it no page leads to one")
    add_limits(parser)
    return parser.parse_args(argv)


def _rupees(text):
    try:
        limit = float(text)
    except (TypeError, ValueError):
        limit = 0.0
    if not 0 < limit < math.inf:
        raise Plain("Say with --limit how many rupees may be spent in all, for example --limit 20.")
    return limit


def _must_have_sarvams_key(env):
    if not (env.get(KEY_NAME) or "").strip():
        raise Plain(f"No Sarvam key was found: put yours into the environment as {KEY_NAME} and run this again.")


async def _in_the_loop(make_written, make_keeper, args, limits, about):
    """What answers in writing, and what reads scans, is made and used inside one running loop."""
    return create_app(written=make_written(), keeper=make_keeper(), db_path=args.db, limits=limits, behind_a_proxy=args.behind_a_proxy, **about)


def _say_which_nights(night):
    """To every reader a night of which one file is missing is as if there were none, and so is another book: whoever runs the server is told of it."""
    if not night.ready():
        return tell("No language has its sound on this machine yet, so nobody can choose one.")
    here = [str(one.number) for one in night.nights]
    tell(f"The nights that are here: {' and '.join(here)}.")
    if after := next((number for number in NIGHTS if number > len(here)), None):
        tell(f"Night {after} {_is_not_here(night.in_the_making(after).missing(night.whole_in()))}")
    for book in night.beside:
        gone = book.nights[0].missing(night.whole_in())
        tell(f"The book {book.book.key} {_is_not_here(gone) if gone else f'is here too: {len(book.nights)} of its nights.'}")


def _say_what_is_beside(night):
    """The same of each language that is offered beside those that everything is in: what lacks something in it is missed by its readers alone."""
    for code in night.offered:
        if code in EVERYWHERE:
            continue
        name = LANGUAGES[code].name
        if code not in night.ready():
            tell(f"{name} is offered, and nobody can choose it: Night 1 {_is_not_here(night.in_the_making(1).missing([code]))}")
            continue
        for book in night.books:
            theirs = next((one for one in night.for_reader(code).books if one.book is book.book), None)
            if theirs is None or len(theirs.nights) < len(book.nights):
                after = 1 if theirs is None else len(theirs.nights) + 1
                tell(f"In {name} night {after} of the book {book.book.key} {_is_not_here(book.in_the_making(after).missing([code]))}")
            else:
                tell(f"In {name} the book {book.book.key} is here too: {len(theirs.nights)} of its nights.")


def _is_not_here(gone):
    return f"is not here: {len(gone)} of its files {'is' if len(gone) == 1 else 'are'} missing, the first is {gone[0]}."


def _serve(args, env, night, times, written_answers, clock):
    calls, limit, limits = Calls(livekit(env), agent_name(env)), _rupees(args.limit), limits_of(args)
    help_site = checked(args.help_site)
    night = night or Night(offered=limits.offered())
    _must_have_sarvams_key(env)
    word = keepers_word(env)
    night.pictures()  # a table that is wrong is said here, and not to the first reader
    open_db(args.db, may_bring_over=True).close()  # one that cannot be used is said before anything has begun
    make_written = partial(written_answers, env, db_path=args.db, night=night, limit=limit, limits=limits, clock=clock)
    make_keeper = partial(keepers_page, word, key=env[KEY_NAME].strip(), night=night, limit=limit, limits=limits, clock=clock, behind_a_proxy=args.behind_a_proxy)
    _say_which_nights(night)
    _say_what_is_beside(night)
    if help_site:
        tell(f"Every page leads to the help at {help_site}.")
    tell("The keeper's page is here, for whoever has its word." if word else "There is no keeper's page: KEEPERS_WORD is not set.")
    try:
        web.run_app(
            _in_the_loop(make_written, make_keeper, args, limits, {"night": night, "calls": calls, "times": times, "clock": clock, "help_site": help_site}),
            host=HOST,
            port=args.port,
            shutdown_timeout=STOPPING,
            access_log=None,  # an address holds the club's link, which is the key to the club
            print=lambda _: tell(f"The server listens on http://{HOST}:{args.port}"),
        )
    except OSError as problem:
        raise Plain(f"The server cannot listen on port {args.port}: {problem.strerror}.") from None


def main(argv=None, env=None, night=None, times=Times(), written_answers=written_answers, clock=time.time):
    keep_files_private()
    args = _arguments(argv)
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(name)s: %(message)s")
    env = os.environ if env is None else env
    return run_plainly(lambda: _serve(args, env, night, times, written_answers, clock))


if __name__ == "__main__":
    sys.exit(main())
