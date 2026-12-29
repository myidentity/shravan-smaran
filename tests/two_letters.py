"""Two people of a club that writes, on two pretend phones, with the real Sarvam: it costs a few paise and takes about two minutes.

    python -m tests.two_letters --limit RUPEES --yes [--other hi]

It starts the app itself, on a new store. One, who reads in English, starts a club in the third way on the page and copies the invitation; the other opens it and
reads in Kannada, or with `--other hi` in Hindi. Both finish the night by eye. The first writes; the other reads it in her language with the writer's own words under it, and writes back; the
first reads that in hers. It measures "Send" to the letter standing on her own page, and to its standing on the other phone in that reader's language, and what a
letter cost. **It prints no word of a letter, and deletes its store.** Without `--yes` it says what it would do.
"""

import argparse
import json
import re
import signal
import sys
import time

from playwright.sync_api import sync_playwright

from book.ledger import LEDGER
from book.reading import Night
from book.sarvam import run_plainly, tell
from tests.page_alone_browser import scroll_to, seen
from tests.rig import Noted, the_app
from tests.starting_walk import Phone, takes_a_name

PORT = 8813
ASHA, MEERA = "Asha", "Meera"
HERS = "My grandmother walked round the tree too. I never asked her why."
THEIRS = {"kn": "ನನಗೂ ನಾಚಿಕೆ ಆಗುತ್ತಿತ್ತು. ಆದರೆ ಅಮ್ಮ ಹೇಳಿದರೆ ಹೋಗುತ್ತಿದ್ದೆ.", "hi": "मुझे भी शर्म आती थी। पर माँ कहतीं तो मैं चली जाती।"}
LETTERS, LATIN = {"kn": re.compile(r"[\u0c80-\u0cff]"), "hi": re.compile(r"[\u0900-\u097f]")}, re.compile(r"[A-Za-z]")
WITH = {"kn": "en,kn", "hi": "en,kn,hi"}  # the languages that the app is started with
ANSWER, STANDS, A_LETTER = 500, 2000, 0.01  # the goals: milliseconds from "Send" to her own page, to the other phone in her language; rupees a letter
MOST = 240  # seconds: a run ends itself


class Two:
    def __init__(self, browser, night, address, other="kn"):
        self.night, self.address, self.found, self.other = night, address, Noted(), other
        self.asha, self.meera = (Phone(browser, code, [ASHA, MEERA, HERS, THEIRS[other]]) for code in ("en", other))

    def go(self):
        invitation = self.she_starts_it()
        takes_a_name(self.meera, invitation, MEERA, ASHA)
        for phone in (self.asha, self.meera):
            phone.page.locator("main.writes").wait_for(timeout=8000)
            self.finishes_by_eye(phone)
        self.asha_writes()
        self.meera_reads_and_writes_back()

    def she_starts_it(self):
        asha = self.asha
        asha.open(f"{self.address}/club")
        asha.tap("start_own")
        asha.press("way", "letters")
        asha.tap("next")
        asha.press("add_name")
        asha.page.wait_for_timeout(850)
        asha.page.keyboard.type(MEERA)
        asha.page.keyboard.press("Enter")
        asha.tap("done")
        asha.page.fill("#her-name", ASHA)
        asha.tap("send")
        asha.page.locator(".to-copy").wait_for()
        asha.tap("copy")
        invitation = asha.copied()[1]
        asha.tap("to_our_club")
        asha.wait_until(lambda: asha.state() and asha.state()["you"], why="somebody of her club")
        assert (asha.state()["club"]["kind"], asha.state()["club"]["hour"]) == ("letters", None)
        return invitation

    def finishes_by_eye(self, phone):
        """From the club's page to her own book, the text screen by screen to the last line, and from the night's end back to the club."""
        page, last = phone.page, self.night.last
        phone.press("read_on")
        phone.is_in_the_book()  # it is read to her at once
        phone.press("read")
        phone.wait_until(lambda: seen(page), 8, "the text is there")
        page.wait_for_timeout(1300)  # each screen stands still for its second, the first one too: else she is looking ahead, and nothing counts as read
        while seen(page)[-1] < last:
            scroll_to(page, seen(page)[-1])
            page.wait_for_timeout(1300)
        phone.wait_until(lambda: phone.state()["you"]["furthest"] >= last, 20, "she has read the night to its end")
        page.locator("[data-press=to_letters]").scroll_into_view_if_needed()
        phone.press("to_letters")

    def asha_writes(self):
        asha, meera = self.asha, self.meera
        asha.page.locator("#letter").wait_for(timeout=8000)
        asha.page.fill("#letter", HERS)
        sent = time.monotonic()
        asha.press("letter_send")
        asha.page.locator(".letter.is-hers").wait_for(timeout=8000)
        self.measured("Send to her letter standing on her own page", time.monotonic() - sent - 0.85, ANSWER)  # the press itself waits 850 ms, as a finger would
        meera.page.locator("#letter").wait_for(timeout=8000)  # nobody had written when she finished: she stands where one is written
        meera.press("write_back")  # to the club's page, where the letter hangs by now
        meera.press("letters", 1)
        first = meera.page.locator(".letter").first
        first.locator(".as-written").wait_for(timeout=25_000)
        self.found.note("the first letter on the other phone, in her language, after Send (ms, she opened them herself)", f"{1000 * (time.monotonic() - sent):.0f}")
        reads, own = first.locator(".reads").inner_text(), first.locator(".as-written .own").inner_text()
        assert own == HERS, "the writer's own words stand under it as she wrote them"
        assert LETTERS[self.other].search(reads) and reads != own, "and over them the letter in her language"
        self.found.note("the first letter in the other language: letters, and Latin letters among them", f"{len(reads)}, {len(LATIN.findall(reads))}")

    def meera_reads_and_writes_back(self):
        asha, meera = self.asha, self.meera
        meera.press("write", 1)  # under the letters
        meera.page.locator("#letter").wait_for(timeout=8000)
        meera.page.fill("#letter", THEIRS[self.other])
        sent = time.monotonic()
        meera.press("letter_send")
        meera.page.locator(".letter.is-hers").wait_for(timeout=8000)
        self.measured("Send to her letter standing on her own page", time.monotonic() - sent - 0.85, ANSWER)
        hers = asha.page.locator(".letter", has=asha.page.locator(".as-written .own", has_text=THEIRS[self.other]))
        hers.wait_for(timeout=25_000)
        self.measured("Send to its standing on the other phone in that reader's language", time.monotonic() - sent - 0.85, STANDS)
        reads = hers.locator(".reads").inner_text()
        assert LATIN.search(reads) and not LETTERS[self.other].search(reads), "in English over her own words"
        self.found.note("the letter back in English: letters", len(reads))
        assert asha.errors == [] and meera.errors == [], "no fault on either page"

    def measured(self, what, seconds, goal):
        took = 1000 * seconds
        self.found.note(f"{what} (ms, goal {goal})", f"{took:.0f}{'' if took <= goal else ' OVER'}")


def _letters_paid(mark):
    """(how many requests, rupees) of the letters since this row of the ledger; a request has two rows, the last one says what it cost."""
    rows = [json.loads(row) for row in LEDGER.read_text(encoding="utf-8").splitlines()[mark:]]
    last = {row["request"]: row for row in rows if "letters" in row}
    return len(last), sum(row["rupees"] for row in last.values())


def main(argv=None):
    parser = argparse.ArgumentParser(prog="python -m tests.two_letters", description=__doc__.splitlines()[0])
    parser.add_argument("--limit", type=float, required=True, help="the rupees the ledger may reach")
    parser.add_argument("--other", choices=THEIRS, default="kn", help="the language in which the other one reads")
    parser.add_argument("--yes", action="store_true", help="really do it: it uses Sarvam's rupees")
    args = parser.parse_args(argv)
    if not args.yes:
        tell("Two pretend phones, about two minutes, two letters at about a third of a paisa each. Nothing was sent: add --yes.")
        return 0
    return run_plainly(lambda: _run(args))


def _too_long(*_):
    raise TimeoutError(f"the run was not over after {MOST} seconds")


def _run(args):
    signal.signal(signal.SIGALRM, _too_long)
    signal.alarm(MOST)
    mark = len(LEDGER.read_text(encoding="utf-8").splitlines()) if LEDGER.exists() else 0
    store = None
    try:
        with the_app("letters", PORT, args.limit, languages_of_clubs=WITH[args.other]) as db, sync_playwright() as playwright:
            store = db
            browser = playwright.chromium.launch()
            two = Two(browser, Night(offered=WITH[args.other].split(",")), f"http://127.0.0.1:{PORT}", args.other)
            try:
                two.go()
                time.sleep(1.5)  # the ledger's last rows
            except Exception as problem:
                tell(f"stopped: {type(problem).__name__}; places {two.asha.place()}, {two.meera.place()}; faults {len(two.asha.errors)}, {len(two.meera.errors)}")  # no word of a letter
                raise
            finally:
                signal.alarm(0)
                browser.close()
        requests, rupees = _letters_paid(mark)
        two.found.note(f"letters put into another language: requests, and rupees a letter (goal {A_LETTER})", f"{requests}, {rupees / 2:.4f}{'' if rupees / 2 <= A_LETTER else ' OVER'}")
        two.found.keep("letters")
        tell("Both letters went through.")
    finally:
        if store is not None:
            for file in (store, store.with_name(store.name + "-wal"), store.with_name(store.name + "-shm")):
                file.unlink(missing_ok=True)


if __name__ == "__main__":
    sys.exit(main())
