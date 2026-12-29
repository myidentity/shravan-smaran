"""One evening of a club on two phones, from the command that makes the club to the night's end, without one reload: the real server, the real page
and the real Svaram, with a made-up LiveKit and a made-up Sarvam. Once with a club that is made by somebody who reads English, once Kannada: Svaram puts
right by itself what the other one says, and what is said in the maker's language only when it is asked."""

import logging
import sqlite3

import pytest

from server.club import main as make_club
from server.limits import Limits
from server.live import Times
from tests.club_phone import ClubPhone
from tests.made_call import LIBRARY, running
from tests.made_club_svaram import ClubSvaram
from tests.made_night import LINES, TWO_FIRST
from tests.phone import of_night
from tests.stand_in import written
from tests.walk import FONTS, Lines
from tests.walk import browser  # noqa: F401
from tests.worker_discussion_sarvam import HARMLESS, HID
from tests.worker_discussion_sarvam import Sarvam as SarvamOfTheTalk
from tests.worker_stand_ins import Sarvam, looks

pytestmark = pytest.mark.browser
INVITER, GUEST, CLUB = "Rajesh", "Meera", "Sunday readers"
SECRET = "zibbledorf"  # said in private: it may stand nowhere but with whoever said it
LIKED = {"en": "I love the rain in that part.", "kn": "ಆ ಮಳೆ ನನಗೆ ತುಂಬಾ ಇಷ್ಟ."}  # an opinion, and nothing to put right
MISTAKE = {"en": HID, "kn": "ಶ್ಯಾಮ ಕೀಲಿಯನ್ನು ಬಾವಿಯಲ್ಲಿ ಬಚ್ಚಿಟ್ಟ."}
ASKED = {"en": "Where did he hide it?", "kn": "ಅವನು ಅದನ್ನು ಎಲ್ಲಿ ಬಚ್ಚಿಟ್ಟ?"}
FACT = {"en": "The book has it this way:", "kn": "ಪುಸ್ತಕದಲ್ಲಿ ಅದು ಹೀಗಿದೆ:"}
ANSWER = {"en": "He hid it under the mat.", "kn": "ಅವನು ಅದನ್ನು ಚಾಪೆಯ ಕೆಳಗೆ ಬಚ್ಚಿಟ್ಟ."}
PRIVATE = {"en": "It is a brass key.", "kn": "ಅದು ಹಿತ್ತಾಳೆಯ ಕೀಲಿ."}
TYPED = (INVITER, GUEST, CLUB, SECRET)


class Evening:
    """`host` made the club, `friend` opens its link."""

    def __init__(self, app, browser, link, own, languages, sarvams, talk):  # noqa: F811
        self.app, self.link, self.own, self.sarvams, self.talk = app, link, own, sarvams, talk
        self.host, self.friend = [self._phone(browser, language) for language in languages]
        self.both = self.host, self.friend

    @staticmethod
    def _phone(browser, language):  # noqa: F811
        phone = ClubPhone(browser, language)
        phone.context.route("**/page/js/livekit.js", lambda route: route.fulfill(content_type="text/javascript", body=LIBRARY.read_text()))
        phone.context.route(FONTS, lambda route: route.abort())
        return phone

    def clean(self, *said):
        for phone in self.both:
            phone.is_clean(*TYPED, *said)

    def says(self, phone, text):
        assert phone.ask_js("text => window.madeCall.say(text)", text) == 1, "one microphone is open"


@pytest.fixture(params=[("en", "kn"), ("kn", "en")], ids=["host-en", "host-kn"])
def evening(request, tmp_path, made_night, browser, capsys):  # noqa: F811
    sarvams, log, limits = {}, Lines(), Limits(only_when_asked_in=request.param[0])
    talk = SarvamOfTheTalk(of={LIKED["en"]: HARMLESS}, english={LIKED["kn"]: LIKED["en"], MISTAKE["kn"]: HID, ASKED["kn"]: ASKED["en"]})
    logging.getLogger().addHandler(log)
    try:
        with running(
            tmp_path, made_night, lambda person: sarvams.setdefault(person, Sarvam()), times=Times(count=1.5, invitation=3.0),
            club_svaram=lambda room: ClubSvaram(room, talk, limits.only_when_asked()), limits=limits,
        ) as app:  # fmt: skip
            assert make_club(["--inviter", INVITER, "--club", CLUB, "--address", app.address, "--db", str(tmp_path / "club.db")], night=made_night) == 0
            evening = Evening(app, browser, *capsys.readouterr().out.split(), request.param, sarvams, talk)
            evening.log = log
            yield evening
            problems = [error for phone in evening.both for error in phone.errors]
            for phone in evening.both:
                phone.close()
    finally:
        logging.getLogger().removeHandler(log)
    assert problems == []


def test_a_whole_evening_of_a_club(evening):
    the_way_in(evening)
    the_book_begins_for_all(evening)
    a_question_in_private(evening)
    an_invitation_runs_out(evening)
    they_talk(evening)
    a_fact_is_put_right(evening)
    svaram_is_asked(evening)
    back_to_the_book_and_to_the_end(evening)
    nothing_private_has_travelled(evening)


def test_whoever_reads_by_eye_alone_is_answered_aloud_in_a_club_that_reads_together(evening, tmp_path):
    """His find of 29 December 2026: the club's page thought for ever, for the answer had come as in writing."""
    the_way_in(evening)
    the_book_begins_for_all(evening)
    with sqlite3.connect(tmp_path / "club.db", timeout=5) as db:
        assert db.execute("UPDATE people SET way = 'eye' WHERE name = ?", (GUEST,)).rowcount == 1
    a_question_in_private(evening)
    with sqlite3.connect(tmp_path / "club.db", timeout=5) as db:
        assert db.execute("SELECT asks.way, kind, answer FROM questions JOIN asks ON asks.id = questions.ask").fetchall() == [("ear", "answer", PRIVATE[evening.friend.language])]
    evening.friend.tap("and_then")
    evening.friend.wait_until(lambda: evening.friend.place() == "reading" and evening.friend.book()["playing"], why="the book goes on")


def the_way_in(evening):
    host, friend = evening.both
    host.open(evening.own)
    assert "#" not in host.page.url, "the inviter's secret does not stay in the address bar"
    comes_in(host, None)
    friend.open(evening.link)
    friend.sees(friend.words["starting"]["would_like"].format(name=INVITER).rsplit(" ", 2)[0])
    comes_in(friend, GUEST)
    host.sees(GUEST)
    for phone in evening.both:
        phone.sees(phone.word("all_here")[1])
    host.sees_word("speaks_when_asked")
    friend.sees_word("speaks_up")
    evening.clean()


def comes_in(phone, name):
    if name:
        phone.comes_to_the_door(name)
    phone.tap("come_in")
    phone.wait_until(lambda: phone.place() == "room", why="with the others, before the book")


def the_book_begins_for_all(evening):
    host, friend = evening.both
    friend.tap("start_book")
    host.tap("not_yet")
    friend.wait_until(lambda: friend.state()["count"] is None and friend.button("start_book").count(), why="anybody can stop the count")
    host.tap("start_book")
    friend.sees_word("starts", name=INVITER)
    evening.clean()
    for phone in evening.both:
        phone.wait_until(lambda phone=phone: (phone.book() or {}).get("playing"), why="the book is heard, on another's press too")
        assert phone.book()["src"] == f"/sound/{phone.language}.m4a" and phone.open_microphones() == 0
    evening.clean()


def a_question_in_private(evening):
    phone = evening.friend
    sarvam = evening.sarvams.setdefault(2, Sarvam())
    sarvam.checks.append(looks())
    sarvam.writings.append(written(PRIVATE[phone.language]))  # aloud it is written in the language of whoever asks
    phone.tap("ask_for_me")
    phone.wait_until(lambda: phone.ask_js("() => window.madeCall?.rooms.size") == 1, why="in a call of their own")
    evening.host.wait_until(lambda: place_of(evening.host, GUEST) == "paused", why="the other sees that they have stopped, and no more")
    evening.says(phone, f"What is a {SECRET}?")
    phone.sees(PRIVATE[phone.language], timeout=9000)
    phone.is_clean(f"What is a {SECRET}?", *TYPED)
    phone.page.get_by_label(phone.word("just_you")).first.wait_for(timeout=2000)


def place_of(phone, name):
    return next((person["place"] for person in phone.state()["people"] if person["name"] == name), None)


def an_invitation_runs_out(evening):
    """The one who asked in private goes on with the book and lets the invitation pass: the book reads on."""
    host, friend = evening.both
    friend.tap("and_then")
    friend.wait_until(lambda: friend.place() == "reading" and friend.book()["playing"], why="the book goes on")
    host.tap("stop_and_talk")
    host.wait_until(lambda: host.state()["discussion"] and host.place() == "room", why="the talk is open")
    friend.sees_word("wants_to_talk", name=INVITER)
    friend.sees(friend.word("ahead_of_you"))
    evening.clean()
    assert friend.book()["playing"], "the book plays on under it"
    friend.wait_until(lambda: not friend.button("join").count(), 6, "it goes by itself")
    assert friend.place() == "reading" and friend.book()["playing"]


def they_talk(evening):
    host, friend = evening.both
    friend.tap("stop_and_talk")
    friend.wait_until(lambda: friend.place() == "room", why="they have come after all")
    for phone in evening.both:
        assert phone.open_microphones() == 0, "whoever comes in is muted"
        phone.button("talk").wait_for()
        phone.button("ask_svaram").wait_for()
    host.tap("talk")
    host.button("mute").wait_for()
    label = friend.word("label.mic_on", name=INVITER)
    friend.wait_until(lambda: friend.page.get_by_label(label).count(), why="the other sees the open microphone")
    evening.says(host, LIKED[host.language])
    friend.wait_until(lambda: friend.page.get_by_label(friend.word("label.speaking", name=INVITER)).count(), why="and who speaks")
    host.page.wait_for_timeout(1200)
    evening.says(host, MISTAKE[host.language])
    host.page.wait_for_timeout(2500)
    host.tap("mute")
    assert host.open_microphones() == 0
    friend.tap("talk")
    friend.button("mute").wait_for()
    friend.page.wait_for_timeout(300)
    evening.says(friend, LIKED[friend.language])
    friend.page.wait_for_timeout(2500)
    friend.tap("mute")
    assert not any(FACT[phone.language] in phone.shown[1] for phone in evening.both), "a harmless remark is left alone, and so is all that the host says"


def a_fact_is_put_right(evening):
    friend = evening.friend
    friend.tap("talk")
    friend.button("mute").wait_for()
    friend.page.wait_for_timeout(300)
    evening.says(friend, MISTAKE[friend.language])
    for phone in evening.both:
        phone.sees(FACT[phone.language], timeout=9000)
        phone.page.locator(".leaf", has_text=LINES[phone.language][5]).first.wait_for(timeout=2000)
    evening.clean()
    friend.tap("mute")


def svaram_is_asked(evening):
    host, friend = evening.both
    host.page.wait_for_timeout(1500)  # until Svaram has finished
    host.tap("ask_svaram")
    host.button("done").wait_for()
    friend.sees_word("asks_svaram", name=INVITER)
    host.page.wait_for_timeout(300)
    evening.says(host, ASKED[host.language])
    host.tap("done")
    for phone in evening.both:
        phone.sees(ANSWER[phone.language], timeout=9000)
        assert not phone.page.locator(".board .leaf").count(), "under an answer stands no sentence of the book"
    evening.clean(ASKED[host.language])


def back_to_the_book_and_to_the_end(evening):
    """ "And then?" takes only the one who presses back to the book; one is left, and is told why the talk is over."""
    host, friend = evening.both
    friend.tap("and_then")
    friend.wait_until(lambda: friend.place() == "reading" and friend.book()["playing"], why="the book goes on")
    host.sees_word("over.one_left")
    assert host.place() == "room" and host.open_microphones() == 0
    host.tap("and_then")
    for phone in evening.both:
        phone.wait_until(lambda phone=phone: phone.place() == "ended", 20, "the night's end")
        phone.sees(of_night(phone.word("the_end")[0], phone.words))
    evening.clean()
    friend.tap("talk_with_others")
    friend.wait_until(lambda: friend.place() == "room" and friend.state()["you"]["line"] == TWO_FIRST, why="with the others again, and the next night is theirs")
    friend.tap("label.back")
    friend.wait_until(lambda: friend.place() == "door", why="out")


def nothing_private_has_travelled(evening):
    """The wall, both ways: what was asked in private is in nothing of the talk, what the talk said in nothing of the private question."""
    asked_alone, talked = evening.sarvams[2].everything_asked, evening.talk.everything_asked
    assert SECRET in asked_alone and SECRET not in talked
    assert HID not in asked_alone and HID in talked
    assert not any(SECRET in line or HID in line for line in evening.log.lines), "nobody's words in a log"
    sent = evening.app.call.sent
    assert not any(SECRET in text for _, who, text in sent if who != "p-2")
