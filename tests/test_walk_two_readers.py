"""His find of 29 December 2026 on his iPhone, through the real pages and the real server: the phone's own reader stands inside Milestone Two; at the door of one of the app's clubs somebody says that they are
new and gives a name; the club's page leads them to Milestone One, and the book that opens is theirs, from its first line, while the other reader's place does not move. "Not you?" leads back to that one."""

import json
import logging
import sqlite3

import pytest

from server.club import main as make_club
from server.live import Times
from tests.made_call import running
from tests.made_night import FIRST, LAST, TWO_FIRST
from tests.server_club_asking import SLOW
from tests.starting_walk import Phone
from tests.walk import Lines, browser  # noqa: F401
from tests.worker_stand_ins import Sarvam

pytestmark = pytest.mark.browser
NAME, IN_TWO = "Zubeida", TWO_FIRST + 3
HIS = {"hour": {"which": "sleep", "day": 3}, "signed": "Ravi"}


class Store:
    def __init__(self, folder):
        self.path = folder / "club.db"

    def all(self, sql, *what):
        with sqlite3.connect(self.path, timeout=5) as db:
            db.row_factory = sqlite3.Row
            return [dict(row) for row in db.execute(sql, what)]

    def one(self, number):
        """All that a person's row says of their book."""
        (row,) = self.all("SELECT line, furthest, in_book, way FROM people WHERE id = ?", number)
        return row

    def write(self, sql, *what):
        with sqlite3.connect(self.path, timeout=5) as db:
            db.execute(sql, what)


@pytest.fixture(params=[("en", "ear"), ("kn", "eye")], ids=["en-ear", "kn-eye"])
def there(request, tmp_path, made_night, browser, capsys):  # noqa: F811
    log = Lines()
    logging.getLogger().addHandler(log)
    code, way = request.param
    with running(tmp_path, made_night, lambda person: Sarvam(), times=Times(count=1.0)) as app:
        assert make_club(["--ours", "--db", str(tmp_path / "club.db")], night=made_night) == 0
        phone = Phone(browser, code, [NAME])
        yield app, phone, Store(tmp_path), way
        errors = list(phone.errors)
        phone.close()
    logging.getLogger().removeHandler(log)
    assert errors == [] and not [line for line in log.lines if NAME in line]


def kept(phone):
    return {place: json.loads(phone.ask_js("(place) => localStorage.getItem(place) ?? '{}'", place)) for place in ("club:/", "beside")}


def test_the_clubs_press_opens_the_members_book_and_not_you_leads_back(there):
    app, phone, store, way = there
    page, words = phone.page, phone.words
    others = {row["id"] for row in store.all("SELECT id FROM people")}

    # The phone's own reader, inside Milestone Two.
    phone.open(f"{app.address}/")
    phone.press("begin", way)
    phone.wait_until(lambda: phone.place() in ("reading", "text"), why="somebody reads alone")
    phone.press("leave")
    phone.wait_until(lambda: phone.place() == "door", why="at the first screen")
    (his,) = {row["id"] for row in store.all("SELECT id FROM people")} - others
    store.write("UPDATE people SET line = ?, furthest = ?, in_book = 1 WHERE id = ?", IN_TWO, IN_TWO, his)
    phone.ask_js("(more) => localStorage.setItem('club:/', JSON.stringify({ ...JSON.parse(localStorage.getItem('club:/')), ...more }))", HIS)
    was, secret = store.one(his), kept(phone)["club:/"]["secret"]

    # At the door of the club: new, and a name.
    (club,) = store.all("SELECT link FROM clubs WHERE name = ?", SLOW)
    phone.open(f"{app.address}/c/{club['link']}")
    phone.press("i_am_new")
    page.fill("#name", NAME)
    phone.says_this_is_me()
    phone.at_the_clubs_page()
    (hers,) = {row["id"] for row in store.all("SELECT id FROM people")} - others - {his}
    one, two = words["alone"]["nights"][:2]
    press = page.locator("button[data-press=read_on]").first
    assert one in press.inner_text() and two not in press.inner_text(), "the club leads her to the first one"

    # Its press: her own book, from the first line of Milestone One; his place has not moved.
    phone.press("read_on")
    phone.is_in_the_book()
    phone.wait_until(lambda: store.one(hers)["furthest"] >= FIRST, why="the server hears of the club's member")
    assert store.one(hers)["line"] <= LAST and phone.state()["you"]["line"] <= LAST
    assert store.one(his) == was
    first = page.locator(".sheet .now, .page [data-line]").first.inner_text()
    assert two not in page.locator("main").inner_text() and first
    assert kept(phone)["beside"] == [{"secret": secret, **HIS}] and set(kept(phone)["club:/"]) == {"secret"}, "nothing of his is hers"

    # "Not you?" leads back to him, where he was, with what was his.
    phone.press("leave")
    page.locator("[data-press=not_you]").wait_for()
    assert "Ravi" not in phone.shown[1]
    phone.press("not_you")
    page.locator(".in-mid-night").wait_for()
    assert two in page.locator(".meta").inner_text() and store.one(his) == was
    assert kept(phone)["club:/"] == {"secret": secret, **HIS} and [set(one) for one in kept(phone)["beside"]] == [{"secret"}]
    assert SLOW not in phone.shown[1] and page.locator("[data-press=to_her_club]").count() == 0, "she is in that club, and he is not"

    # And from the club again, she is there with the place that she has.
    hers_was = store.one(hers)
    phone.open(f"{app.address}/c/{club['link']}")
    phone.at_the_clubs_page()
    phone.press("read_on")
    phone.is_in_the_book()
    phone.wait_until(lambda: phone.state()["you"]["furthest"] >= hers_was["furthest"] and store.one(hers)["furthest"] >= hers_was["furthest"], why="on in hers")
    assert phone.state()["you"]["line"] <= LAST and store.one(his) == was and [one["secret"] for one in kept(phone)["beside"]] == [secret]
