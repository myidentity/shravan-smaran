"""Along the shelf of clubs without a reload: the real page, the real server and the real asking, over the app's own clubs, one that a reader started, and one that nobody may find; only Sarvam is made up.
Somebody who is nobody yet asks in Kannada, looks at what comes, goes back to where she was, and comes along to the club's door."""

import json
import logging
import re
import sqlite3
from dataclasses import replace

import pytest

from server.club import main as make_club
from server.live import Times
from server.ours import OURS
from tests.back_key import back_key
from tests.clubs_stand_ins import AtTheClubs
from tests.made_call import running
from tests.page_clubs_browser import names, opens_the_sheet, says, shown, tap
from tests.server_club_asking import KANNADA, MOTHERS, OWN, SLOW
from tests.shelf_stand_ins import FIVE, Wire, beside
from tests.starting_walk import Phone
from tests.walk import Lines, browser  # noqa: F401
from tests.worker_stand_ins import Sarvam, purse_in
from worker.written import WrittenAnswers

pytestmark = pytest.mark.browser
STARTER, READER, THEIRS = "Zubeida", "Meenakshi", "Readers on the last bus"
SECRET = "zibbledorf"  # a made-up word that she types
WHYS = {
    "en": {KANNADA: "They read and write in Kannada.", OWN: "Each writes in their own language here."},
    "kn": {KANNADA: "ಇಲ್ಲಿ ಕನ್ನಡದಲ್ಲೇ ಓದಿ ಬರೆಯುತ್ತಾರೆ.", OWN: "ಅವರವರ ಭಾಷೆಯಲ್ಲೇ ಬರೆಯುತ್ತಾರೆ."},
}
PLACE = "document.querySelector('.rolls').scrollTop"


class Shelf:
    """The app with its clubs, and the phone of one person who knows nobody."""

    def __init__(self, folder, night, browser, code):  # noqa: F811
        self.folder, self.code, self.log = folder, code, Lines()
        self.typed, self.wire = AtTheClubs(KANNADA, OWN, whys=WHYS[code]), Wire({"query: ": beside(*FIVE)}, later=0.05)
        self.running = running(folder, night, lambda person: Sarvam(), times=Times(count=1.0), make_written=self._written)
        self.night, self.browser = night, browser

    def _written(self, app):
        return WrittenAnswers(db_path=self.folder / "club.db", night=self.night, client=self.typed, purse=purse_in(self.folder), limits=replace(app.limits), clock=app.clock, way=self.wire.way())

    def __enter__(self):
        logging.getLogger().addHandler(self.log)
        self.app = self.running.__enter__()
        self.phone = Phone(self.browser, self.code, [])
        return self

    def __exit__(self, *_):
        self.phone.close()
        logging.getLogger().removeHandler(self.log)
        self.running.__exit__(None, None, None)

    def called(self, name):
        """One of the app's own, as this page calls it."""
        word = next(own.word for own in OURS if own.name == name)
        return self.phone.words["clubs"]["ours"][word]["name"]

    def write(self, *what):
        with sqlite3.connect(self.folder / "club.db", timeout=5) as db:
            db.execute(*what)

    def in_the_store(self):
        with sqlite3.connect(self.folder / "club.db") as db:
            return "\n".join(db.iterdump())


@pytest.fixture(params=["kn", "en"])
def shelf(request, tmp_path, made_night, browser, capsys):  # noqa: F811
    with Shelf(tmp_path, made_night, browser, request.param) as walked:
        path = str(tmp_path / "club.db")
        assert make_club(["--ours", "--db", path], night=made_night) == 0
        assert make_club(["--inviter", STARTER, "--club", THEIRS, "--address", walked.app.address, "--db", path], night=made_night) == 0
        walked.write("UPDATE clubs SET door = 'open', about = 'We talk on Saturdays.', kind = 'apart' WHERE name = ?", (THEIRS,))
        walked.write("UPDATE people SET language = 'en'")
        yield walked


def test_from_the_shelf_by_an_example_to_a_club_back_to_her_place_and_along_to_its_door(shelf):
    phone, page = shelf.phone, shelf.phone.page
    phone.open(f"{shelf.app.address}/club")
    page.locator(".its-club").first.wait_for()
    kannada, own = shelf.called(KANNADA), shelf.called(OWN)
    first_ones = {"kn": [kannada, own], "en": [THEIRS, SLOW, MOTHERS, OWN]}[shelf.code]
    assert names(page)[: len(first_ones)] == first_ones and len(names(page)) == 5
    page.wait_for_timeout(300)
    assert [len(texts) for texts in shelf.wire.asked] == [5], "one request made all their vectors before she asked"

    tap(page, "example")
    page.locator(".three-of-them").wait_for()
    slow = shelf.phone.words["clubs"]["ours"]["slow"]  # what was asked is its example: it stands first although the model has left it out
    assert [why for _, why in shown(page)] == [slow["about"], WHYS[shelf.code][KANNADA], WHYS[shelf.code][OWN]] and names(page) == [slow["name"], kannada, own]
    found = page.locator(".its-club").nth(2).get_attribute("data-value")
    place = opens_the_sheet(page, found)
    assert page.locator(".plank .club-name").inner_text() == own
    back_key(page)
    page.locator(".three-of-them").wait_for()
    assert page.evaluate(PLACE) == place

    shelf.typed.brings = ["no such club"]
    says(page, f"{SECRET} 1")
    page.locator("[data-press=ask_anew]").wait_for()
    tap(page, "whole_shelf")
    place = opens_the_sheet(page, page.locator(".its-club", has_text=THEIRS).get_attribute("data-value"))
    tap(page, "back_to_clubs")
    page.locator(".the-evening").wait_for()
    page.wait_for_timeout(100)
    assert page.evaluate(PLACE) == place

    told = "\n".join(phone.told)
    link = _link(shelf)
    assert STARTER not in told and link not in told and link not in page.content() and phone.errors == []
    opens_the_sheet(page, page.locator(".its-club", has_text=THEIRS).get_attribute("data-value"))
    tap(page, "come_along")
    page.wait_for_url(f"{shelf.app.address}/c/{link}")
    phone.wait_until(lambda: phone.state() and phone.state()["t"] == "state", why="at the club's door")
    state = phone.state()
    assert state["you"] is None and state["club"]["name"] == THEIRS and state["club"]["inviter"] is None and state["door"]["names"] == [] and not state["door"]["shut"]
    assert STARTER not in "\n".join(phone.told) and phone.loaded == ["/club", f"/c/{link}"], "nothing was loaded anew on the way"
    nothing_of_what_she_asked_is_kept(shelf)

    back_key(page)  # the phone's own key leads from the door to the shelf again
    page.wait_for_url(f"{shelf.app.address}/club")
    page.locator(".its-club").first.wait_for()
    assert len(names(page)) == 5


def _link(shelf):
    with sqlite3.connect(shelf.folder / "club.db") as db:
        return db.execute("SELECT link FROM clubs WHERE name = ?", (THEIRS,)).fetchone()[0]


def nothing_of_what_she_asked_is_kept(shelf):
    assert SECRET in shelf.typed.everything_asked
    assert SECRET not in shelf.in_the_store() and not any(SECRET in line for line in shelf.log.lines)
    assert SECRET not in (shelf.folder / "ledger.jsonl").read_text(encoding="utf-8")


def test_a_club_that_is_taken_off_while_she_looks_is_neither_found_nor_come_into(shelf):
    phone, page = shelf.phone, shelf.phone.page
    phone.open(f"{shelf.app.address}/club")
    page.locator(".its-club").first.wait_for()
    opens_the_sheet(page, page.locator(".its-club", has_text=THEIRS).get_attribute("data-value"))
    shelf.write("UPDATE clubs SET door = 'off' WHERE name = ?", (THEIRS,))
    tap(page, "come_along")
    page.locator(".saying-first").wait_for()
    assert " ".join(page.locator(".saying-first").inner_text().split()) == phone.words["clubs"]["gone"]
    page.locator(".wall [data-press=back_to_clubs]").wait_for()
    tap(page, "back_to_clubs")
    page.locator(".the-evening").wait_for()
    assert THEIRS not in names(page) and len(names(page)) == 4 and _link(shelf) not in "\n".join(phone.told)
    shelf.typed.brings, shelf.typed.whys = [THEIRS], {}
    says(page, "Somebody who talks on Saturdays")
    page.locator("[data-press=ask_anew]").wait_for()
    assert THEIRS not in json.dumps(shelf.typed.given, ensure_ascii=False)
    page.wait_for_timeout(300)
    assert phone.errors == [] and page.url.endswith("/club")


def test_what_goes_wrong_at_sarvam_is_told_and_asked_again_it_goes_through(shelf):
    phone, page = shelf.phone, shelf.phone.page
    phone.open(f"{shelf.app.address}/club")
    page.locator(".its-club").first.wait_for()
    shelf.typed.writings.append(RuntimeError(SECRET))
    says(page, f"{SECRET} 2")
    page.locator(".choice [data-press=ask_shelf]").wait_for()
    assert page.locator(".told-you").inner_text() == phone.words["shelf"]["too_long"]
    page.wait_for_timeout(850)
    page.locator(".choice [data-press=ask_shelf]").click()
    page.locator(".three-of-them").wait_for()
    assert names(page) == [shelf.called(KANNADA), shelf.called(OWN)] and phone.errors == []
    nothing_of_what_she_asked_is_kept(shelf)


def test_what_she_says_aloud_comes_into_the_field_and_brings_its_clubs(shelf):
    page, said = shelf.phone.page, {"en": "They read in Kannada", "kn": "ಕನ್ನಡದಲ್ಲಿ ಓದುವವರು ಬೇಕು"}[shelf.code]
    shelf.phone.open(f"{shelf.app.address}/club")
    shelf.typed.hearings.append(type("Heard", (), {"transcript": said})())
    tap(page, "speak_shelf")
    page.locator(".is-heard [data-press=done_speaking]:not([aria-disabled])").wait_for()
    page.wait_for_timeout(900)
    tap(page, "done_speaking")
    page.locator(".three-of-them").wait_for()
    assert page.locator("textarea").input_value() == said and names(page) == [shelf.called(KANNADA), shelf.called(OWN)]
    assert re.search(r"^said\.", shelf.typed.heard[0]["file"][0]) and said not in shelf.in_the_store()
