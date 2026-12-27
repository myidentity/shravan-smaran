"""From one book into the other and back, through the real page, the real server and the real Svaram, with a made-up Sarvam: she is inside the first book, asks the shelf, is brought the second, presses
"Begin", asks it one question, comes to its end, turns its cards, looks at what she kept, goes along the shelf, and finds the first book where she left it. By ear in English and by eye in Kannada, every step
pressed and the page never loaded again."""

import json
import re
import sqlite3
from types import SimpleNamespace

import pytest

from book.shelf import load_shelf
from tests.hand import REMEMBERED, Hand
from tests.made_night import FIRST, LINES
from tests.made_second import KEY, NUMBER, SECOND_CALLED, SECOND_FIRST, SECOND_LAST, SECOND_LINES
from tests.page_alone_browser import everything, tap
from tests.page_browser import browser, wait_for  # noqa: F401
from tests.page_second_browser import covers
from tests.phone import words_in
from tests.test_server_shelf import with_every_voice  # noqa: F401
from tests.test_walk_alone import ANSWER, Alone
from tests.test_walk_cards import AtNoon
from tests.test_walk_night_two import RestsOn, asks_in_writing, everything_given, reads_on_to
from tests.test_walk_shelf import Asked
from worker.judge import CHECK_SILENT
from worker.rests import rests_on

pytestmark = pytest.mark.browser
ROW = next(book for book in load_shelf().books if book.id == KEY)
FIRST_ROW = load_shelf().books[0]
QUESTION = {"en": "Where did he live?", "kn": "ಅವನು ಎಲ್ಲಿ ಇದ್ದ?"}


class AtTheShelf(Alone):
    """The shelf can be asked."""

    def _written(self, app):
        written = super()._written(app)
        written.shelf = SimpleNamespace(is_open=lambda: True)
        return written

    def in_the_second(self):
        """Her row in the table of places, or None: (line, furthest)."""
        with sqlite3.connect(self.folder / "club.db") as db:
            rows = db.execute("SELECT line, furthest FROM places WHERE person = ? AND book = ?", (self.her["id"], NUMBER)).fetchall()
        assert len(rows) <= 1
        return rows[0] if rows else None

    def in_the_first(self):
        return tuple(self.her[name] for name in ("line", "furthest"))


def lines_of_the_book_that_is_asked(monkeypatch):
    """A stand-in for two lines of `worker/`, which look into the first book for the line under every answer: it can go when they ask `night.line(language, number)`."""

    def as_told(night, ask, answered):
        return {"kind": answered.kind, "text": answered.text, "book": night.line(ask.language, answered.rests_on), "sound": answered.sound}

    async def line(judge, told, ask, answer):
        found = await rests_on(told, answer, ask, lambda state, asked: judge._begin(judge._check(state, asked), CHECK_SILENT))
        return found if found and judge._night.line(ask.language, found.line) else None

    for where in ("in_writing", "written"):
        monkeypatch.setattr(f"worker.{where}.as_told", as_told)
    monkeypatch.setattr("worker.judge.Judge._line", line)


@pytest.fixture
def opens(tmp_path, with_every_voice, browser, monkeypatch):  # noqa: F811
    monkeypatch.setattr("tests.test_walk_alone.Clock", AtNoon)
    monkeypatch.setattr("tests.test_walk_alone.Sarvams", RestsOn)
    lines_of_the_book_that_is_asked(monkeypatch)
    there = []

    def begin(code):
        there.append(AtTheShelf(tmp_path, with_every_voice("two_books"), browser, code).__enter__())
        there[0].context.route_web_socket(re.compile(r"/ws$"), Asked(code))
        return there[0]

    yield begin
    there[0].__exit__(None, None, None)


def lines_on(page, lines):
    """Those of a book's lines that stand anywhere on the screen."""
    said = everything(page)
    return [number for number, line in lines.items() if line in said]


@pytest.mark.parametrize(("code", "way"), [("en", "ear"), ("kn", "eye")])
def test_from_the_first_into_the_second_to_its_end_and_back(opens, code, way):
    app = opens(code)
    page, words, second = app.open(), words_in(code), app.night.book_at(SECOND_FIRST)
    loaded = []
    page.on("domcontentloaded", lambda page: loaded.append(page.url))

    # Inside the first book.
    tap(page, "begin", way)
    if way == "ear":
        wait_for(page, lambda: app.her and app.her["line"] >= FIRST + 2)
        tap(page, "pause")
        wait_for(page, lambda: app.her["place"] == "paused")
    else:
        page.wait_for_timeout(1300)
        wait_for(page, lambda: app.her and app.her["furthest"] > FIRST)
    tap(page, "leave")
    wait_for(page, lambda: app.her["place"] == "door")
    here = app.in_the_first()
    fetched = page.evaluate("performance.getEntriesByType('resource').map((one) => one.name)")
    assert not [name for name in fetched if "/book/" in name] and app.in_the_second() is None, "nothing of the second before she opens it"

    # The shelf, asked: it brings the second book, and "Begin" leads straight into it.
    tap(page, "shelf")
    page.wait_for_selector(".books li")
    tap(page, "example", "1")
    page.wait_for_selector(".three-found")
    begin = page.locator("[data-press=read_book]")
    assert begin.inner_text() == words["back"]["begin"] and begin.get_attribute("data-value") == KEY
    app.is_hers(page)
    tap(page, "read_book")
    wait_for(page, lambda: app.in_the_second() and app.in_the_second()[1] >= SECOND_FIRST)
    assert app.her["book"] == NUMBER and app.her["place"] == {"ear": "reading", "eye": "text"}[way] and app.in_the_first() == here
    if way == "ear":
        wait_for(page, lambda: app.in_the_second()[0] >= SECOND_FIRST + 1)
        tap(page, "pause")
        wait_for(page, lambda: app.her["place"] == "paused")
    assert lines_on(page, SECOND_LINES[code]) and not lines_on(page, LINES[code])
    app.is_hers(page)

    # A question that the part tells.
    app.typed.line = SECOND_FIRST + 1
    asks_in_writing(page, QUESTION[code])
    page.wait_for_selector(".answer")
    assert ANSWER[code] in page.locator(".answer").first.inner_text() and covers(page) == ["second"]
    assert SECOND_LINES[code][SECOND_FIRST + 1] in page.locator(".rests, .leaf").first.inner_text()
    given = everything_given(app.typed)
    of_the_first = [line for line in LINES["en"].values() if line in given and line != ANSWER["en"]]  # the made-up answer has the words of one
    assert SECOND_LINES["en"][SECOND_FIRST] in given and of_the_first == [], "no line of the first with it"
    app.is_hers(page)

    # Its end, and its three cards.
    tap(page, "go_on")
    if way == "ear":
        wait_for(page, lambda: app.her["place"] == "ended", seconds=25)
    else:
        reads_on_to(page, SECOND_LAST)
        wait_for(page, lambda: app.in_the_second()[1] == SECOND_LAST)
        tap(page, "cards")
    one = words["alone"]["nights"][0]
    hand = Hand(page, code, second)
    hand.sees(hand.words["finished_night"].format(night=one))
    for card in second.numbered(1).cards():
        hand.turns_the_nights(card, 3, REMEMBERED)
    app.is_hers(page)

    # What she kept, from the first screen of the second book, with its moon.
    if page.locator(".phone.home").count() == 0:
        tap(page, "leave")
    page.wait_for_selector(".phone.home")
    assert page.locator(".home h1").inner_text() == words["back"]["finished"].format(night=one) and SECOND_CALLED[code] in page.locator(".nights").inner_text()
    assert words["back"]["not_here_yet"] in page.locator(".nights").inner_text() and page.locator(".with-others, [data-press=to_letters]").count() == 0
    tap(page, "share_kept")
    page.wait_for_selector(".picture img")
    tap(page, "leave_kept")

    # Along the shelf, which knows how far she is in each, back into the first: it stands where she left it.
    tap(page, "shelf")
    page.wait_for_selector(".books li")
    assert page.locator(f'[data-value="{KEY}"] .lamp-on.read').count() == 1 and page.locator(f'[data-value="{FIRST_ROW.id}"] .how-far').count() == 1
    tap(page, "open_book", FIRST_ROW.id)
    page.wait_for_selector(".in-mid-night")
    assert LINES[code][here[0]] in everything(page) and covers(page) == ["first"] and not lines_on(page, SECOND_LINES[code])
    assert app.in_the_first() == here and app.in_the_second()[1] == SECOND_LAST and app.her["book"] == 1
    app.is_hers(page)
    tap(page, "go_on")
    wait_for(page, lambda: app.her["place"] == {"ear": "reading", "eye": "text"}[way] and app.in_the_first()[1] >= here[1])
    assert here[0] <= app.in_the_first()[0] <= here[0] + 1 and loaded == []
    told = [json.loads(frame) for frame in app.frames]
    assert {one["you"]["book"] for one in told if one["t"] == "reader" and one["you"]} == {FIRST_ROW.id, KEY}
