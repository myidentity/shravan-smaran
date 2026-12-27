"""One visit to the open evening on a pretend phone, with the real LiveKit and the real Sarvam. It costs about a rupee and three minutes.

    python -m tests.open_evening --voices FOLDER --limit RUPEES --yes
    python -m tests.open_evening --typed --limit RUPEES --yes

It starts the app itself, on a new store, and opens `/club` as somebody whom nobody knows yet: "Join now", the count, the end of the night read by the book, then the turns
of Leela, Arun and Dev, whom the app plays. One of them has a fact of the story wrong, and nothing here or there tells Svaram which: it must put it right by the book's line on her
screen. She asks Svaram one question aloud, ends the evening, and has the night's three cards at `/`. With `--typed` her phone gives no microphone, and she types the question. Without `--yes` it says what it would do.
`FOLDER` holds what she says, made with `book.say`: rounds-en (.wav).
"""

import argparse
import signal
import sqlite3
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from playwright.sync_api import sync_playwright

from book.reading import Night
from book.sarvam import run_plainly, tell
from tests.club_phone import ClubPhone
from tests.rig import HOME, Noted, open_rooms, the_app

PORT = 8812
COUNT = 5000  # milliseconds that the count takes
TYPED = "Why was Shyam ashamed to go round the banyan tree?"
RIGHT_LINES = 256, 257, 259  # with any of these the wrong fact is put right
BOOK, TURN, FACT, ANSWER, VISIT = 1500, 3000, 4000, 3000, 180_000  # milliseconds: the goals
MOST = 330  # seconds: a run ends itself
BLOCKS = "evening", "together", "alone", "cards"


class Visitor(ClubPhone):
    """Finds a button also by the words of the open evening and of the cards."""

    def word(self, key, **values):
        for block in BLOCKS:
            found = self.words[block]
            for part in key.split("."):
                found = found.get(part) if isinstance(found, dict) else None
            if found is not None:
                return found.format(**values) if isinstance(found, str) else found
        raise KeyError(key)


class Visit:
    def __init__(self, browser, voices, night, db):
        """`voices`: the folder of what she says, or None: she has no microphone."""
        self.night, self.db, self.found, self.types = night, db, Noted(), voices is None
        self.phone = Visitor(browser, "en", size=(390, 664), voices={} if self.types else {"rounds-en": voices / "rounds-en.wav"})
        self.turns = night.evening().turns

    def go(self, address):
        for step in (lambda: self.joins(address), self.hears_the_book, self.hears_the_three, self.types_it if self.types else self.asks, self.ends, self.has_her_cards):
            step()

    def joins(self, address):
        phone = self.phone
        phone.open(f"{address}/club")
        phone.sees(phone.word("not_real")[0])
        phone.is_clean()
        phone.tap("join")
        self.pressed = self.now()
        phone.wait_until(lambda: phone.place() == "room", why="the count runs")
        phone.sees(phone.word("played"))
        assert phone.open_microphones() == 0 and not phone.calls, "no microphone, and no call"

    def hears_the_book(self):
        phone = self.phone
        phone.wait_until(lambda: self.began("/sound/"), 15, "the book is heard")
        ((made_at,),) = self.stored("SELECT made_at FROM clubs WHERE kind = 'evening'")
        self.measured("the end of the count to the book's first sound", self.began("/sound/")[0] - (1000 * made_at + COUNT), BOOK)
        assert phone.state()["you"]["line"] >= self.night.evening().first
        assert self.rooms() == [] and not phone.calls, "while the book reads no call is open and no worker is there"
        phone.is_clean()

    def hears_the_three(self):
        """Every turn, one after the other; and where the book has it another way, its own line on her screen."""
        phone = self.phone
        for number, turn in enumerate(self.turns, 1):
            phone.wait_until(lambda number=number: len(self.of_the_three()) >= number, 90, f"turn {number} is heard")
            phone.page.locator(".says-it", has_text=turn.said["en"]).wait_for(timeout=3000)
            phone.sees(phone.word("played"))
            if number == 1:
                self.measured("the book's last word to Leela's first", self.of_the_three()[0] - self.silences()[0], TURN)
                assert phone.open_microphones() == 0, "she comes into the talk muted"
            phone.wait_until(lambda number=number: self.turns_over() >= number, 20, f"turn {number} is over")
            self.what_svaram_makes_of_it(number)
        assert len(self.facts()) == 1, self.written()

    def what_svaram_makes_of_it(self, number):
        """A fact is said within a few seconds, or never."""
        phone, before = self.phone, len(self.facts())
        over = self.silences()[-1]
        try:
            phone.wait_until(lambda: len(self.facts()) > before or len(self.of_the_three()) > number or phone.page.get_by_text(self.now_you()).count(), 16, "it is decided")
        except AssertionError:
            pass
        if len(self.facts()) == before:
            return self.found.note(f"turn {number}", "nothing was said to it")
        ((_, line, english),) = self.facts()
        phone.wait_until(lambda: self.heard(over) > 5, 10, "Svaram's voice")
        self.measured(f"turn {number}: its last word to Svaram's first", self.first_heard(over) - over, FACT)
        assert line in RIGHT_LINES, english
        phone.page.locator(".leaf", has_text=self.night.lines("en")[line]).first.wait_for(timeout=4000)
        self.found.note(f"turn {number}: put right with line {line}; on her screen", phone.page.locator(".board").first.inner_text().strip())
        phone.page.screenshot(path=HOME / "evening-put-right.png")

    def asks(self):
        phone = self.phone
        phone.sees(self.now_you(), timeout=30000)
        phone.is_clean()
        phone.tap("ask_svaram")
        phone.button("done").wait_for(timeout=6000)
        phone.page.wait_for_timeout(1500)  # until the ear is open
        end = phone.say("rounds-en")["to"]
        phone.button("done").click()
        self.is_answered(end)

    def types_it(self):
        """The phone says no, the field stands there, and her words go to Svaram's place in the call."""
        phone = self.phone
        phone.sees(self.now_you(), timeout=30000)
        phone.ask_js("() => Object.assign(window.__phone, {refuse: true})")
        phone.tap("talk")
        field = phone.page.locator(".evening-talk textarea")
        field.wait_for(timeout=6000)
        phone.sees(phone.word("no_mic.refused")[0])
        phone.is_clean()
        field.fill(TYPED)
        phone.page.screenshot(path=HOME / "evening-typed.png")
        phone.page.wait_for_timeout(850)
        sent = self.now()
        field.press("Enter")
        field.wait_for(state="detached", timeout=8000)
        self.found.note("from Enter until Svaram had taken it (ms)", round(self.now() - sent))
        self.is_answered(sent)
        assert phone.open_microphones() == 0 and [row[2] for row in self.written() if row[0] == "question"] == [TYPED]
        assert not any("ashamed to go" in text for text in phone.sent), "no word of it to the server"

    def is_answered(self, asked):
        phone = self.phone
        phone.wait_until(lambda: self.heard(asked) > 5, 20, "Svaram answers")
        self.measured("the end of her question to Svaram's first word", self.first_heard(asked) - asked, ANSWER)
        phone.wait_until(lambda: self.quiet_for() > 1500, 30, "Svaram has finished")
        self.found.note("the answer", [row for row in self.written() if row[0] == "answer"][-1][2])
        self.found.note("on her screen", phone.page.locator(".board").first.inner_text().strip())

    def ends(self):
        phone = self.phone
        phone.tap("end")
        self.measured("the whole visit", self.now() - self.pressed, VISIT)
        phone.wait_until(lambda: phone.place() == "ended", why="the night's end")
        phone.wait_until(lambda: self.rooms() == [], 10, "the room is closed")
        assert phone.open_microphones() == 0
        phone.is_clean()

    def has_her_cards(self):
        phone = self.phone
        phone.tap("see")
        phone.page.wait_for_url(lambda url: url.endswith(":%d/" % PORT))
        phone.page.locator(".keep").wait_for(timeout=8000)
        ((her, line, furthest),) = self.stored("SELECT people.id, line, furthest FROM people JOIN clubs ON clubs.id = people.club WHERE alone = 1")
        assert self.stored("SELECT count(*) FROM my_cards WHERE person = ? AND card IS NOT NULL", her) == [(3,)]
        assert (line, furthest) == (self.night.first, self.night.first - 1), "her own book has not begun"
        assert not phone.errors, phone.errors
        ((used,),) = self.stored("SELECT COALESCE(SUM(used), 0) FROM minutes")
        self.found.note("minutes in calls, Svaram's too, as the server counted them", round(used, 2))

    # What is seen of it

    def stored(self, sql, *values):
        with sqlite3.connect(self.db) as store:
            return store.execute(sql, values).fetchall()

    def written(self):
        return self.stored("SELECT kind, line, english FROM said ORDER BY id")

    def facts(self):
        return [row for row in self.written() if row[0] == "fact"]

    def turns_over(self):
        return self.stored("SELECT turn FROM clubs WHERE kind = 'evening'")[0][0]

    def rooms(self):
        with ThreadPoolExecutor(1) as aside:  # the browser's driver has a loop of its own in this thread
            return aside.submit(open_rooms, self.db).result()

    def now_you(self):
        return self.phone.word("now_you").split(". ")[0]

    def now(self):
        return self.phone.ask_js("() => performance.timeOrigin + performance.now()")

    def began(self, source):
        return self.phone.ask_js("source => window.__phone.began.filter(({ src }) => src?.startsWith(source)).map(({ at }) => at)", source)

    def of_the_three(self):
        """When each sound of theirs began: from its address, or as the page holds it already (a blob's address has the whole of another in it)."""
        return sorted(self.began("/evening-sound/") + self.began("http"))

    def silences(self):
        """When the book, or one of the three, fell silent."""
        after = self.began("/sound/")[0]
        return self.phone.ask_js("after => window.__phone.silenced.filter(({ at, book }) => book && at > after).map(({ at }) => at)", after)

    def heard(self, since):
        return self.phone.ask_js("since => window.__phone.heard(since).length", since)

    def first_heard(self, since):
        return self.phone.ask_js("since => window.__phone.heard(since)[0]", since)

    def quiet_for(self):
        return self.phone.ask_js("() => performance.timeOrigin + performance.now() - (window.__phone.heard(0).at(-1) ?? 0)")

    def measured(self, what, took, goal):
        self.found.note(f"{what} (ms, goal {goal})", f"{took:.0f}{'' if took <= goal else ' OVER'}")


def main(argv=None):
    parser = argparse.ArgumentParser(prog="python -m tests.open_evening", description=__doc__.splitlines()[0])
    parser.add_argument("--voices", type=Path, help="the folder with what she says; not needed with --typed")
    parser.add_argument("--typed", action="store_true", help="her phone gives no microphone, and she types her question")
    parser.add_argument("--limit", type=float, required=True, help="the rupees the ledger may reach")
    parser.add_argument("--yes", action="store_true", help="really do it: it uses LiveKit's minutes and Sarvam's rupees")
    args = parser.parse_args(argv)
    if not args.typed and args.voices is None:
        parser.error("she says her question: --voices, or --typed")
    if not args.yes:
        tell("One pretend phone, about three minutes: some six LiveKit minutes and about a rupee and a half at Sarvam. Nothing was sent: add --yes.")
        return 0
    return run_plainly(lambda: _visit(args))


def _too_long(*_):
    raise TimeoutError(f"the run was not over after {MOST} seconds")


def _visit(args):
    signal.signal(signal.SIGALRM, _too_long)
    signal.alarm(MOST)
    with the_app("visit", PORT, args.limit) as db, sync_playwright() as playwright:
        browser = playwright.chromium.launch(args=["--autoplay-policy=document-user-activation-required"])
        visit = Visit(browser, None if args.typed else args.voices, Night(), db)
        try:
            visit.go(f"http://127.0.0.1:{PORT}")
        except Exception:
            visit.phone.page.screenshot(path=HOME / "stopped-visit.png")
            tell(f"place {visit.phone.place()}, errors {visit.phone.errors}; written down: {visit.written()}")
            raise
        finally:
            signal.alarm(0)
            browser.close()
    visit.found.keep("visit")
    tell("The whole visit went through.")


if __name__ == "__main__":
    sys.exit(main())
