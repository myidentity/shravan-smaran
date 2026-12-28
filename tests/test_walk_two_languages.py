"""A talk of two who read the book in different languages: what one says aloud stands on the other's page in the other's language, with the speaker's own words under it. Once the host reads
English and the guest Kannada, once the other way round. The real server, the real page and the real Svaram, with a made-up LiveKit and a made-up Sarvam."""

import logging
import sqlite3

import pytest

from server.club import main as make_club
from server.limits import Limits
from server.live import Times
from tests.made_call import running
from tests.made_club_svaram import ClubSvaram
from tests.test_walk_together import ANSWER, ASKED, CLUB, GUEST, INVITER, Evening, comes_in
from tests.walk import Lines
from tests.walk import browser  # noqa: F401
from tests.worker_discussion_sarvam import Sarvam as SarvamOfTheTalk
from tests.worker_stand_ins import Sarvam

pytestmark = pytest.mark.browser
OTHER = {"en": "kn", "kn": "en"}
HERS = {"en": "My mother used to say just this too.", "kn": "ನನ್ನ ಅಮ್ಮನೂ ಹೀಗೇ ಹೇಳುತ್ತಿದ್ದರು."}  # said in one, it comes in the other
FOR_SVARAM = "She says that her mother said so too."


@pytest.fixture
def talk(request, tmp_path, made_night, browser, capsys):  # noqa: F811
    """Both are in the talk, muted. The parameter: (the host's language, the guest's), and what `--put-across` names."""
    (languages, put_across), log = request.param, Lines()
    limits = Limits(put_across=put_across)
    sarvam = SarvamOfTheTalk(
        english={HERS["kn"]: FOR_SVARAM, HERS["en"]: FOR_SVARAM, ASKED["kn"]: ASKED["en"]},
        lines={say[code]: say[OTHER[code]] for say in (HERS, ASKED) for code in OTHER},
    )  # fmt: skip
    logging.getLogger().addHandler(log)
    try:
        with running(
            tmp_path, made_night, lambda person: Sarvam(), times=Times(count=1.5), limits=limits,
            club_svaram=lambda room: ClubSvaram(room, sarvam, limits.only_when_asked(), limits.directions()),
        ) as app:  # fmt: skip
            assert make_club(["--inviter", INVITER, "--club", CLUB, "--address", app.address, "--db", str(tmp_path / "club.db")], night=made_night) == 0
            evening = Evening(app, browser, *capsys.readouterr().out.split(), languages, {}, sarvam)
            evening.store = tmp_path / "club.db"
            _into_the_talk(evening)
            yield evening
            problems = [error for phone in evening.both for error in phone.errors]
            for phone in evening.both:
                phone.close()
            with sqlite3.connect(tmp_path / "club.db") as db:
                stored = "\n".join(db.iterdump())
    finally:
        logging.getLogger().removeHandler(log)
    assert problems == []
    for words in (*HERS.values(), *ASKED.values()):
        assert not any(words in line for line in log.lines), "nobody's words in a log"
    assert not any(words in stored for words in (HERS[OTHER[languages[0]]], ASKED["kn"])), "what was said is kept in English, for Svaram, and no line for a page is"


def _into_the_talk(evening):
    host, friend = evening.both
    host.open(evening.own)
    comes_in(host, None)
    friend.open(evening.link)
    comes_in(friend, GUEST)
    friend.tap("start_book")
    for phone in evening.both:
        phone.wait_until(lambda phone=phone: (phone.book() or {}).get("playing"), why="the book is heard")
    host.tap("stop_and_talk")
    friend.sees_word("wants_to_talk", name=INVITER)
    friend.tap("join")
    friend.wait_until(lambda: friend.place() == "room", why="in the talk")


def on(phone):
    """What one of the others said, as it stands there: the line, and where there is room for them the speaker's own words and what put it across; or None."""
    return phone.page.locator(".across > p").all_inner_texts() or None


def speaks(evening, phone, words):
    phone.tap("talk")
    phone.button("mute").wait_for()
    phone.page.wait_for_timeout(300)
    evening.says(phone, words)


def sees_the_line(phone, words):
    """`words`: {language: the same}. In this phone's language, and under it as it was said."""
    mine, theirs = phone.language, OTHER[phone.language]
    phone.wait_until(lambda: on(phone) and on(phone)[0] == words[mine], 6, "the line stands there")
    sign = phone.word("put_across", language=phone.words["together"]["languages"][theirs])
    assert on(phone) == [words[mine], words[theirs], sign] and phone.page.locator(".across .own").get_attribute("lang") == theirs


@pytest.mark.parametrize("talk", [(("en", "kn"), "kn-en,en-kn"), (("kn", "en"), "kn-en,en-kn")], indirect=True, ids=["host-en", "host-kn"])
def test_what_one_says_stands_on_the_others_page_in_the_others_language(talk):
    host, friend = talk.both
    speaks(talk, host, HERS[host.language])
    sees_the_line(friend, HERS)
    assert on(host) is None, "nobody is told what they said themselves"
    friend.is_clean(INVITER, GUEST, CLUB, HERS[host.language])
    host.tap("mute")
    friend.tap("ask_svaram")
    friend.button("done").wait_for()
    friend.page.wait_for_timeout(300)
    talk.says(friend, ASKED[friend.language])
    friend.tap("done")
    sees_the_line(host, ASKED)
    for phone in talk.both:
        phone.sees(ANSWER[phone.language], timeout=9000)
    assert on(host)[0] == ASKED[host.language], "Svaram's answer does not take it away"
    friend.tap("and_then")
    host.wait_until(lambda: on(host) is None, why="it goes with whoever said it")


@pytest.mark.parametrize("talk", [(("en", "kn"), ""), (("en", "kn"), "kn-en")], indirect=True, ids=["switched off", "not in this direction"])
def test_where_the_option_does_not_name_it_nothing_is_asked_and_nothing_comes(talk):
    host, friend = talk.both
    speaks(talk, host, HERS["en"])
    friend.wait_until(lambda: _written_down(talk) == [(HERS["en"],)], why="Svaram has heard it")
    friend.page.wait_for_timeout(1500)
    assert on(friend) is None and "line" not in talk.talk.names()


def _written_down(talk):
    with sqlite3.connect(talk.store) as db:
        return db.execute("SELECT english FROM said").fetchall()
