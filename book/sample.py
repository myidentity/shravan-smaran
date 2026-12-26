"""Make the short sample of a night's sound: the same few lines, in English and then in Kannada. Free.

    python -m book.sample               (Night One: the one that is kept in git)
    python -m book.sample --night 2
    python -m book.sample --book hungry_stones

It is joined from lines that are recorded already.
"""

import argparse
import sys

from book.books import FIRST, add_book_arguments, chosen
from book.ledger import DATA
from book.sarvam import Plain, run_plainly, tell
from book.sound import RATE, join, samples_in, to_m4a, trimmed

SAMPLE = FIRST.folder / "sample.m4a"
SAMPLES = {
    (FIRST.key, 1): ("sample.m4a", range(268, 275)),  # his mother, ill, asks Shyam to do one thing more
    (FIRST.key, 2): ("night-02.sample.m4a", range(381, 387)),  # the lighthouse on its hill, and whom it is like
    ("hungry_stones", 1): ("sample.m4a", range(10023, 10026)),  # the river through the wood, and the palace alone above it
}
LANGUAGES_IN_IT = ("en", "kn")


def _joined(files, into):
    if not all(file.exists() for file in files):
        raise Plain("The sample is joined from recorded lines, and some are not there yet: run book.record first.")
    whole, _ = join([trimmed(samples_in(file.read_bytes())) for file in files])
    to_m4a(whole, into)
    tell(f"{into.name}: {len(whole) / RATE:.0f} seconds.")


def main(argv=None):
    parser = argparse.ArgumentParser(prog="python -m book.sample", description="Join the short sample of a night's sound.")
    add_book_arguments(parser)
    args = parser.parse_args(argv)

    def make():
        book, night = chosen(args)
        into, lines = SAMPLES[book.key, night]
        sounds = book.kept_in(DATA, "sound", night)
        _joined([sounds / language / f"{number:03d}.wav" for language in LANGUAGES_IN_IT for number in lines], book.folder / into)

    return run_plainly(make)


if __name__ == "__main__":
    sys.exit(main())
