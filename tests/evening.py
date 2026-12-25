"""One whole evening on two pretend phones, with the real LiveKit and the real Sarvam. It costs about a rupee and two minutes.

    python -m tests.evening --voices FOLDER --limit RUPEES --yes

It starts the app itself (AGENT_NAME, the LiveKit and the Sarvam keys come from the environment), makes a club, lets Rajesh listen in
English and Amma in Kannada, and measures. Without `--yes` it says what it would do. `FOLDER` holds what the two say, made with `book.say`:
room-en, room-kn, banyan-en, better-en, bayo-kn (.wav).
"""

import argparse
import asyncio
import json
import os
import re
import sqlite3
import subprocess
import sys
import time
from pathlib import Path

from playwright.sync_api import sync_playwright

import run
from book.ledger import DATA, LEDGER
from book.reading import Night
from book.sarvam import Plain, run_plainly, tell
from server.close import close_calls
from server.limits import Limits, as_options
from server.settings import livekit
from tests.phone import Phone

HOME = DATA / "rig"
PORT = 8811
BANYAN = 258  # "one must make 108 rounds of the banyan tree"
VOICES = {"en": ("room-en", "banyan-en", "better-en"), "kn": ("room-kn", "bayo-kn")}


def club(db, hour=None):
    """Made by the command, as anybody would: (the club's link, the inviter's own)."""
    command = [sys.executable, "-m", "server.club", "--inviter", "Rajesh", "--club", "Our family book club"]
    command += ["--address", f"http://127.0.0.1:{PORT}", "--db", str(db)] + (["--hour", hour] if hour else [])
    said = subprocess.run(command, capture_output=True, text=True, check=True).stdout
    addresses = re.findall(r"http\S+", said)
    return next(a for a in addresses if "#" not in a), next(a for a in addresses if "#" in a)


def ledger_since(mark):
    rows = [json.loads(row) for row in LEDGER.read_text(encoding="utf-8").splitlines()[mark:]]
    return list({row["request"]: row for row in rows}.values())  # a settled row replaces its first


def moments(db):
    """When the newest question was complete and when its answer was decided, in milliseconds since 1970."""
    with sqlite3.connect(db) as store:
        return [1000 * moment for moment in store.execute("SELECT heard_at, answered_at FROM questions ORDER BY id DESC LIMIT 1").fetchone()]


class Evening:
    def __init__(self, browser, voices, night, db):
        self.night, self.db, self.found = night, db, {}
        self.raj = Phone(browser, "en", voices={name: voices / f"{name}.wav" for name in VOICES["en"]})
        self.amma = Phone(browser, "kn", voices={name: voices / f"{name}.wav" for name in VOICES["kn"]})

    def note(self, what, value):
        self.found[what] = value
        tell(f"  {what}: {value}")

    def go(self, link, own):
        for step in (lambda: self.come_in(link, own), self.talk, self.start, self.pause, self.two_questions, self.her_question, self.leave):
            step()

    def come_in(self, link, own):
        raj, amma = self.raj, self.amma
        raj.open(own)
        raj.tap("language")
        raj.wait_until(lambda: raj.place() == "room", why="the inviter is in the room")
        amma.open(link)
        amma.tap("language")
        amma.sees(amma.words["invited"].format(name="Rajesh"))
        amma.tap("come_in")
        amma.page.get_by_label(amma.words["your_name"]).fill("Amma")
        amma.tap("come_in")
        amma.wait_until(lambda: amma.place() == "room", why="the guest is in the room")

    def talk(self):
        """Each presses "Talk", speaks, and the other's page shows who speaks and plays the voice."""
        for one, other, name, voice in ((self.raj, self.amma, "Rajesh", "room-en"), (self.amma, self.raj, "Amma", "room-kn")):
            one.tap("talk")
            one.button("stop").wait_for()
            other.wait_until(lambda: other.page.get_by_label(other.words["label"]["mic_on"].format(name=name)).count(), 15, f"{name}'s microphone is seen")
            said = one.say(voice)
            shown = other.words["label"]["speaking"].format(name=name)
            other.wait_until(lambda: other.page.get_by_label(shown).count(), 5, shown)
            other.wait_until(lambda: other.ask_js("since => window.__phone.heard(since).length", said["from"]) > 10, 5, f"{name} is heard")
            first = other.ask_js("since => window.__phone.heard(since)[0]", said["from"])
            self.note(f"{name} speaks, the other hears it after (ms)", round(first - said["from"]))
        assert self.amma.open_microphones() == 1, "her microphone is still open when the story starts"

    def start(self):
        raj, amma = self.raj, self.amma
        raj.tap("start_story")
        raj.sees(raj.words["starting_you"])
        amma.sees(amma.words["starting"].format(name="Rajesh"))
        for phone in (raj, amma):
            phone.wait_until(lambda: (phone.book() or {}).get("playing"), 10, "the book is heard")
            assert phone.book()["src"] == f"/sound/{phone.language}.m4a"
            assert phone.open_microphones() == 0, "the move closed the microphone"
        for _ in range(4):
            for phone in (raj, amma):
                self.marked_line_is_the_one_heard(phone)
            raj.page.wait_for_timeout(900)
        before = self.line_of(amma, "Rajesh")
        amma.wait_until(lambda: self.line_of(amma, "Rajesh") > before, 12, "his place moves on her page")

    def marked_line_is_the_one_heard(self, phone):
        starts, lines = self.night.starts(phone.language), self.night.lines(phone.language)
        at, shown = phone.ask_js("() => [window.__phone.book().at, document.querySelector('[aria-current=\"true\"]').innerText]")
        near = {max(n for n, start in starts.items() if start <= max(at + shift, 0)) for shift in (-0.3, 0, 0.3)}
        assert any(shown.strip() and shown.strip() in lines[n] for n in near), f"{shown!r} is marked at {at:.1f} s"

    @staticmethod
    def line_of(phone, name):
        return next((person["line"] for person in phone.state()["people"] if person["name"] == name), 0)

    def pause(self):
        amma = self.amma
        amma.tap("pause")
        amma.wait_until(lambda: amma.place() == "paused", why="she is paused")
        self.note("a tap on Pause to silence (ms)", self.tap_to_silence(amma))
        at = amma.book()["at"]
        amma.tap("and_then")
        amma.wait_until(lambda: amma.place() == "reading" and amma.book()["playing"], why="the book goes on")
        assert amma.book()["at"] <= at + 1, "from the beginning of the line it stopped in"

    @staticmethod
    def tap_to_silence(phone):
        phone.page.wait_for_timeout(200)  # the browser tells of it a moment later
        return phone.ask_js("() => { const p = window.__phone; return Math.round(10 * (p.silenced.filter(s => s.book).at(-1).at - p.taps.at(-1).at)) / 10 }")

    def ask(self, phone):
        phone.tap("ask")
        phone.page.get_by_label(phone.words["label"]["svaram_hears"]).first.wait_for(timeout=5000)
        self.note(f"{phone.language}: a tap on Ask to silence (ms)", self.tap_to_silence(phone))
        opened = phone.ask_js("() => window.__phone.asked.at(-1).at - window.__phone.taps.at(-1).at")
        self.note(f"{phone.language}: a tap to asking for the microphone (ms)", round(opened, 1))

    def answered(self, phone, voice, done):
        """Say it, wait for Svaram's first word; the words on the screen."""
        said = phone.say(voice)
        end = said["to"]
        if done:
            phone.button("done").click()
        phone.wait_until(lambda: phone.ask_js("since => window.__phone.heard(since).length", end) > 5, 15, f"Svaram answers {voice}")
        first = phone.ask_js("since => window.__phone.heard(since)[0]", end)
        self.note(f"{voice}: end of the question to Svaram's first word (ms, {'Done' if done else 'by itself'})", round(first - end))
        complete, decided = moments(self.db)
        self.note(f"{voice}: until the question was complete, decided, heard (ms)", [round(complete - end), round(decided - complete), round(first - decided)])
        phone.page.get_by_label(phone.words["label"]["only_you"]).first.wait_for(timeout=3000)
        words = phone.page.locator("[aria-live=polite]").last.inner_text().strip()
        self.note(f"{voice}: the answer", words)
        self.until_quiet(phone)
        return words

    @staticmethod
    def until_quiet(phone):
        phone.wait_until(lambda: phone.ask_js("() => performance.timeOrigin + performance.now() - (window.__phone.heard(0).at(-1) ?? 0)") > 1200, 25, "Svaram has finished")

    def two_questions(self):
        raj = self.raj
        raj.wait_until(lambda: raj.state()["you"]["line"] > BANYAN, 60, "the line with the banyan has been read to him")
        self.ask(raj)
        assert next(p["place"] for p in self.amma.state()["people"]) == "paused", "the other sees only that he paused"
        first = self.answered(raj, "banyan-en", done=False)
        assert raj.open_microphones() == 1, "the microphone stays open for a further question"
        second = self.answered(raj, "better-en", done=False)
        assert raj.words["svaram"]["held"] in second, "what comes later is held"
        assert raj.words["svaram"]["not_told"] not in first
        self.goes_on(raj)
        self.not_told_to(self.amma, first, second, "banyan")

    def her_question(self):
        self.ask(self.amma)
        words = self.answered(self.amma, "bayo-kn", done=True)
        self.goes_on(self.amma)
        self.not_told_to(self.raj, words)

    def goes_on(self, phone):
        line = phone.state()["you"]["line"]
        phone.tap("and_then")
        phone.wait_until(lambda: phone.place() == "reading" and phone.book()["playing"], why="the book goes on")
        start = self.night.starts(phone.language)[line]
        assert start - 0.2 <= phone.book()["at"] <= start + 2, "from the beginning of the line it stopped in"
        assert phone.open_microphones() == 0

    @staticmethod
    def not_told_to(other, *words):
        assert not any(piece in message for message in other.told for piece in words)

    def leave(self):
        for phone in (self.raj, self.amma):
            phone.tap("leave")
            phone.wait_until(lambda: phone.place() == "door", why="at the door")
        assert not self.raj.errors + self.amma.errors, self.raj.errors + self.amma.errors


def main(argv=None):
    parser = argparse.ArgumentParser(prog="python -m tests.evening", description=__doc__.splitlines()[0])
    parser.add_argument("--voices", type=Path, required=True)
    parser.add_argument("--limit", type=float, required=True, help="the rupees the ledger may reach")
    parser.add_argument("--yes", action="store_true", help="really do it: it uses LiveKit's minutes and Sarvam's rupees")
    args = parser.parse_args(argv)
    if not args.yes:
        tell("Two pretend phones, about two minutes: some five LiveKit minutes and about one rupee at Sarvam. Nothing was sent: add --yes.")
        return 0
    return run_plainly(lambda: _evening(args))


def _evening(args):
    HOME.mkdir(parents=True, exist_ok=True)
    db = HOME / f"evening-{int(time.time())}.db"
    here = [sys.executable, "-m"]
    today = as_options(Limits(rupees_a_day=args.limit))  # the ledger holds what was spent today already
    both = ["--db", str(db), "--limit", str(args.limit), *today]
    programs = {
        "server": [*here, "server", "--port", str(PORT), *both],
        "worker": [*here, "worker", *both],
    }
    mark = len(LEDGER.read_text(encoding="utf-8").splitlines()) if LEDGER.exists() else 0
    run.start(programs, HOME)
    began = time.monotonic()
    evening = None
    try:
        with sync_playwright() as playwright:
            browser = playwright.chromium.launch(args=["--autoplay-policy=document-user-activation-required"])
            evening = Evening(browser, args.voices, Night(), db)
            try:
                evening.go(*club(db))
            except Exception:
                for phone in (evening.raj, evening.amma):
                    phone.page.screenshot(path=HOME / f"stopped-{phone.language}.png")
                    tell(f"{phone.language}: place {phone.place()}, errors {phone.errors}")
                raise
            finally:
                browser.close()
    finally:
        run.stop(HOME)
        asyncio.run(close_calls(livekit(os.environ), db))
        rows = ledger_since(mark)
        tell(f"  seconds: {time.monotonic() - began:.0f}; rupees: {sum(row['rupees'] for row in rows):.2f}")
        for product in sorted({row["product"] for row in rows}):
            mine = [row for row in rows if row["product"] == product]
            tell(f"  {product}: {len(mine)} requests, Rs {sum(row['rupees'] for row in mine):.3f}")
    if not evening:
        raise Plain("The browser did not start.")
    (HOME / "evening.json").write_text(json.dumps(evening.found, ensure_ascii=False, indent=1), encoding="utf-8")
    tell("The whole evening went through.")


if __name__ == "__main__":
    sys.exit(main())
