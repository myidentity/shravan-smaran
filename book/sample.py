"""Make the one short sample of sound that is kept in git: the same few lines, in English and then in Kannada. Free.

    python -m book.sample

It is joined from lines that are recorded already.
"""

import sys

from book.cut import FOLDER
from book.ledger import DATA
from book.night import NIGHT
from book.sarvam import Plain, run_plainly, tell
from book.sound import RATE, join, samples_in, to_m4a, trimmed

SAMPLE = FOLDER / "sample.m4a"
LANGUAGES_IN_IT = ("en", "kn")
LINES = range(268, 275)  # his mother, ill, asks Shyam to do one thing more


def main():
    def make():
        files = [DATA / "sound" / NIGHT / language / f"{number:03d}.wav" for language in LANGUAGES_IN_IT for number in LINES]
        if not all(file.exists() for file in files):
            raise Plain("The sample is joined from recorded lines, and some are not there yet: run book.record first.")
        whole, _ = join([trimmed(samples_in(file.read_bytes())) for file in files])
        to_m4a(whole, SAMPLE)
        tell(f"{SAMPLE.name}: {len(whole) / RATE:.0f} seconds.")

    return run_plainly(make)


if __name__ == "__main__":
    sys.exit(main())
