"""Make the short sample of a night's sound: the same few lines, in English and then in Kannada. Free.

    python -m book.sample               (Night One: the one that is kept in git)
    python -m book.sample --night 2

It is joined from lines that are recorded already.
"""

import argparse
import sys

from book.cut import FOLDER, name_of
from book.ledger import DATA
from book.night import add_night_argument
from book.sarvam import Plain, run_plainly, tell
from book.sound import RATE, join, samples_in, to_m4a, trimmed

SAMPLE = FOLDER / "sample.m4a"
SAMPLES = {
    1: (SAMPLE, range(268, 275)),  # his mother, ill, asks Shyam to do one thing more
    2: (FOLDER / "night-02.sample.m4a", range(381, 387)),  # the lighthouse on its hill, and whom it is like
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
    add_night_argument(parser)
    night = parser.parse_args(argv).night
    into, lines = SAMPLES[night]
    sounds = DATA / "sound" / name_of(night)
    return run_plainly(lambda: _joined([sounds / language / f"{number:03d}.wav" for language in LANGUAGES_IN_IT for number in lines], into))


if __name__ == "__main__":
    sys.exit(main())
