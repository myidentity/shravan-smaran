"""One person and the book, through all three parts: the real page, the real server and the real Svaram, with a made-up LiveKit and a made-up Sarvam.
She presses every step by hand, without a reload but where she closes the page and comes back: the same day, a day later, and eight days later."""

import json
import logging
import sqlite3
import time
from types import SimpleNamespace

import pytest

from server.live import Times
from tests.made_call import LIBRARY, running
from tests.made_night import FIRST, LAST, LINES
from tests.page_alone_browser import HELD, asks_aloud, but_for_the_third_place, everything, hold, let_go, scroll_to, seen, tap
from tests.page_browser import FONTS, _font, browser, until, wait_for  # noqa: F401
from tests.phone import of_night, words_in
from tests.stand_in import written
from tests.walk import KANNADA, LATIN, Lines
from tests.worker_stand_ins import Sarvam, looks, proof, purse_in, same, stands_on
from worker.written import WrittenAnswers

pytestmark = pytest.mark.browser
SECRET = "zibbledorf"  # a made-up word that she types: it may stand nowhere but with her
TYPED = f"{SECRET} <img src=x onerror=alert(1)>"
SAID = "Where is it?"
NEVER = {
    "en": "line lines room link pass club wait waiting tonight hour invited price others".split(),
    "kn": "ಸಾಲು ಕೋಣೆ ಲಿಂಕ್ ಕ್ಲಬ್ ಕಾಯಿರಿ ಗಂಟೆ ಬೆಲೆ".split(),
}
ANSWER = {"en": "He hid it under the mat.", "kn": "ಚಾಪೆಯ ಕೆಳಗೆ."}
A_DAY = 24 * 60 * 60


async def a_voice(text, language):
    """Half a second of silence, piece by piece."""
    for _ in range(5):
        yield SimpleNamespace(data=b"\0\0" * 2400)


class Clock:
    """The server's own, which a test turns on."""

    def __init__(self):
        self.ahead = 0.0

    def __call__(self):
        return time.time() + self.ahead


class Sarvams(Sarvam):
    """Answers every question alike, in the order that the requests come: a check tells its kind by what it is asked."""

    def __init__(self, code):
        super().__init__()
        self.code, self.later = code, False

    async def _check(self, **request):
        kinds = {"tells": proof(), "same": same(), "line": stands_on({5: 0.9})}
        usual = looks(later=0.9, told=0.1) if self.later else looks()
        self.asked_to_check.append(request)
        return await self._next([], next((kinds[name] for name in request["questions"] if name in kinds), usual))

    async def _write(self, **request):
        self.asked_to_write.append(request)
        into = "translate from English" in request["messages"][0]["content"] or "Answer in Kannada" in request["messages"][0]["content"]
        return await self._next([], written(ANSWER["kn" if into else "en"]))


class Alone:
    """The app, and the browser of one person."""

    def __init__(self, folder, night, browser, code):  # noqa: F811
        self.folder, self.code, self.clock, self.browser = folder, code, Clock(), browser
        self.sarvams, self.typed = {}, Sarvams(code)
        self.log = Lines()
        self.app = running(
            folder, night, lambda person: self.sarvams.setdefault(person, Sarvams(code)), times=Times(count=0.1, after_microphone=4.0, look_again=0.5),
            clock=self.clock, make_written=self._written,
        )  # fmt: skip
        self.night = night

    def _written(self, app):
        return WrittenAnswers(
            db_path=self.folder / "club.db", night=self.night, client=self.typed, purse=purse_in(self.folder), limits=app.limits,
            clock=self.clock, synthesize=a_voice,
        )  # fmt: skip

    def __enter__(self):
        logging.getLogger().addHandler(self.log)
        self.running = self.app.__enter__()
        self.context = self.browser.new_context(
            viewport={"width": 390, "height": 664}, locale=f"{self.code}-IN", has_touch=True, is_mobile=True, permissions=["microphone"],
            reduced_motion="reduce",
        )
        self.context.route("**/page/js/livekit.js", lambda route: route.fulfill(content_type="text/javascript", body=LIBRARY.read_text()))
        self.context.route(FONTS, _font)
        self.frames, self.problems = [], []
        return self

    def __exit__(self, *failure):
        self.context.close()
        self.app.__exit__(*failure)
        logging.getLogger().removeHandler(self.log)
        if not failure[0]:
            assert self.problems == []

    def open(self):
        page = self.context.new_page()
        page.on("pageerror", lambda problem: self.problems.append(str(problem)))
        page.on("websocket", lambda socket: socket.on("framereceived", self.frames.append) if socket.url.endswith("/ws") else None)
        page.add_init_script(WATCH_BOOK)
        page.set_default_timeout(6000)
        page.goto(self.running.address)
        page.wait_for_selector("button")
        self.is_hers(page)
        return page

    @property
    def her(self):
        """Her row, read by somebody else than the server."""
        with sqlite3.connect(self.folder / "club.db") as db:
            db.row_factory = sqlite3.Row
            rows = db.execute("SELECT people.* FROM people JOIN clubs ON clubs.id = people.club WHERE alone = 1").fetchall()
        assert len(rows) <= 1, "she is one person, however often she comes"
        return rows[0] if rows else None

    def asked_up_to(self):
        """How far each of her presses on a question may be told, in their order."""
        with sqlite3.connect(self.folder / "club.db") as db:
            return [line for (line,) in db.execute("SELECT line FROM asks ORDER BY id")]

    def questions(self):
        with sqlite3.connect(self.folder / "club.db") as db:
            return [text for (text,) in db.execute("SELECT heard FROM questions ORDER BY id")]

    def spent(self):
        """Every row of the ledger: what costs something stands there."""
        return (self.folder / "ledger.jsonl").read_text() if (self.folder / "ledger.jsonl").exists() else ""

    def is_hers(self, page, *names):
        """Nothing on the screen, or read out from it, speaks of others or of how it works, and it is all in her language. `names`: what her club is called."""
        words = but_for_the_third_place(everything(page), self.code)
        for one in ("English", "ಕನ್ನಡ", TYPED, SAID, *names):  # the languages' own names, and what she has said herself
            words = words.replace(one, "")
        found = [word for word in NEVER[self.code] if word in words.casefold().split()]
        assert not found, f"{found} in {words!r}"
        foreign = (LATIN if self.code == "kn" else KANNADA).findall(words)
        assert not foreign, f"{''.join(foreign)!r} in {words!r}"


WATCH_BOOK = """(() => {
  window.sounds = [];
  const play = HTMLMediaElement.prototype.play;
  HTMLMediaElement.prototype.play = function () { if (!sounds.includes(this)) sounds.push(this); return play.apply(this, arguments); };
  window.book = () => sounds.find((sound) => sound.currentSrc.includes("/sound/")) ?? new Audio();
})();"""


@pytest.fixture(params=["en", "kn"])
def alone(request, tmp_path, one_night, browser):  # noqa: F811
    """Of a book of which Milestone One alone is here: where Two is, it goes on by itself (`test_walk_night_two.py`, `test_walk_reads_on.py`)."""
    with Alone(tmp_path, one_night, browser, request.param) as app:
        yield app


def answered(page):
    page.wait_for_selector(".answer")
    return page.locator(".answer").first.inner_text()


def test_by_ear_to_the_last_line_with_a_question_aloud(alone):
    page = alone.open()
    assert alone.her is None, "opening the address makes nobody"
    tap(page, "begin", "ear")
    wait_for(page, lambda: alone.her and alone.her["line"] > FIRST)
    assert alone.running.call.svarams == {}, "no call while the book is read"
    tap(page, "ask")
    page.locator("[data-hold]").wait_for()
    assert page.evaluate("window.madeCall?.rooms.size ?? 0") == 0, "nor before she holds the press"
    hold(page)
    until(page, "window.madeCall?.rooms.size === 1")
    line = alone.her["line"]
    assert page.evaluate("text => madeCall.say(text)", SAID) == 1
    let_go(page)
    assert ANSWER[alone.code] in answered(page)
    alone.is_hers(page)
    asked, spent = alone.questions(), alone.spent()
    assert len(asked) == 1
    for _ in range(3):  # the room she sits in
        assert page.evaluate("text => madeCall.say(text)", "And who has eaten all the mangoes?") == 0, "no microphone is open between two holds"
        page.wait_for_timeout(700)
    assert ANSWER[alone.code] in answered(page) and alone.questions() == asked and alone.spent() == spent and len(alone.asked_up_to()) == 1, "it is no question, is in no store and costs nothing"
    hold(page)
    until(page, "document.querySelector('.open-now')")
    page.evaluate("text => madeCall.say(text)", SAID)
    page.wait_for_timeout(2500)
    assert page.locator(".is-held").count() == 1 and alone.questions() == asked, "she may think as long as her finger rests"
    let_go(page)
    wait_for(page, lambda: len(alone.questions()) == 2)
    page.locator(HELD).wait_for()
    assert ANSWER[alone.code] in answered(page)
    tap(page, "go_on")
    wait_for(page, lambda: alone.her["place"] == "reading")
    assert line <= alone.her["line"] <= line + 1, "from the beginning of the sentence it stopped in"
    wait_for(page, lambda: not alone.running.call.svarams, seconds=6)
    wait_for(page, lambda: alone.her["place"] == "ended", seconds=20)
    assert (alone.her["line"], alone.her["furthest"]) == (LAST, LAST)
    alone.is_hers(page)
    page.locator("#app").get_by_text(of_night(words_in(alone.code)["cards"]["finished_night"], words_in(alone.code))).wait_for()  # the night's cards come first
    page.wait_for_timeout(850)  # a button that has just come takes no press at first
    page.get_by_role("button", name=words_in(alone.code)["alone"]["label"]["back"]).click()
    tap(page, "restart")
    wait_for(page, lambda: alone.her["place"] == "reading" and alone.her["line"] <= FIRST + 1)
    assert alone.her["furthest"] == LAST, "from the beginning moves her place, not how far she may ask"


def test_by_eye_to_the_last_line_with_a_question_in_writing(alone):
    page = alone.open()
    tap(page, "begin", "eye")
    page.wait_for_timeout(1300)
    wait_for(page, lambda: alone.her["furthest"] == seen(page)[-1])
    alone.is_hers(page)
    tap(page, "ask")
    alone.is_hers(page)
    tap(page, "type")
    alone.is_hers(page)
    page.locator("textarea").fill(TYPED)
    tap(page, "send")
    assert ANSWER[alone.code] in answered(page)
    assert LINES[alone.code][5] in page.locator(".rests, .leaf").first.inner_text()
    assert TYPED in everything(page) and page.locator("#app .wall img, #app [onerror]").count() == 0
    alone.is_hers(page)
    assert alone.running.call.svarams == {} and alone.running.call.rooms == {}, "a question in writing needs none"
    tap(page, "hear_it")
    until(page, "sounds.some((sound) => sound.currentSrc.includes('/said/')) || Boolean(window.said)")
    tap(page, "go_on")
    while seen(page)[-1] < LAST:
        scroll_to(page, seen(page)[-1])
        page.wait_for_timeout(1300)
    wait_for(page, lambda: alone.her["furthest"] == LAST)
    assert not any(SECRET in line for line in alone.log.lines), "her words are in no log"
    assert not any(SECRET in frame for frame in alone.frames if json.loads(frame)["t"] != "written"), "nor in what the server says of her"


def test_i_have_read_this_far_said_while_she_is_listened_to_counts_for_what_she_then_asks(alone):
    """The server takes it from the text alone, and reads once, at the hold, how far a question may be told."""
    page = alone.open()
    page.set_viewport_size({"width": 390, "height": 520})
    tap(page, "begin", "eye")
    page.wait_for_timeout(1300)
    wait_for(page, lambda: alone.her["furthest"] == seen(page)[-1])
    before = alone.her["furthest"]
    scroll_to(page, LAST)
    page.locator('button[data-press="read_far"]').wait_for()
    first, last = seen(page)[0], seen(page)[-1]
    tap(page, "ask")
    page.locator("[data-hold]").wait_for()
    assert alone.her["furthest"] == before < last == LAST and alone.asked_up_to() == []
    tap(page, "read_far")
    wait_for(page, lambda: alone.her["furthest"] == LAST)
    hold(page)
    wait_for(page, lambda: alone.asked_up_to() == [LAST] and alone.her["place"] == "asking")
    assert (alone.her["line"], alone.her["furthest"]) == (first, LAST) and page.locator('button[data-press="read_far"]').count() == 0
    until(page, "window.madeCall?.rooms.size === 1 && document.querySelector('.open-now')")
    page.wait_for_timeout(1300)
    page.evaluate("text => madeCall.say(text)", SAID)
    let_go(page)
    assert ANSWER[alone.code] in answered(page)
    alone.is_hers(page)
    wait_for(page, lambda: alone.her["place"] == "text" and alone.running.call.rooms == {}, seconds=6)
    tap(page, "go_on")
    page.locator(".page").wait_for()
    assert seen(page)[0] == first and page.locator('button[data-press="read_far"]').count() == 0


def test_she_comes_back_the_same_day_a_day_later_and_after_eight_days(alone):
    page = alone.open()
    tap(page, "begin", "ear")
    wait_for(page, lambda: alone.her and alone.her["line"] >= FIRST + 2)
    tap(page, "pause")
    wait_for(page, lambda: alone.her["place"] == "paused")
    for days in (0, 1, 7):
        line, furthest = alone.her["line"], alone.her["furthest"]
        page.close()
        alone.clock.ahead += days * A_DAY
        if days == 7:
            alone.running.stop()
            alone.running.start()
        page = alone.open()
        shown = everything(page)
        assert LINES[alone.code][line] in shown and LINES[alone.code][line - 1] in shown, "where were we: the book's own last two"
        assert LINES[alone.code][line + 1] not in shown, "and nothing that comes later"
        assert (alone.her["line"], alone.her["furthest"]) == (line, furthest)
        tap(page, "go_on")
        until(page, "!book().paused")
        wait_for(page, lambda: alone.her["place"] == "reading")
        assert line <= alone.her["line"] <= line + 1
        tap(page, "pause")
        wait_for(page, lambda: alone.her["place"] == "paused")
    tap(page, "read")
    page.wait_for_timeout(1300)
    assert seen(page)[0] == alone.her["line"], "changing over keeps her place"
