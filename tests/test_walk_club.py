"""A club from the first press to the next day, on three phones: she who starts it on the page, and two guests who open the invitation and press the name that was given to each.
Once "Together", from the club's page to the count, the book and the talk; once "Apart, then we talk", from each one's own book to the talk that opens by itself. No page is loaded
anew in between, only the presses lead from one address to another. The real server, the real page and the real Svaram, with a made-up LiveKit and a made-up Sarvam."""

import json
import logging
import sqlite3
import time

import pytest

from server.limits import Limits
from server.live import Times
from server.settings import club_room
from tests.made_call import running
from tests.made_club_svaram import ClubSvaram
from tests.made_night import FIRST, LAST, LINES
from tests.starting_walk import Phone, takes_a_name
from tests.walk import Lines
from tests.walk import browser  # noqa: F401
from tests.worker_discussion_sarvam import HID
from tests.worker_discussion_sarvam import Sarvam as SarvamOfTheTalk
from tests.worker_stand_ins import Sarvam

pytestmark = pytest.mark.browser
HOST, MEERA, NIKHIL = "Asha", "Meera", "Nikhil"
MISTAKE = {"en": HID, "kn": "ಶ್ಯಾಮ ಕೀಲಿಯನ್ನು ಬಾವಿಯಲ್ಲಿ ಬಚ್ಚಿಟ್ಟ."}
A_DAY = 24 * 60 * 60.0
IN_DAYS = 3  # the day that is chosen


class Clock:
    """The server's: the real one, and so many days more."""

    ahead = 0.0

    def __call__(self):
        return time.time() + self.ahead


class Club:
    def __init__(self, app, browser, languages, path):  # noqa: F811
        self.app, self.path, self.invitation = app, path, None
        self.asha, self.meera, self.nikhil = self.all = [Phone(browser, code, [HOST, MEERA, NIKHIL]) for code in languages]

    def stored(self, sql, *values):
        with sqlite3.connect(self.path) as db:
            return db.execute(sql, values).fetchall()

    def furthest(self):
        """{name: the furthest line}."""
        return dict(self.stored("SELECT name, furthest FROM people WHERE name <> ''"))

    @property
    def in_the_call(self):
        return self.app.call.people_in(club_room(self.invitation.rsplit("/", 1)[1]))

    def clean(self):
        for phone in self.all:
            phone.is_clean(HOST, MEERA, NIKHIL, phone.word("sunday_readers"), self.asha.word("sunday_readers"))

    def each_sees_how_far_the_others_are(self):
        """By the furthest lines that the store has."""
        far = self.furthest()
        for phone, name in zip(self.all, (HOST, MEERA, NIKHIL), strict=True):
            should = {other: _far(far[name], far[other]) for other in far if other != name}
            phone.wait_until(lambda phone=phone, should=should: phone.others() == should, why=f"{name} sees {should}, not {phone.others()}")
            for one in should.values():
                phone.sees_word(f"far.{one}")


def _far(mine, theirs):
    if theirs >= LAST or theirs < FIRST:
        return "finished" if theirs >= LAST else "not_begun"
    return "beside" if mine >= FIRST and abs(theirs - mine) <= 1 else "ahead" if theirs > mine else "behind"


@pytest.fixture(params=[("en", "kn", "en"), ("kn", "en", "kn")], ids=["asha-en", "asha-kn"])
def club(request, tmp_path, made_night, browser):  # noqa: F811
    talk, limits, log, clock = SarvamOfTheTalk(english={MISTAKE["kn"]: HID}), Limits(only_when_asked_in=""), Lines(), Clock()
    logging.getLogger().addHandler(log)
    try:
        with running(
            tmp_path, made_night, lambda person: Sarvam(), times=Times(count=1.5), limits=limits, clock=clock,
            club_svaram=lambda room: ClubSvaram(room, talk, limits.only_when_asked()),
        ) as app:  # fmt: skip
            made = Club(app, browser, request.param, tmp_path / "club.db")
            made.clock = clock
            yield made
            problems = [error for phone in made.all for error in phone.errors]
            for phone in made.all:
                phone.close()
    finally:
        logging.getLogger().removeHandler(log)
    assert problems == [] and not any(HID in line or MISTAKE["kn"] in line for line in log.lines)


def test_a_club_that_reads_together_from_its_start_to_the_next_day(club):
    she_starts_it(club, "together")
    the_guests_come(club, "together")
    all_come_into_the_room(club)
    the_book_begins_at_one_line(club)
    they_talk_about_it(club)
    all_go(club)
    the_next_day(club, comes_back=club.nikhil)
    her_place_is_kept(club.asha)
    link = "/c/" + club.invitation.rsplit("/", 1)[1]
    assert [phone.loaded for phone in club.all] == [["/club", link], [link], [link, "/", link]], "nothing was loaded anew"


def test_a_club_that_reads_apart_from_its_start_to_the_talk_of_the_next_day(club):
    she_starts_it(club, "apart")
    the_guests_come(club, "apart")
    each_reads_at_her_own_book(club)
    the_talk_opens_when_the_second_comes(club)
    all_go(club)
    the_next_day(club, comes_back=club.nikhil)
    the_talk_opens_once_more(club)
    link = "/c/" + club.invitation.rsplit("/", 1)[1]
    assert club.asha.loaded == ["/club", link, "/", link], "nothing was loaded anew"


# Starting it, and its door


def she_starts_it(club, kind):
    asha = club.asha
    asha.open(f"{club.app.address}/club")
    asha.tap("start_own")
    asha.press("way", kind)
    asha.tap("next")
    asha.press("add_name")
    for name in (MEERA, NIKHIL):
        asha.page.wait_for_timeout(850)  # nobody types faster
        asha.page.keyboard.type(name)
        asha.page.keyboard.press("Enter")
    asha.tap("done")
    asha.press("when")
    asha.press("day", IN_DAYS)
    asha.tap("done")
    asha.page.fill("#her-name", HOST)
    asha.tap("send")
    asha.page.locator(".to-copy").wait_for()
    asha.tap("copy")
    asha.sees(asha.word("copied"))
    said, club.invitation = asha.copied()
    assert said == asha.word("invitation", name=HOST, club=asha.word("sunday_readers"))
    asha.tap("to_our_club")
    state = asha.at_the_clubs_page()
    assert (state["club"]["kind"], state["club"]["hour"]["days"], state["club"]["hour"]["of_day"]) == (kind, IN_DAYS, 20)
    asha.is_clean(HOST, MEERA, NIKHIL)
    assert club.asha.others() == {MEERA: "not_begun", NIKHIL: "not_begun"}


def the_guests_come(club, kind):
    for phone, name in ((club.meera, MEERA), (club.nikhil, NIKHIL)):
        takes_a_name(phone, club.invitation, name, HOST)
        phone.at_the_clubs_page()
        phone.sees_word(f"we.{kind}")
    club.each_sees_how_far_the_others_are()
    club.asha.wait_until(lambda: all(one["in"] for one in club.asha.state()["page"]["people"]), why="both have their names")
    club.clean()


# Together


def all_come_into_the_room(club):
    for phone in club.all:
        phone.tap("come_in")
        phone.wait_until(lambda phone=phone: phone.place() == "room", why="in the room")
    for phone in club.all:
        phone.sees(phone.word("all_here")[2])
    club.clean()


def the_book_begins_at_one_line(club):
    club.meera.tap("start_book")
    club.asha.sees_word("starts", name=MEERA)
    for phone in club.all:
        phone.wait_until(lambda phone=phone: (phone.book() or {}).get("playing"), why="the book is heard on every phone")
        assert phone.book()["src"] == f"/sound/{phone.language}.m4a" and phone.open_microphones() == 0
    begun = [next(state["you"]["line"] for state in _states(phone) if state["you"] and state["you"]["place"] == "reading") for phone in club.all]
    assert begun == [FIRST] * 3, "all at one line"
    club.clean()


def _states(phone):
    return [message for message in map(json.loads, phone.told) if message["t"] == "state"]


def they_talk_about_it(club):
    asha, meera, nikhil = club.all
    asha.wait_until(lambda: asha.state()["you"]["line"] >= FIRST + 2, 12, "a part of the book is read")
    asha.tap("stop_and_talk")
    for phone in (meera, nikhil):
        phone.sees_word("wants_to_talk", name=HOST)
        phone.press("join")
        phone.wait_until(lambda phone=phone: phone.place() == "room", why="in the talk")
    a_fact_is_put_right(club, says=meera, name=MEERA)


def a_fact_is_put_right(club, says, name):
    """Everybody is shown the book's sentence, and whose words it answers."""
    says.tap("talk")
    says.button("mute").wait_for()
    says.page.wait_for_timeout(300)
    assert says.ask_js("text => window.madeCall.say(text)", MISTAKE[says.language]) == 1
    for phone in club.all:
        if phone.place() != "room":
            continue
        phone.page.locator(".leaf", has_text=LINES[phone.language][5]).first.wait_for(timeout=9000)
        label = phone.word("label.to_you") if phone is says else phone.word("label.to", name=name)
        phone.page.get_by_label(label, exact=True).wait_for(timeout=2000)
    club.clean()
    says.tap("mute")


def all_go(club):
    """To the club's page: out of the talk, and from there the call is over for all of them."""
    for phone in club.all:
        if phone.place() == "room":
            phone.tap("label.back")
        phone.at_the_clubs_page()
    club.asha.wait_until(lambda: club.in_the_call == [], why="nobody is in the call any more")
    club.each_sees_how_far_the_others_are()
    club.clean()


# Apart


def each_reads_at_her_own_book(club):
    """Asha by eye; the others by ear, Nikhil a little further than Meera. Each comes back by the third place at the foot."""
    asha, meera, nikhil = club.all
    for phone, way, line in ((asha, "read", FIRST + 1), (nikhil, "listen", FIRST + 5), (meera, "listen", FIRST + 3)):
        phone.page.get_by_role("button", name=phone.words["letters"]["step"]["read"].format(night=phone.words["alone"]["nights"][0])).click()
        phone.is_in_the_book()
        if way == "read":
            phone.tap(way)
        phone.wait_until(lambda phone=phone, line=line: phone.state()["you"] and phone.state()["you"]["furthest"] >= line, 15, "she reads")
        if way == "listen":
            phone.tap("stop")
    assert len(club.stored("SELECT id FROM people")) == 3, "nobody became a second person"
    for phone in club.all:
        phone.tap("label.back")
        phone.tap_place("tab_club")
        phone.at_the_clubs_page()
    club.each_sees_how_far_the_others_are()
    club.clean()


def the_talk_opens_when_the_second_comes(club):
    asha, meera, nikhil = club.all
    meera.tap("to_the_talk")
    meera.sees(meera.word("some_here")[0])
    meera.page.wait_for_timeout(900)
    assert club.in_the_call == [] and meera.open_microphones() == 0, "one alone is in no call"
    club.clean()
    asha.tap("to_the_talk")
    for phone in (meera, asha):
        phone.sees_word("who_svaram")
        assert phone.open_microphones() == 0
    nikhil.tap("to_the_talk")
    nikhil.sees_word("who_svaram")
    far = club.furthest()
    assert club.stored("SELECT line FROM discussions WHERE ended_at IS NULL") == [(min(far.values()),)], "as far as whoever is least far"
    asha.wait_until(lambda: len(club.in_the_call) == 4, why="the three are in the call, and Svaram")
    a_fact_is_put_right(club, says=meera, name=MEERA)


# The next day


def the_talk_opens_once_more(club):
    """For a visit that has had none yet; she whose page has stood open since yesterday finds nobody, and is told so."""
    club.asha.tap("to_the_talk")
    club.asha.sees_word("nobody_now")
    assert len(club.stored("SELECT number FROM discussions")) == 1
    club.nikhil.tap("to_the_talk")
    for phone in (club.asha, club.nikhil):
        phone.sees_word("who_svaram")
    assert len(club.stored("SELECT number FROM discussions")) == 2


def her_place_is_kept(asha):
    line = asha.state()["you"]["line"]
    asha.press("come_in")
    asha.sees(asha.word("stopped")[1])
    asha.tap("and_then")
    asha.wait_until(lambda: asha.place() == "reading" and asha.book()["playing"], why="the book goes on")
    assert asha.state()["you"]["line"] >= line > FIRST

def the_next_day(club, comes_back):
    """Two pages have stood open over night; the third phone comes by her own book. All find the club's page, a day nearer to the hour."""
    club.clock.ahead += A_DAY
    comes_back.page.goto(f"{club.app.address}/")
    comes_back.tap_place("tab_club")
    comes_back.at_the_clubs_page()
    for phone in club.all:
        phone.wait_until(lambda phone=phone: phone.state()["club"]["hour"]["days"] == IN_DAYS - 1, why="a day has gone by")
        phone.at_the_clubs_page()
    club.each_sees_how_far_the_others_are()
    club.clean()
