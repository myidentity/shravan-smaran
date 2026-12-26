"""Two people of a club that reads apart, on two phones, in each language once as who started the club, without a reload: from one address to the other they go by the
presses of the page. From the club's page to the first who is alone there, the talk that opens by itself, a fact put right, "And then?" into her own book and back, and a name that is let in again. The real server, the
real page and the real Svaram, with a made-up LiveKit and a made-up Sarvam."""

import logging
import sqlite3

import pytest

from server.club import main as make_club
from server.limits import Limits
from server.live import Times
from server.settings import club_room
from tests.club_phone import ClubPhone
from tests.made_call import LIBRARY, running
from tests.made_club_svaram import ClubSvaram
from tests.made_night import FIRST, LAST, LINES
from tests.walk import FONTS, Lines
from tests.walk import browser  # noqa: F401
from tests.worker_discussion_sarvam import HID
from tests.worker_discussion_sarvam import Sarvam as SarvamOfTheTalk
from tests.worker_stand_ins import Sarvam

pytestmark = pytest.mark.browser
STARTED_IT, FRIEND, CLUB = "Asha", "Meera", "Sunday readers"
MISTAKE = {"en": HID, "kn": "ಶ್ಯಾಮ ಕೀಲಿಯನ್ನು ಬಾವಿಯಲ್ಲಿ ಬಚ್ಚಿಟ್ಟ."}
TYPED = (STARTED_IT, FRIEND, CLUB)


class Apart:
    def __init__(self, app, browser, link, own, languages, path):  # noqa: F811
        self.app, self.link, self.own, self.path = app, link, own, path
        self.asha, self.meera = self.both = [self._phone(browser, language) for language in languages]

    @staticmethod
    def _phone(browser, language):  # noqa: F811
        phone = ClubPhone(browser, language)
        phone.context.route("**/page/js/livekit.js", lambda route: route.fulfill(content_type="text/javascript", body=LIBRARY.read_text()))
        phone.context.route(FONTS, lambda route: route.abort())
        return phone

    def stored(self, sql, *values):
        with sqlite3.connect(self.path) as db:
            return db.execute(sql, values).fetchall()

    @property
    def in_the_call(self):
        return self.app.call.people_in(club_room(self.link.rsplit("/", 1)[1]))

    def clean(self):
        for phone in self.both:
            phone.is_clean(*TYPED)


@pytest.fixture(params=[("en", "kn"), ("kn", "en")], ids=["asha-en", "asha-kn"])
def apart(request, tmp_path, made_night, browser, capsys):  # noqa: F811
    talk = SarvamOfTheTalk(english={MISTAKE["kn"]: HID})
    limits, path = Limits(only_when_asked_in=""), tmp_path / "club.db"
    log = Lines()
    logging.getLogger().addHandler(log)
    try:
        with running(
            tmp_path, made_night, lambda person: Sarvam(), times=Times(count=1.5), club_svaram=lambda room: ClubSvaram(room, talk, limits.only_when_asked()), limits=limits,
        ) as app:  # fmt: skip
            assert make_club(["--inviter", STARTED_IT, "--club", CLUB, "--address", app.address, "--db", str(path)], night=made_night) == 0
            made = Apart(app, browser, *capsys.readouterr().out.split(), request.param, path)
            with sqlite3.connect(path) as db:
                db.execute("UPDATE clubs SET kind = 'apart'")
            yield made
            problems = [error for phone in made.both for error in phone.errors]
            for phone in made.both:
                phone.close()
    finally:
        logging.getLogger().removeHandler(log)
    assert problems == [] and not any(HID in line or MISTAKE["kn"] in line for line in log.lines)


def test_two_members_of_a_club_that_reads_apart(apart):
    asha, meera = apart.both
    they_come_into_the_club(apart)
    each_reads_at_home(apart)
    how_far_the_other_is(apart)
    one_alone_is_the_first(apart, asha)
    the_talk_opens_by_itself(apart, meera)
    a_fact_is_put_right(apart, meera)
    she_goes_on_reading(apart, meera)
    the_next_visit(apart)
    her_name_is_let_in_again(apart)


def they_come_into_the_club(apart):
    asha, meera = apart.both
    asha.open(apart.own)
    asha.tap("come_in")
    asha.sees(asha.word("some_here")[0])
    meera.open(apart.link)
    meera.comes_to_the_door(FRIEND)
    meera.tap("to_the_talk")
    for phone in apart.both:
        phone.wait_until(lambda phone=phone: len(phone.state()["people"]) == 1, why="both are there")
        assert phone.state()["discussion"] is None, "nobody has begun the book"
        assert phone.button("start_book").count() == 0
    apart.clean()
    asha.tap("label.back")
    asha.sees_word("is_here")
    meera.tap("label.back")
    for phone in apart.both:
        phone.sees_word("far.not_begun")
    apart.clean()


def each_reads_at_home(apart):
    """Asha by eye, Meera by ear and a little further. Nobody of them becomes a second person."""
    asha, meera = apart.both
    for phone, way in ((asha, "read_myself"), (meera, "read_to_me")):
        phone.page.get_by_role("button", name=phone.words["letters"]["step"]["read"].format(night=phone.words["alone"]["nights"][0])).click()
        phone.page.wait_for_url("**/")
        phone.tap(way)
    meera.wait_until(lambda: meera.state()["you"]["line"] >= FIRST + 6, 15, "the book is read to her")
    asha.wait_until(lambda: asha.state()["you"]["furthest"] >= FIRST + 1, why="what stands before her eyes counts")
    meera.tap("stop")
    assert apart.stored("SELECT count(*) FROM people WHERE name <> '' OR club = 1") == [(2,)] and apart.stored("SELECT count(*) FROM people") == [(2,)]


def to_the_club(phone):
    """From her own book: out of it, and by the third place at the foot."""
    phone.tap("label.back")
    place = phone.page.get_by_role("button", name=phone.words["cards"]["tab_club"], exact=True)
    place.wait_for()
    phone.page.wait_for_timeout(850)
    place.click()
    phone.page.locator("main.our-club").wait_for()


def how_far_the_other_is(apart):
    for phone in apart.both:
        to_the_club(phone)
    apart.asha.wait_until(lambda: apart.asha.state()["page"]["people"][0]["far"] in ("ahead", "finished", "behind", "beside"), why="how far she has come")
    apart.clean()
    asha, meera = (apart.stored("SELECT furthest FROM people WHERE id = ?", number)[0][0] for number in (1, 2))
    far = "finished" if meera == LAST else "beside" if abs(meera - asha) <= 1 else "ahead" if meera > asha else "behind"
    assert apart.asha.state()["page"]["people"][0]["far"] == far
    apart.asha.sees_word(f"far.{far}")


def one_alone_is_the_first(apart, phone):
    phone.tap("to_the_talk")
    phone.sees(phone.word("some_here")[0])
    phone.sees_word("talk_begins")
    phone.page.wait_for_timeout(900)
    assert apart.in_the_call == [] and phone.open_microphones() == 0
    apart.clean()


def the_talk_opens_by_itself(apart, phone):
    phone.tap("to_the_talk")
    for one in apart.both:
        one.sees_word("lost")
        assert one.open_microphones() == 0, "whoever comes in is muted"
        assert one.button("start_book").count() == 0 and one.button("and_then").count() == 0
    least = apart.stored("SELECT min(furthest) FROM people")[0][0]
    assert apart.stored("SELECT line FROM discussions WHERE ended_at IS NULL") == [(least,)]
    phone.wait_until(lambda: apart.in_the_call == ["agent-svaram", "p-1", "p-2"], why="both are in the call, and Svaram")
    apart.clean()


def a_fact_is_put_right(apart, phone):
    phone.tap("talk")
    phone.button("mute").wait_for()
    phone.page.wait_for_timeout(300)
    assert phone.ask_js("text => window.madeCall.say(text)", MISTAKE[phone.language]) == 1
    for one, label in ((apart.asha, apart.asha.word("label.to", name=FRIEND)), (phone, phone.word("label.to_you"))):
        one.page.locator(".leaf", has_text=LINES[one.language][5]).first.wait_for(timeout=9000)
        one.page.get_by_label(label, exact=True).wait_for(timeout=2000)
    apart.clean()
    phone.tap("mute")


def she_goes_on_reading(apart, phone):
    """Out of the talk to the club's page, and from there her own book goes on at once, by ear as before."""
    line = apart.stored("SELECT line FROM people WHERE id = 2")[0][0]
    phone.tap("label.back")
    apart.asha.sees_word("over.one_left")
    apart.asha.wait_until(lambda: apart.in_the_call == [], why="and she who stays is in no call")
    phone.tap("and_then")
    phone.page.wait_for_url("**/")
    phone.wait_until(lambda: phone.place() == "reading", why="without another press")
    held = phone.button("tap_to_listen")
    if held.count():
        phone.tap("tap_to_listen")
    phone.wait_until(lambda: phone.book()["playing"] and phone.state()["you"]["line"] >= line, why="from where she was")


def the_next_visit(apart):
    asha, meera = apart.both
    to_the_club(meera)
    meera.tap("to_the_talk")
    for phone in apart.both:
        phone.sees_word("lost")
    assert apart.stored("SELECT count(*) FROM discussions") == [(2,)]


def her_name_is_let_in_again(apart):
    asha, meera = apart.both
    asha.tap("label.back")
    asha.page.get_by_role("button", name=asha.word("label.more", name=FRIEND), exact=True).wait_for()
    asha.page.wait_for_timeout(850)
    asha.page.get_by_role("button", name=asha.word("label.more", name=FRIEND), exact=True).click()
    asha.sees(asha.word("cannot_get_in", name=FRIEND))
    asha.is_clean(*TYPED)
    asha.page.wait_for_timeout(850)
    asha.page.get_by_role("button", name=asha.word("let_in_again", name=FRIEND), exact=True).click()
    asha.wait_until(lambda: not asha.state()["page"]["people"][0]["in"], why="nobody has the name")
    meera.wait_until(lambda: apart.in_the_call == [], why="her page is let go, and with it the call")
    meera.page.goto(f"{apart.app.address}/")
    meera.button("read_to_me").wait_for()
    assert apart.stored("SELECT name, furthest >= ? FROM people WHERE id = 2", FIRST + 6) == [(FRIEND, 1)]
