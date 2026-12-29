"""A talk of three on three phones, who read the book in English, in Kannada and in Hindi: what stands on each page of what each says aloud, of what Svaram answers and of whom it puts right.
The real server, the real page and the real Svaram, with the options with which Hindi is let into a talk, a made-up LiveKit and a made-up Sarvam. No reader of Hindi or Kannada has read it."""

import logging
import sqlite3

import pytest

from server.club import main as make_club
from server.limits import DIRECTIONS, Limits
from server.live import Times
from tests.made_call import running
from tests.made_club_svaram import ClubSvaram
from tests.made_hindi import opened, with_hindi
from tests.made_night import LINES, night_in
from tests.test_walk_together import Evening, comes_in
from tests.test_walk_two_languages import on, speaks
from tests.walk import Lines
from tests.walk import browser  # noqa: F401
from tests.worker_discussion_sarvam import ACROSS, HARMLESS, HID
from tests.worker_discussion_sarvam import Sarvam as SarvamOfTheTalk
from tests.worker_stand_ins import Sarvam

pytestmark = pytest.mark.browser
RAVI, BINA, MEERA, CLUB = "Ravi", "Bina", "Meera", "Sunday readers"
TYPED = (RAVI, BINA, MEERA, CLUB)
LIMITS = Limits(languages="en,kn,hi", languages_of_talks="en,kn,hi", only_when_asked_in="hi", put_across=",".join(DIRECTIONS))
MOTHER = {"en": "My mother used to say just this too.", "kn": "ನನ್ನ ಅಮ್ಮನೂ ಹೀಗೇ ಹೇಳುತ್ತಿದ್ದರು.", "hi": "मेरी माँ भी यही कहा करती थीं।"}
RAIN = {"en": "It always rained in our village.", "kn": "ನಮ್ಮ ಊರಲ್ಲಿ ಯಾವಾಗಲೂ ಮಳೆ.", "hi": "हमारे गाँव में हमेशा बारिश होती थी।"}
MISTAKE = {"en": HID, "kn": "ಶ್ಯಾಮ ಕೀಲಿಯನ್ನು ಬಾವಿಯಲ್ಲಿ ಬಚ್ಚಿಟ್ಟ.", "hi": "श्याम ने चाबी कुएँ में छिपाई थी।"}
ASKED = {"en": "Where did he hide it?", "hi": "उसने उसे कहाँ छिपाया?"}
ANSWER = {"en": "He hid it under the mat.", "kn": "ಅವನು ಅದನ್ನು ಚಾಪೆಯ ಕೆಳಗೆ ಬಚ್ಚಿಟ್ಟ.", "hi": "उसने उसे चटाई के नीचे छिपाया।"}


@pytest.fixture
def three(tmp_path, browser, capsys):  # noqa: F811
    """All of them in the talk, muted: `three.en`, `three.kn` and `three.hi`."""
    book = night_in(tmp_path / "book")
    night, log = opened(book, with_hindi(tmp_path, book)), Lines()
    english = {say[code]: say["en"] for say in (MOTHER, RAIN, MISTAKE, ASKED) for code in say if code != "en"}
    sarvam = SarvamOfTheTalk(english=english, of={MOTHER["en"]: HARMLESS, RAIN["en"]: HARMLESS}, answers=["\n".join(f"{code}\t{text}" for code, text in ANSWER.items())])
    logging.getLogger().addHandler(log)
    try:
        with running(
            tmp_path, night, lambda person: Sarvam(), times=Times(count=1.5), limits=LIMITS,
            club_svaram=lambda room: ClubSvaram(room, sarvam, LIMITS.only_when_asked(), LIMITS.directions()),
        ) as app:  # fmt: skip
            assert make_club(["--inviter", RAVI, "--club", CLUB, "--address", app.address, "--db", str(tmp_path / "club.db")], night=night) == 0
            talk = Evening(app, browser, *capsys.readouterr().out.split(), ("en", "kn"), {}, sarvam)
            (talk.en, talk.kn), talk.hi = talk.both, talk._phone(browser, "hi")
            talk.all, talk.store = (talk.en, talk.kn, talk.hi), tmp_path / "club.db"
            _into_the_talk(talk)
            yield talk
            problems = [error for phone in talk.all for error in phone.errors]
            for phone in talk.all:
                phone.close()
    finally:
        logging.getLogger().removeHandler(log)
    assert problems == []
    assert not [words for say in (MOTHER, RAIN, MISTAKE, ASKED) for words in say.values() if any(words in line for line in log.lines)], "nobody's words in a log"


def _into_the_talk(talk):
    talk.en.open(talk.own)
    comes_in(talk.en, None)
    for phone, name in ((talk.kn, BINA), (talk.hi, MEERA)):
        phone.open(talk.link)
        comes_in(phone, name)
    talk.kn.tap("start_book")
    for phone in talk.all:
        phone.wait_until(lambda phone=phone: (phone.book() or {}).get("playing"), why="the book is heard")
        phone.wait_until(lambda phone=phone: phone.book()["at"] > 3.5, 12, "past the line that will put somebody right")
    talk.en.tap("stop_and_talk")
    for phone in (talk.kn, talk.hi):
        phone.sees_word("wants_to_talk", name=RAVI)
        phone.tap("join")
        phone.wait_until(lambda phone=phone: phone.place() == "room", why="in the talk")


def written_down(talk):
    with sqlite3.connect(talk.store) as db:
        return [english for (english,) in db.execute("SELECT english FROM said")]


def line_on(phone, of, said):
    """That what somebody said in the language `of` stands there in this phone's: the line, their own words, and what put it across."""
    names = {"en": "English", "kn": "Kannada", "hi": "Hindi"}
    phone.wait_until(lambda: (on(phone) or [None, None])[1] == said, 6, "their own words stand there")
    assert on(phone) == [ACROSS[names[phone.language]], said, phone.word("put_across", language=phone.words["together"]["languages"][of])]


def says(talk, phone, words):
    """With a microphone that is open for this alone."""
    speaks(talk, phone, words)
    phone.page.wait_for_timeout(700)  # until the ear has it all
    phone.tap("mute")


def test_three_who_read_in_three_languages_talk_together(three):
    what_two_of_them_say_stands_on_the_page_in_hindi(three)
    what_is_said_in_hindi_stands_on_nobodys_page_and_svaram_has_heard_it(three)
    svaram_answers_the_one_who_asks_in_hindi_and_each_reads_it_in_theirs(three)
    svaram_puts_right_what_was_said_in_english_and_not_what_was_said_in_hindi(three)


def what_two_of_them_say_stands_on_the_page_in_hindi(talk):
    says(talk, talk.en, MOTHER["en"])
    for phone in (talk.kn, talk.hi):
        line_on(phone, "en", MOTHER["en"])
    says(talk, talk.kn, RAIN["kn"])
    for phone in (talk.en, talk.hi):
        line_on(phone, "kn", RAIN["kn"])
    talk.hi.is_clean(*TYPED, RAIN["kn"])


def what_is_said_in_hindi_stands_on_nobodys_page_and_svaram_has_heard_it(talk):
    before = [on(phone) for phone in talk.all]
    says(talk, talk.hi, MOTHER["hi"])
    talk.hi.wait_until(lambda: written_down(talk).count(MOTHER["en"]) == 2, why="Svaram has heard it")
    talk.hi.page.wait_for_timeout(1500)
    assert [on(phone) for phone in talk.all] == before and not any(MOTHER["hi"] in repr(request) for request in talk.talk.asked("line"))


def svaram_answers_the_one_who_asks_in_hindi_and_each_reads_it_in_theirs(talk):
    talk.hi.tap("ask_svaram")
    talk.hi.button("done").wait_for()
    talk.hi.page.wait_for_timeout(300)
    talk.says(talk.hi, ASKED["hi"])
    talk.hi.tap("done")
    for phone in talk.all:
        phone.sees(ANSWER[phone.language], timeout=9000)
    talk.hi.is_clean(*TYPED, RAIN["kn"])


def svaram_puts_right_what_was_said_in_english_and_not_what_was_said_in_hindi(talk):
    says(talk, talk.hi, MISTAKE["hi"])
    talk.hi.wait_until(lambda: written_down(talk).count(HID) == 1, why="Svaram has heard it")
    talk.hi.page.wait_for_timeout(3000)
    assert talk.talk.asked("read") == [] or HID not in repr(talk.talk.asked("read")), "in Hindi it waits until it is asked"
    says(talk, talk.en, MISTAKE["en"])
    for phone in talk.all:
        phone.sees(phone.words["svaram"]["this_way"], timeout=9000)
        phone.sees(LINES[phone.language][5])
    talk.hi.is_clean(*TYPED, HID, RAIN["kn"])  # that line stands until the next one comes
