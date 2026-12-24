"""`python -m tests.server_process FOLDER ...`: the real server as a program of its own, reading the made-up night of
FOLDER instead of the book, with a short count. Everything that anything logs, down to the smallest, goes to stderr."""

import logging
import sys
from pathlib import Path

from book.reading import Night
from server.__main__ import main
from server.live import Times
from tests.made_night import PART

if __name__ == "__main__":
    logging.basicConfig(level=logging.DEBUG)
    folder = Path(sys.argv[1])
    night = Night(folder=folder / "texts", sounds=folder / "sounds", part=PART)
    sys.exit(main(sys.argv[2:], night=night, times=Times(count=0.3)))
