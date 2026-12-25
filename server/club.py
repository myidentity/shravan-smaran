"""`python -m server.club`: makes a club and prints its two addresses.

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
from server.settings import DB, PORT, keep_files_private
from server.store import Store


def _arguments(argv):
    parser = argparse.ArgumentParser(prog="python -m server.club", description="Make a club and print its two addresses.")
    parser.add_argument("--inviter", required=True, help="the name of who invites")
    parser.add_argument("--club", required=True, help="the club's name")
    parser.add_argument("--hour", help="when it meets this evening in India's time, like 20:30; without it, no hour is shown")
    parser.add_argument("--address", default=f"http://127.0.0.1:{PORT}", help="where people reach the server")
    parser.add_argument("--db", default=DB, help="the app's SQLite file")
    return parser.parse_args(argv)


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
    return run_plainly(lambda: _make(args, night or Night(), clock))


if __name__ == "__main__":
    sys.exit(main())
