"""`python -m server.club`: makes a club and prints its two addresses. With `--ours`: makes the clubs of the app's own (`ours.py`) that are not there yet, and prints none.

The first is the club's link, for everybody. The second is the inviter's own: whoever opens it is the inviter. What
stands after its `#` is never sent to the server by a browser, so it is in no log.
"""

import argparse
import sys
import time

from book.reading import Night
from book.sarvam import Plain, run_plainly
from server.hour import hour_from
from server.names import clean_name
from server.ours import OURS
from server.settings import DB, PORT, keep_files_private
from server.store import Store


def _arguments(argv):
    parser = argparse.ArgumentParser(prog="python -m server.club", description="Make a club and print its two addresses.")
    parser.add_argument("--inviter", help="the name of who invites")
    parser.add_argument("--club", help="the club's name")
    parser.add_argument("--ours", action="store_true", help="make the clubs of the app's own on the shelf of clubs instead, once: those that are there already stay as they are")
    parser.add_argument("--hour", help="when it meets this evening in India's time, like 20:30; without it, no hour is shown")
    parser.add_argument("--address", default=f"http://127.0.0.1:{PORT}", help="where people reach the server")
    parser.add_argument("--db", default=DB, help="the app's SQLite file")
    args = parser.parse_args(argv)
    if args.ours and (args.inviter or args.club or args.hour):
        parser.error("--ours goes without --inviter, --club and --hour: nobody invites to them, and none of them meets")
    if not args.ours and not (args.inviter and args.club):
        parser.error("the following arguments are required: --inviter, --club")
    return args


def _make_ours(args, clock):
    store = Store(args.db)
    try:
        made = store.make_ours(OURS, clock())
    finally:
        store.close()
    print(f"Made {len(made)} of the app's own clubs: {', '.join(made)}." if made else "The app's own clubs are there already: nothing was made.")


def _make(args, night, clock):
    inviter, name, address = clean_name(args.inviter), clean_name(args.club), args.address.rstrip("/")
    if not inviter or not name:
        raise Plain("The inviter and the club each need a name.")
    if not address.startswith(("http://", "https://")):
        raise Plain("The address must begin with http:// or https://.")
    hour = None if args.hour is None else hour_from(args.hour, clock())
    store = Store(args.db)
    link, key = store.make_club(inviter, name, hour, night.first, clock())
    store.close()
    print(f"{address}/c/{link}")
    print(f"{address}/c/{link}#{key}")


def main(argv=None, night=None, clock=time.time):
    keep_files_private()
    args = _arguments(argv)
    return run_plainly(lambda: _make_ours(args, clock) if args.ours else _make(args, night or Night(), clock))


if __name__ == "__main__":
    sys.exit(main())
