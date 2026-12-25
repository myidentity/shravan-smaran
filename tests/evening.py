"""One evening of a club on two pretend phones, with the real LiveKit and the real Sarvam. It costs about two rupees and two minutes.

    python -m tests.evening --voices FOLDER --limit RUPEES --yes

It starts the app itself (AGENT_NAME, the LiveKit and the Sarvam keys come from the environment), makes a club, lets Rajesh listen in English and
Amma in Kannada until both have heard what the mother is ill with, and measures. He asks in private; then they stop and talk: he says an opinion,
and Svaram must be silent; she says a fact that is wrong, in Kannada (`--wrong-in en`: he says it, in English), and Svaram puts it right on both
screens, or its silence is written down and he says it once more; he asks Svaram; and "And then?" ends the talk. Without `--yes` it says what it
would do. `FOLDER` holds what the two say, made with `book.say`: ill-en, liked-en, wrong-kn, wrong-en, rounds-en (.wav).
"""

import argparse
import re
import signal
import sqlite3
import subprocess
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

from book.reading import Night
from book.sarvam import run_plainly, tell
from tests.club_phone import ClubPhone
from tests.rig import HOME, Noted, the_app

PORT = 8811
ILL = 257  # "Malaria had been clinging to her constantly"
RIGHT_LINES = 256, 257, 259  # with any of these the wrong fact is put right
VOICES = {"en": ("ill-en", "liked-en", "wrong-en", "rounds-en"), "kn": ("wrong-kn",)}
MOST = 300  # seconds: a run ends itself
FACT, ANSWER, SILENT = 4000, 3000, 10.0  # milliseconds: the goals; seconds: how long nothing may come after an opinion
PUT_RIGHT_WITHIN = 14.0


def club(db, hour=None):
    """Made by the command, as anybody would: (the club's link, the inviter's own)."""
    command = [sys.executable, "-m", "server.club", "--inviter", "Rajesh", "--club", "Our family book club"]
    command += ["--address", f"http://127.0.0.1:{PORT}", "--db", str(db)] + (["--hour", hour] if hour else [])
    said = subprocess.run(command, capture_output=True, text=True, check=True).stdout
    addresses = re.findall(r"http\S+", said)
    return next(a for a in addresses if "#" not in a), next(a for a in addresses if "#" in a)


class Evening:
    def __init__(self, browser, voices, night, db, wrong_in):
        self.night, self.db, self.found, self.wrong_in = night, db, Noted(), wrong_in
        self.raj = ClubPhone(browser, "en", voices={name: voices / f"{name}.wav" for name in VOICES["en"]})
        self.amma = ClubPhone(browser, "kn", voices={name: voices / f"{name}.wav" for name in VOICES["kn"]})
        self.both = self.raj, self.amma

    def go(self, link, own):
        for step in (
            lambda: self.come_in(link, own), self.start, self.asks_in_private, self.stop_and_talk, self.an_opinion, self.a_wrong_fact,
            self.ask_svaram, self.and_then, self.leave,
        ):  # fmt: skip
            step()

    def come_in(self, link, own):
        raj, amma = self.both
        raj.open(own)
        raj.tap("come_in")
        raj.wait_until(lambda: raj.place() == "room", why="the inviter is there")
        amma.open(link)
        amma.sees_word("invited", name="Rajesh")
        amma.page.get_by_label(amma.word("your_name")).fill("Amma")
        amma.tap("come_in")
        for phone in self.both:
            phone.wait_until(lambda phone=phone: phone.place() == "room", why="both are there")
            phone.sees(phone.word("all_here")[1])

    def start(self):
        raj, amma = self.both
        raj.tap("start_book")
        amma.sees_word("starts", name="Rajesh")
        for phone in self.both:
            phone.wait_until(lambda phone=phone: (phone.book() or {}).get("playing"), 10, "the book is heard")
            assert phone.book()["src"] == f"/sound/{phone.language}.m4a" and phone.open_microphones() == 0
        for phone in self.both:
            phone.wait_until(lambda phone=phone: phone.state()["you"]["line"] > ILL, 60, "both have heard what she is ill with")

    def asks_in_private(self):
        raj = self.raj
        raj.tap("ask_for_me")
        raj.wait_until(lambda: raj.open_microphones() == 1, 6, "his microphone is open")
        self.first_word("in private", raj, raj.say("ill-en")["to"], ANSWER)
        self.until_quiet(raj)
        private = raj.page.locator(".answer").first.inner_text().strip()
        self.found.note("in private, the answer", private)
        assert not any(private in message for message in self.amma.told), "nobody else is told"
        raj.tap("and_then")
        raj.wait_until(lambda: raj.place() == "reading" and raj.book()["playing"], why="the book goes on")

    def stop_and_talk(self):
        raj, amma = self.both
        raj.tap("stop_and_talk")
        amma.sees_word("wants_to_talk", name="Rajesh")
        assert amma.book()["playing"], "the book plays on under the invitation"
        amma.tap("join")
        for phone in self.both:
            phone.wait_until(lambda phone=phone: phone.place() == "room" and phone.state()["discussion"], why="both are in the talk")
            assert phone.open_microphones() == 0, "whoever comes in is muted"

    def opens(self, phone):
        phone.tap("talk")
        phone.button("mute").wait_for(timeout=6000)

    def an_opinion(self):
        raj = self.raj
        self.opens(raj)
        raj.page.wait_for_timeout(1500)  # until the ear is open
        end = raj.say("liked-en")["to"]
        self.stays_silent(raj, end)
        raj.tap("mute")
        assert self.written()[-1][:2] == ("remark", None), "it was heard and written down, and nothing was said to it"
        self.found.note("the opinion, as it was written down", self.written()[-1][2])

    def stays_silent(self, phone, since):
        phone.page.wait_for_timeout(1000 * SILENT)
        assert not phone.ask_js("since => window.__phone.heard(since).length", since), "Svaram spoke after an opinion"

    def a_wrong_fact(self):
        first = (self.amma, "wrong-kn") if self.wrong_in == "kn" else (self.raj, "wrong-en")
        if not self.is_put_right(*first) and self.wrong_in == "kn":
            assert self.is_put_right(self.raj, "wrong-en"), "in English it must be put right"

    def is_put_right(self, phone, voice):
        self.opens(phone)
        phone.page.wait_for_timeout(1500)
        end = phone.say(voice)["to"]
        try:
            phone.wait_until(lambda: self.facts(), PUT_RIGHT_WITHIN, "a fact is put right")
        except AssertionError:
            self.found.note(f"{voice}: SILENT; as it was written down", self.written()[-1])
            phone.tap("mute")
            return False
        self.first_word(voice, phone, end, FACT)
        ((_, line, english),) = self.facts()
        self.found.note(f"{voice}: put right with line {line}", english)
        assert line in RIGHT_LINES
        for one in self.both:
            quote = self.night.lines(one.language)[line]
            one.page.locator(".leaf", has_text=quote).first.wait_for(timeout=4000)
            self.found.note(f"{voice}: on the screen in {one.language}", one.page.locator(".board").first.inner_text().strip())
            one.page.screenshot(path=HOME / f"put-right-{one.language}.png")
            one.is_clean("Rajesh", "Amma", "Our family book club")
        self.until_quiet(phone)
        phone.tap("mute")
        return True

    def ask_svaram(self):
        raj = self.raj
        raj.tap("ask_svaram")
        raj.button("done").wait_for(timeout=6000)
        self.amma.sees_word("asks_svaram", name="Rajesh")
        raj.page.wait_for_timeout(1500)
        end = raj.say("rounds-en")["to"]
        raj.button("done").click()
        self.first_word("Ask Svaram", raj, end, ANSWER)
        self.until_quiet(raj)
        self.found.note("Ask Svaram, the answer", [row for row in self.written() if row[0] == "answer"][-1][2])

    def and_then(self):
        raj, amma = self.both
        raj.tap("and_then")
        raj.wait_until(lambda: raj.place() == "reading" and raj.book()["playing"], why="his book goes on")
        amma.sees_word("over.one_left")
        assert amma.open_microphones() == 0
        amma.tap("and_then")
        amma.wait_until(lambda: amma.place() == "reading" and amma.book()["playing"], why="and so does hers")

    def leave(self):
        for phone in self.both:
            phone.tap("label.back")
            phone.wait_until(lambda phone=phone: phone.place() == "door", why="out")
            assert not phone.errors, phone.errors
        with sqlite3.connect(self.db) as store:
            counted = store.execute("SELECT COALESCE(SUM(used), 0) FROM minutes").fetchone()[0]
        seconds = [end - began for phone in self.both for began, end in phone.calls if end]
        self.found.note("their calls (seconds)", [round(one) for one in seconds])
        self.found.note("minutes in calls, Svaram's too, as the server counted them", round(counted, 2))

    # What is seen of it

    def written(self):
        """What Svaram has written down of the talk: (kind, the line that settles it, in English)."""
        with sqlite3.connect(self.db) as store:
            return store.execute("SELECT kind, line, english FROM said ORDER BY id").fetchall()

    def facts(self):
        return [row for row in self.written() if row[0] == "fact"]

    def first_word(self, what, phone, end, goal):
        """From the end of what was said to Svaram's first word, on the phone of whoever said it: nobody else is speaking."""
        phone.wait_until(lambda: phone.ask_js("since => window.__phone.heard(since).length", end) > 5, 20, f"Svaram's voice, {what}")
        took = phone.ask_js("since => window.__phone.heard(since)[0]", end) - end
        self.found.note(f"{what}: from its end to Svaram's first word (ms, goal {goal})", f"{took:.0f}{'' if took <= goal else ' OVER'}")

    @staticmethod
    def until_quiet(phone):
        quiet = "() => performance.timeOrigin + performance.now() - (window.__phone.heard(0).at(-1) ?? 0)"
        phone.wait_until(lambda: phone.ask_js(quiet) > 1500, 30, "Svaram has finished")


def main(argv=None):
    parser = argparse.ArgumentParser(prog="python -m tests.evening", description=__doc__.splitlines()[0])
    parser.add_argument("--voices", type=Path, required=True)
    parser.add_argument("--limit", type=float, required=True, help="the rupees the ledger may reach")
    parser.add_argument("--wrong-in", choices=("kn", "en"), default="kn", help="in which language the wrong fact is said")
    parser.add_argument("--yes", action="store_true", help="really do it: it uses LiveKit's minutes and Sarvam's rupees")
    args = parser.parse_args(argv)
    if not args.yes:
        tell("Two pretend phones, about two minutes: some ten LiveKit minutes and about two rupees at Sarvam. Nothing was sent: add --yes.")
        return 0
    return run_plainly(lambda: _evening(args))


def _too_long(*_):
    raise TimeoutError(f"the run was not over after {MOST} seconds")


def _evening(args):
    signal.signal(signal.SIGALRM, _too_long)
    signal.alarm(MOST)
    with the_app("evening", PORT, args.limit) as db, sync_playwright() as playwright:
        browser = playwright.chromium.launch(args=["--autoplay-policy=document-user-activation-required"])
        evening = Evening(browser, args.voices, Night(), db, args.wrong_in)
        try:
            evening.go(*club(db))
        except Exception:
            for phone in evening.both:
                phone.page.screenshot(path=HOME / f"stopped-{phone.language}.png")
                tell(f"{phone.language}: place {phone.place()}, errors {phone.errors}")
            tell(f"written down: {evening.written()}")
            raise
        finally:
            signal.alarm(0)
            browser.close()
    evening.found.keep("evening")
    tell("The whole evening went through.")


if __name__ == "__main__":
    sys.exit(main())
