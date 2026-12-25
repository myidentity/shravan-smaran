"""The app's server with a clock that is some days ahead, for a rig that wants to see tomorrow today. The app itself has no option for it.

    python -m tests.server_ahead DAYS [what `python -m server` takes]
"""

import sys
import time

from server.__main__ import main

A_DAY = 24 * 60 * 60


def ahead(days):
    return lambda: time.time() + days * A_DAY


if __name__ == "__main__":
    sys.exit(main(sys.argv[2:], clock=ahead(int(sys.argv[1]))))
