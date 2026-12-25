"""A club that writes, from the third way on the page where it is started to a letter that stands in the store: the real pages and the real server, nothing loaded anew, in both languages. The
road into another language is not there: a letter is sent without it."""

import sqlite3

import pytest

from server.live import Times
from tests.made_call import running
from tests.made_night import LAST
from tests.page_writing_browser import FIELD, to_the_field
from tests.starting_walk import Phone, takes_a_name
from tests.walk import browser  # noqa: F401
from tests.worker_stand_ins import Sarvam

pytestmark = pytest.mark.browser
HOST, GUEST, WAITS = "Asha", "Meera", "Nikhil"
WORDS = {"en": "My mother was just like this too.\n\u2764\ufe0f", "kn": "ನನ್ನ ಅಮ್ಮನೂ ಹೀಗೆಯೇ ಇದ್ದರು.\n\u2764\ufe0f"}


@pytest.mark.parametrize(("hers", "theirs"), [("en", "kn"), ("kn", "en")])
def test_the_third_way_the_invitation_and_a_letter_to_who_has_come(tmp_path, made_night, browser, hers, theirs):  # noqa: F811
    with running(tmp_path, made_night, lambda person: Sarvam(), times=Times(count=1.5)) as app:
        host, guest = (Phone(browser, code, [HOST, GUEST, WAITS, WORDS["en"].split("\n")[0], WORDS["kn"].split("\n")[0]]) for code in (hers, theirs))
        try:
            invitation = _she_starts_it(app, host)
            takes_a_name(guest, invitation, GUEST, HOST)
            _all_have_finished(tmp_path)
            _she_writes(guest, hers)
            _letter_is_kept(tmp_path, theirs)
            assert host.loaded == ["/club", "/c/" + invitation.rsplit("/", 1)[1]], "nothing was loaded anew"
            assert len(guest.loaded) == 1 and guest.errors == []
        finally:
            host.close()
            guest.close()


def _she_starts_it(app, host):
    host.open(f"{app.address}/club")
    host.tap("start_own")
    host.press("way", "letters")
    host.clean()
    host.tap("next")
    host.press("add_name")
    for name in (GUEST, WAITS):
        host.page.wait_for_timeout(850)
        host.page.keyboard.type(name)
        host.page.keyboard.press("Enter")
    host.press("step_back")
    assert host.page.locator("[data-press=when]").count() == 0
    host.page.fill("#her-name", HOST)
    host.clean()
    host.tap("send")
    host.page.locator(".to-copy").wait_for()
    host.tap("copy")
    host.sees(host.word("copied"))
    address = host.copied()[1]
    assert host.errors == []
    host.tap("to_our_club")
    host.wait_until(lambda: host.state() and host.state()["you"], why="somebody of her club")
    club = host.state()["club"]
    assert (club["kind"], club["hour"]) == ("letters", None)
    return address


def _all_have_finished(folder):
    with sqlite3.connect(folder / "club.db", timeout=5) as store:
        store.execute("UPDATE people SET line = ?, furthest = ?", (LAST, LAST))
    store.close()


def _she_writes(guest, hers):
    letters = guest.words["letters"]
    to_the_field(guest.page)
    language = letters["in_language"][hers]
    guest.page.locator(".read-by", has_text=letters["read_by"]["all_in_one"].format(names=HOST, language=language)).wait_for()
    guest.page.keyboard.insert_text(WORDS[guest.language])
    guest.clean()
    guest.press("write_back")
    guest.page.locator(FIELD).wait_for(state="detached")
    to_the_field(guest.page)
    assert guest.page.input_value(FIELD) == WORDS[guest.language]
    guest.press("letter_send")
    guest.page.locator("[data-key=letters]").wait_for()
    guest.page.get_by_text(WORDS[guest.language].split("\n")[0]).first.wait_for()


def _letter_is_kept(folder, language):
    store = sqlite3.connect(folder / "club.db", timeout=5)
    assert store.execute("SELECT words, language, name FROM letters").fetchall() == [(WORDS[language], language, GUEST)]
    store.close()
