"""Somebody who reads alone, from one book into the other and back, on a pretend phone, with the real LiveKit and the real Sarvam: a question aloud in each. About one rupee and three minutes for each language.

    python -m tests.alone_two_books --voices FOLDER --limit RUPEES --language en --yes

It starts the app itself, on a new store. She begins "Shyam's Mother" by ear, asks aloud, goes on and leaves; opens "The Hungry Stones" from the shelf, begins it, asks aloud there, goes on and leaves; and opens the
first again, which goes on at her sentence. No line, no sound and no question of one is found in the other. Without `--yes` it says what it would do. `FOLDER` holds what she says, made with `book.say`: ill-en,
ill-kn, and those of `SPOKEN` (.wav). The Kannada was written by an AI, and no reader of Kannada has read it.
"""

import argparse
import sqlite3
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

from book.reading import Night
from book.sarvam import run_plainly, tell
from tests.alone_day import ILL, Day
from tests.phone import Phone
from tests.rig import HOME, Noted, the_app

PORT = 8835
FIRST, SECOND = "shyamchi_aai", "hungry_stones"
ON_THE_TRAIN = 10003  # "we met the gentleman on the train" is the first line, and what he looked like and how he spoke the next two
ASKS = {"en": ("ill-en", "train-en"), "kn": ("ill-kn", "train-kn")}  # in the first book, in the second
SPOKEN = {"train-en": "Whom did they meet on the train?", "train-kn": "ರೈಲಿನಲ್ಲಿ ಅವರು ಯಾರನ್ನು ಭೇಟಿಯಾದರು?"}
ABOUT, AT_MOST = 1, 2  # rupees: a question aloud costs 0.4 with everything that belongs to it, and is written twice at most
ITS_SOUND = f"/book/{SECOND}/sound/"


class TwoBooks(Day):
    def __init__(self, browser, language, voices, night, db):
        self.language, self.night, self.db, self.found = language, night, db, Noted()
        self.phone = Phone(browser, language, size=(390, 664), voices={name: voices / f"{name}.wav" for name in ASKS[language]})

    @property
    def her(self):
        """Her row, with her place in the book that she has open."""
        row = super().her
        there = self.in_the_second() if row and row["book"] == 2 else None
        return {**dict(row), **there} if there else row

    def in_the_second(self):
        with sqlite3.connect(self.db) as store:
            store.row_factory = sqlite3.Row
            row = store.execute("SELECT line, furthest, in_book FROM places WHERE book = 2").fetchone()
            return dict(row) if row else None

    def go(self, address):
        in_the_first, in_the_second = ASKS[self.language]
        self.address = address
        self.begins()
        self.asks_aloud("a call in the first book", in_the_first)
        assert self.asked_at() in range(ILL, 355), "it goes with her line in the first"
        self.goes_on()
        self.leaves_for_the_shelf()
        first = dict(self.her)
        self.opens(SECOND)
        self.tap("begin", "ear")
        self.sounds("Begin, to the second book's first sound", ITS_SOUND)
        self.until(lambda: self.her["line"] >= ON_THE_TRAIN, 60, "the second book has come to what she asks about")
        self.asks_aloud("a call in the second book", in_the_second)
        assert self.asked_at() in range(ON_THE_TRAIN, 10053), "and here with her line in the second"
        self.goes_on(ITS_SOUND)
        self.leaves_for_the_shelf()
        second = self.in_the_second()
        self.opens(FIRST)
        assert (self.her["line"], self.her["furthest"]) == (first["line"], first["furthest"]), "nothing that she read in the second moved her place in the first"
        self.tap("go_on")
        self.sounds("back in the first book, to its first sound", "/sound/")
        self.is_at(first["line"])
        assert self.in_the_second() == second, "nor the other way round"
        self.ends()

    def leaves_for_the_shelf(self):
        self.tap("pause")
        self.tap("leave")
        self.until(lambda: self.her["place"] == "door", 5, "she has left the book")

    def opens(self, book):
        self.tap("shelf")
        self.tap("open_book", book)
        self.until(lambda: self.her["book"] == (2 if book == SECOND else 1), 6, f"{book} is open")

    def asked_at(self):
        with sqlite3.connect(self.db) as store:
            kind, line = store.execute("SELECT kind, asks.line FROM questions JOIN asks ON asks.id = questions.ask ORDER BY questions.id DESC LIMIT 1").fetchone()
        self.found.note("what kind of answer, and at which line", [kind, line])
        return line

    def ends(self):
        with sqlite3.connect(self.db) as store:
            stops = [stop for (stop,) in store.execute("SELECT stop FROM asks ORDER BY id")]
        assert len(stops) == len(set(stops)) == 2, "each question stands in a pause of its own"
        self.phone.page.close()
        assert not self.phone.errors, self.phone.errors


def main(argv=None):
    parser = argparse.ArgumentParser(prog="python -m tests.alone_two_books", description=__doc__.splitlines()[0])
    parser.add_argument("--voices", type=Path, required=True)
    parser.add_argument("--limit", type=float, required=True, help="the rupees the ledger may reach")
    parser.add_argument("--language", choices=sorted(ASKS), required=True)
    parser.add_argument("--yes", action="store_true", help="really do it: it uses LiveKit's minutes and Sarvam's rupees")
    args = parser.parse_args(argv)
    if not args.yes:
        tell(f"One pretend phone, about three minutes: some two LiveKit minutes, and about Rs {ABOUT}, at most Rs {AT_MOST}, at Sarvam. Nothing was sent: add --yes.")
        return 0
    return run_plainly(lambda: _walk(args))


def _walk(args):
    name = f"two-books-{args.language}"
    with the_app(name, PORT, args.limit) as db, sync_playwright() as playwright:
        browser = playwright.chromium.launch(args=["--autoplay-policy=document-user-activation-required"])
        walk = TwoBooks(browser, args.language, args.voices, Night(), db)
        try:
            walk.go(f"http://127.0.0.1:{PORT}/")
        except Exception:
            walk.phone.page.screenshot(path=HOME / f"stopped-{name}.png")
            tell(f"her: {dict(walk.her or {})}, errors {walk.phone.errors}")
            raise
        finally:
            browser.close()
    walk.found.keep(name)
    tell("From one book into the other and back.")


if __name__ == "__main__":
    sys.exit(main())
