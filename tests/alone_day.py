"""One day of somebody who reads alone, and the next one, on a pretend phone, with the real LiveKit and the real Sarvam. It costs about three rupees and
six minutes for each language.

    python -m tests.alone_day --voices FOLDER --limit RUPEES --language en --yes

It starts the app itself, on a new store, and opens the bare address: she listens, asks aloud, goes on, asks aloud once more, changes to reading,
scrolls, asks in writing, has the answer said, asks aloud by eye, closes the page, opens it again and goes on at the same sentence. Then she hears the
last sentences, gets the night's cards, forgets one and remembers one. The app is stopped, and started again with a server whose clock is a day ahead: what
she forgot, what she left and what she asked have come back, and one of each is read to her. Then she begins Night Two, by ear, and asks aloud about what it has just told. Without `--yes`
it says what it would do. `FOLDER` holds what she says, made with `book.say`: ill-en, banyan-en, better-en, ill-kn, bayo-kn, and those of `SPOKEN` (.wav).
"""

import argparse
import sqlite3
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from playwright.sync_api import sync_playwright

from book.languages import BESIDE, EVERYWHERE
from book.reading import Night
from book.sarvam import run_plainly, tell
from tests.hand import FORGOT, REMEMBERED, Hand
from tests.page_alone_browser import hold, let_go, scroll_to, seen
from tests.phone import Phone, words_in
from tests.rig import HOME, Noted, another_day, open_rooms, the_app

PORT = 8834
ILL = 257  # "Malaria had been clinging to her constantly": what she asks about has been read by then
TREE = 258  # "one must make 108 rounds of the banyan tree"
SAYS = {"en": ("ill-en", "banyan-en", "better-en"), "kn": ("ill-kn", "bayo-kn", "ill-kn"), "hi": ("ill-hi", "banyan-hi", "ill-hi")}  # by ear, by ear, by eye
TYPES = {
    "en": ("How many times does one have to go round the tree?", "What is his mother ill with?", "Who called Shyam?"),
    "kn": ("ಮರವನ್ನು ಎಷ್ಟು ಸಲ ಸುತ್ತಬೇಕು?", "ಅವನ ತಾಯಿಗೆ ಏನು ಕಾಯಿಲೆ?", "ಶ್ಯಾಮನನ್ನು ಯಾರು ಕರೆದರು?"),
    "hi": ("पेड़ के कितने चक्कर लगाने होते हैं?", "उसकी माँ को क्या बीमारी है?", "श्याम को किसने बुलाया?"),
}
IN_TWO = {"en": "wedding-en", "kn": "wedding-kn", "hi": "wedding-hi"}  # what she asks aloud in Night Two
SPOKEN = {"wedding-en": "Where is the wedding to take place?", "wedding-kn": "ಮದುವೆ ಎಲ್ಲಿ ನಡೆಯಬೇಕಾಗಿತ್ತು?", "ill-hi": "उसकी माँ को क्या बीमारी है?", "banyan-hi": "बरगद का पेड़ क्या होता है?", "wedding-hi": "शादी कहाँ होनी थी?"}
WEDDING = 360  # "We all had to go from Palgad to Ratnagiri": the line before it says where the wedding is
ABOUT, AT_MOST = 3, 5  # rupees: a day and the next without Night Two cost 1.77 and 2.27; a question aloud costs 0.4 with everything that belongs to it, and is written twice at most
LAST_ONES = 10  # so many sentences before the end she begins to listen again
SOUND, WORD, WRITTEN, OF_A_CARD = 1000, 3000, 4000, 1500  # milliseconds: the goals
STILL = 5  # seconds without a change, after which nothing more of hers is asked again


class Day:
    def __init__(self, browser, language, voices, night, db):
        self.language, self.night, self.db, self.found = language, night, db, Noted()
        self.phone = Phone(browser, language, size=(390, 664), voices={name: voices / f"{name}.wav" for name in (*SAYS[language], IN_TWO[language])})

    def go(self, address):
        first, second, by_eye = SAYS[self.language]
        self.address = address
        self.begins()
        self.asks_aloud("first call", first)
        self.goes_on()
        self.asks_aloud("second call", second)
        self.goes_on()
        self.reads()
        self.asks_in_writing()
        self.asks_aloud_by_eye(by_eye)
        self.comes_back()
        self.hears_the_end()
        self.gets_her_cards()
        self.leaves()

    # What she does

    def tap(self, name, value=None):
        more = f'[data-value="{value}"]' if value else ""
        button = self.phone.page.locator(f'button[data-press="{name}"]{more}').first
        button.wait_for(timeout=6000)
        self.phone.page.wait_for_timeout(850)  # a button that has just come takes no press at first
        button.click(timeout=5000)

    def begins(self):
        self.phone.open(self.address)
        self.tap("begin", "ear")
        self.sounds("the first press to the book's first sound", "/sound/")
        self.until(lambda: self.her is not None and self.her["line"] >= ILL, 40, "the book has come to what she asks about")
        assert self.rooms() == [], "no call while the book is read"

    def asks_aloud(self, which, voice):
        self.tap("ask")
        said = self.says(voice)
        self.until(lambda: self.heard(said["to"]) > 5, 20, f"Svaram answers {voice}")
        first = self.phone.ask_js("since => window.__phone.heard(since)[0]", said["to"])
        self.measured(f"{which}: the end of the spoken question to the first word", first - said["to"], WORD)
        self.where_it_went(said["to"], first)
        self.until(lambda: self.quiet_for() > 1200, 30, "Svaram has finished")
        self.found.note(f"{which}: {voice} is told", self.shown(".answer"))

    def goes_on(self, source="/sound/"):
        line = self.her["line"]
        self.tap("go_on")
        self.sounds("And then? to the book's first sound", source)
        self.is_at(line)
        assert self.phone.open_microphones() == 0
        self.until(lambda: self.rooms() == [], 10, "her call is closed when the book goes on")

    def reads(self):
        self.tap("read")
        line = self.her["line"]
        self.until(lambda: seen(self.phone.page) and seen(self.phone.page)[0] == line, 4, "the text opens with her sentence at the top")
        assert not self.phone.book()["playing"], "the book falls silent"
        while self.her["furthest"] < TREE + 4:
            scroll_to(self.phone.page, seen(self.phone.page)[-1])
            self.phone.page.wait_for_timeout(1300)
        assert self.her["furthest"] == seen(self.phone.page)[-1], "she has read what stands on her screen, and no more"

    def asks_in_writing(self):
        page, top = self.phone.page, seen(self.phone.page)[0]
        self.tap("ask")
        self.tap("type")
        for asked in TYPES[self.language]:
            page.locator("textarea").fill(asked)
            self.tap("send")
            self.answer_is_there(f"in writing, {asked}", self.pressed())
            if page.locator('button[data-press="hear_it"]').count():
                break
            self.tap("type")  # the book's own line alone, or a fixed sentence, has nothing to hear: she asks something else
        self.until(lambda: self.rooms() == [], 10, "a question in writing needs no call: the one of the press that led here is closed")
        self.tap("hear_it")
        self.sounds("Hear it to the first sound", "/said/")
        page.wait_for_timeout(1500)
        self.tap("go_on")
        page.wait_for_timeout(600)
        assert seen(page)[0] == top, "the text stands where it stood"

    def asks_aloud_by_eye(self, voice):
        self.tap("ask")
        said = self.says(voice)
        self.answer_is_there("aloud by eye", said["to"])
        assert self.phone.open_microphones() == 0, "one press is one question"
        self.tap("go_on")
        self.until(lambda: self.rooms() == [], 10, "her call is closed when she has her answer")

    def comes_back(self):
        phone, line, furthest = self.phone, self.her["line"], self.her["furthest"]
        phone.page.close()
        phone.new_page()
        phone.open(self.address)
        self.until(lambda: phone.page.locator('button[data-press="go_on"]').count(), 6, "she can go on")
        shown, lines = phone.page.locator("#app").inner_text(), self.night.lines(self.language)
        assert lines[line] in shown and lines[line + 1] not in shown, "where were we: up to her place, and nothing later"
        self.tap("go_on")
        self.until(lambda: seen(phone.page) and seen(phone.page)[0] == line, 4, "the text opens at the same sentence")
        self.tap("listen_on")
        self.sounds("from reading to listening, to the first sound", "/sound/")
        self.is_at(line)
        assert self.her["furthest"] == furthest, "how far she may ask has not moved"

    def hears_the_end(self):
        """She reads on by eye, one screen after the other, and listens to the last sentences."""
        self.tap("read")
        page, last = self.phone.page, self.night.last
        self.until(lambda: seen(page), 4, "the text is there")
        while seen(page)[-1] < last - LAST_ONES:
            scroll_to(page, seen(page)[-1])
            page.wait_for_timeout(1300)
        scroll_to(page, last - LAST_ONES)
        page.wait_for_timeout(1300)
        self.tap("listen_on")
        self.sounds("the last sentences, to the first sound", "/sound/")
        self.until(lambda: self.her["furthest"] == last, 90, "she has heard the night to its end")

    @property
    def hand(self):
        return Hand(self.phone.page, self.language, self.night)

    def gets_her_cards(self):
        """Three: one forgotten, one remembered, one left."""
        one, two, three = self.night.cards()
        hand = self.hand
        hand.sees(hand.words["finished_night"].format(night=words_in(self.language)["alone"]["nights"][0]))
        self.found.note("the evening's cards", [card.question[self.language] for card in (one, two, three)])
        hand.turns_the_nights(one, 3, FORGOT)
        hand.turns_the_nights(two, 3, REMEMBERED)
        hand.sees(three.question[self.language])
        self.phone.page.wait_for_timeout(850)  # a button that has just come takes no press at first
        self.phone.page.locator("#app header button").first.click()

    def leaves(self):
        self.tap("leave")
        self.until(lambda: self.her["place"] == "door", 5, "she has left")
        with sqlite3.connect(self.db) as store:
            counted = store.execute("SELECT COALESCE(SUM(used), 0) FROM minutes").fetchone()[0]
        seconds = [end - began for began, end in self.phone.calls if end]
        assert len(seconds) == len(self.phone.calls), "every call of hers has ended"
        self.found.note("her calls (seconds)", [round(one, 1) for one in seconds])
        self.found.note("minutes in calls, Svaram's too: by her own line, and as the server counted them", [round(2 * sum(seconds) / 60, 2), round(counted, 2)])
        assert not self.phone.errors, self.phone.errors

    # The next day

    def the_day_after(self):
        """The forgotten card is back and the one that was left, not the remembered one; and what she asked the day before."""
        phone, (one, two, three) = self.phone, self.night.cards()
        phone.page.close()
        phone.new_page()
        phone.open(self.address)
        hand = self.hand
        phone.page.get_by_role("button", name=hand.words["label"]["cards_are_here"]).wait_for(timeout=10000)
        self.until(self.nothing_more_is_asked_again(), 60, "what was answered aloud has been asked once more")
        hand.press("tab_cards")
        came, done = [], phone.page.locator("#app").get_by_text(hand.words["all_done"])
        while True:
            done.or_(hand.button("show_it")).first.wait_for()  # the next card is drawn, or none is left
            if done.count():
                break
            came.append(phone.page.locator("#app h1").last.inner_text())
            theirs = next((card for card in (one, two, three) if hand.shows(card.question[self.language])), None)
            self.is_read_aloud(hand, "/card-sound/" if theirs else "/said/", "a card of the night" if theirs else "what she asked")
            hand.press("show_it")
            phone.page.wait_for_timeout(400)
            self.found.note("a card that came back", phone.page.locator("#app").inner_text().split("\n"))
            hand.press(REMEMBERED)
            phone.page.wait_for_timeout(400)
        questions = [" ".join(asked.split()) for asked in came]
        assert one.question[self.language] in questions and three.question[self.language] in questions, questions
        assert two.question[self.language] not in questions, "what she remembered stays away for three days"
        assert len(questions) > 2, "something that she asked has come back too"
        assert not phone.errors, phone.errors

    def goes_on_into_night_two(self):
        """From the first screen, by ear: the book begins at Night Two's first line, and Svaram answers from what it has told by then."""
        phone, two = self.phone, self.night.numbered(2)
        assert two, "Night Two is not here"
        phone.page.close()
        phone.new_page()
        phone.open(self.address)
        self.tap("go_on", "2")
        self.sounds("Begin, to Night Two's first sound", "/sound/2/")
        assert self.her["line"] >= two.first
        self.until(lambda: self.her["line"] >= WEDDING, 60, "the book has come to what she asks about")
        self.asks_aloud("a call in Night Two", IN_TWO[self.language])
        with sqlite3.connect(self.db) as store:
            kind, line = store.execute("SELECT kind, asks.line FROM questions JOIN asks ON asks.id = questions.ask ORDER BY questions.id DESC LIMIT 1").fetchone()
        assert WEDDING <= line < two.last, line
        self.found.note("a call in Night Two: what kind of answer, and at which line", [kind, line])
        self.goes_on()
        phone.page.close()
        assert not phone.errors, phone.errors

    def nothing_more_is_asked_again(self):
        """A function that says so: none is being asked at this moment, and for five seconds none has begun or ended. (One whose words she typed
        later is never asked again: the newer answer is its card's.)"""
        seen = [None, time.monotonic()]

        def quiet():
            with sqlite3.connect(self.db) as store:
                now = store.execute("SELECT COUNT(again), SUM(again = 'begun') FROM questions").fetchone()
            if now != seen[0]:
                seen[:] = now, time.monotonic()
            return not now[1] and time.monotonic() - seen[1] > STILL

        return quiet

    def is_read_aloud(self, hand, source, what):
        """Once for each kind."""
        key = next((key for key in ("read_it", "read_both", "read_them") if hand.button(key).count()), None)
        if f"{what}, read to her" in self.found or key is None:
            return
        hand.press(key)
        self.sounds(f"{what}, read to her: the first sound", source, OF_A_CARD)
        self.found.note(f"{what}, read to her", "yes")

    # What is seen of it

    @property
    def her(self):
        """Her row, as another reader of the store finds it."""
        with sqlite3.connect(self.db) as store:
            store.row_factory = sqlite3.Row
            return store.execute("SELECT * FROM people").fetchone()

    def rooms(self):
        with ThreadPoolExecutor(1) as aside:  # the browser's driver has a loop of its own in this thread
            return aside.submit(open_rooms, self.db).result()

    def until(self, what, seconds, why):
        self.phone.wait_until(what, seconds, why)

    def pressed(self):
        return self.phone.ask_js("() => window.__phone.taps.at(-1).at")

    def heard(self, since):
        return self.phone.ask_js("since => window.__phone.heard(since).length", since)

    def quiet_for(self):
        return self.phone.ask_js("() => performance.timeOrigin + performance.now() - (window.__phone.heard(0).at(-1) ?? 0)")

    def shown(self, what):
        return self.phone.page.locator(what).first.inner_text().strip()

    def says(self, voice):
        """With her finger on the press for as long as she speaks."""
        hold(self.phone.page)
        self.until(lambda: self.phone.open_microphones() == 1, 6, "her microphone is open")
        said = self.phone.say(voice)
        let_go(self.phone.page)
        return said

    def is_at(self, line):
        start, at = self.night.of(line).starts(self.language)[line], self.phone.book()["at"]
        assert start - 0.2 <= at <= start + 3, f"from the beginning of the sentence it stopped in: {at} s, not {start} s"

    def sounds(self, what, source, goal=SOUND):
        """From her last press to a sound from this address."""
        pressed = self.pressed()
        began = "([since, source]) => window.__phone.began.find(({ at, src }) => at >= since && src?.startsWith(source))?.at ?? null"
        self.until(lambda: self.phone.ask_js(began, [pressed, source]), 15, what)
        self.measured(what, self.phone.ask_js(began, [pressed, source]) - pressed, goal)

    def answer_is_there(self, how, since):
        self.phone.page.locator(".answer, .rests").first.wait_for(timeout=20000)
        self.measured(f"{how}: the question to its answer on the screen", self.phone.ask_js("() => performance.timeOrigin + performance.now()") - since, WRITTEN)
        for name, part in (("answer", ".answer"), ("the book's line", ".rests")):
            if self.phone.page.locator(part).count():
                self.found.note(f"{how}: {name}", self.shown(part))

    def where_it_went(self, end, first):
        with sqlite3.connect(self.db) as store:
            complete, decided = [1000 * at for at in store.execute("SELECT heard_at, answered_at FROM questions ORDER BY id DESC LIMIT 1").fetchone()]
        self.found.note("  until it was complete, decided, heard (ms)", [round(complete - end), round(decided - complete), round(first - decided)])

    def measured(self, what, took, goal):
        self.found.note(f"{what} (ms, goal {goal})", f"{took:.0f}{'' if took <= goal else ' OVER'}")


def main(argv=None):
    parser = argparse.ArgumentParser(prog="python -m tests.alone_day", description=__doc__.splitlines()[0])
    parser.add_argument("--voices", type=Path, required=True)
    parser.add_argument("--limit", type=float, required=True, help="the rupees the ledger may reach")
    parser.add_argument("--language", choices=sorted(SAYS), required=True)
    parser.add_argument("--yes", action="store_true", help="really do it: it uses LiveKit's minutes and Sarvam's rupees")
    args = parser.parse_args(argv)
    if not args.yes:
        tell(f"One pretend phone, about six minutes: some four LiveKit minutes, and about Rs {ABOUT}, at most Rs {AT_MOST}, at Sarvam. Nothing was sent: add --yes.")
        return 0
    return run_plainly(lambda: _day(args))


def _day(args):
    name = f"alone-{args.language}"
    with the_app(name, PORT, args.limit) as db, sync_playwright() as playwright:
        browser = playwright.chromium.launch(args=["--autoplay-policy=document-user-activation-required"])
        day = Day(browser, args.language, args.voices, Night(offered=(*EVERYWHERE, *BESIDE)).for_reader(args.language), db)
        try:
            day.go(f"http://127.0.0.1:{PORT}/")
            another_day(db, PORT, args.limit, days=1)
            day.the_day_after()
            day.goes_on_into_night_two()
        except Exception:
            day.phone.page.screenshot(path=HOME / f"stopped-{name}.png")
            tell(f"her: {dict(day.her or {})}, errors {day.phone.errors}")
            raise
        finally:
            browser.close()
    day.found.keep(name)
    tell("Both days went through.")


if __name__ == "__main__":
    sys.exit(main())
