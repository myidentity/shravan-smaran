"""One visit to the open evening without a reload, in each language, from `/club` to a card at `/`: the real page, the real server and the real Svaram, with a made-up LiveKit and
a made-up Sarvam. She has never been here before. Whoever reads the test reads what she sees."""

import json
import logging

import pytest

from server.live import Times
from tests.evening_phone import EveningPhone
from tests.made_call import LIBRARY, running
from tests.made_club_svaram import ClubSvaram
from tests.made_evening import FROM, TURNS
from tests.made_night import FIRST, LAST, LINES, _tone
from tests.page_server import PAGE
from tests.walk import FONTS, Lines
from tests.walk import browser  # noqa: F401
from tests.worker_discussion_sarvam import HARMLESS, HID
from tests.worker_discussion_sarvam import Sarvam as SarvamOfTheTalk
from tests.worker_stand_ins import Sarvam

pytestmark = pytest.mark.browser
LIKED = {"en": "I love the rain in that part.", "kn": "ಆ ಮಳೆ ನನಗೆ ತುಂಬಾ ಇಷ್ಟ."}
STARTS = PAGE / "js" / "open_evening" / "starts.js"
ASKED = {"en": "Where did he hide it?", "kn": "ಅವನು ಅದನ್ನು ಎಲ್ಲಿ ಬಚ್ಚಿಟ್ಟ?"}
ANSWER = {"en": "He hid it under the mat.", "kn": "ಅವನು ಅದನ್ನು ಚಾಪೆಯ ಕೆಳಗೆ ಬಚ್ಚಿಟ್ಟ."}
FACT = {"en": "The book has it this way:", "kn": "ಪುಸ್ತಕದಲ್ಲಿ ಅದು ಹೀಗಿದೆ:"}
LONG = 1.0  # seconds of each sound


@pytest.fixture
def sounds(made_night):
    """A plain tone for each turn in each language; they are taken away again, for the made-up night is the same for all tests."""
    made = []
    for language in ("en", "kn"):
        for number in range(1, len(TURNS) + 1):
            made.append(made_night.sounds / language / f"evening-{number}.m4a")
            source = made[-1].with_name(f"tone-{number}") / "tone.m4a"
            _tone(source, LONG, 200 + 50 * number)
            source.rename(made[-1])
            source.parent.rmdir()
    yield made
    for sound in made:
        sound.unlink()


class Visit:
    def __init__(self, app, browser, code, talk, log):  # noqa: F811
        self.app, self.talk, self.log, self.phone = app, talk, log, EveningPhone(browser, code)
        self.phone.context.route("**/page/js/livekit.js", lambda route: route.fulfill(content_type="text/javascript", body=LIBRARY.read_text()))
        self.phone.context.route(FONTS, lambda route: route.abort())

    def states(self):
        return [message for message in map(json.loads, self.phone.told) if message["t"] == "state"]

    def says(self, text):
        assert self.phone.ask_js("text => window.madeCall.say(text)", text) == 1, "one microphone is open"

    def began(self, part):
        """When each sound whose address holds this was first heard."""
        return [one["at"] for one in self.phone.ask_js("() => window.__phone.began") if part in (one["src"] or "")]

    def taps(self, word):
        return [one["at"] for one in self.phone.ask_js("() => window.__phone.taps") if word in one["on"]]


@pytest.fixture(params=["en", "kn"])
def visit(request, tmp_path, made_night, sounds, browser):  # noqa: F811
    code, log = request.param, Lines()
    of = {turn["said"]["en"]: HARMLESS for turn in TURNS if turn["said"]["en"] != HID} | {LIKED["en"]: HARMLESS}
    talk = SarvamOfTheTalk(of=of, english={LIKED["kn"]: LIKED["en"], ASKED["kn"]: ASKED["en"]})
    logging.getLogger().addHandler(log)
    try:
        with running(
            tmp_path, made_night, lambda person: Sarvam(), times=Times(count=2.0), club_svaram=lambda room: ClubSvaram(room, talk),
        ) as app:  # fmt: skip
            visit = Visit(app, browser, code, talk, log)
            yield visit
            errors = visit.phone.errors
            visit.phone.close()
    finally:
        logging.getLogger().removeHandler(log)
    assert errors == []


def test_a_visit_from_join_now_to_a_card(visit):
    nobody_to_read_with(visit)
    the_count(visit)
    the_book_reads_the_end_of_the_night(visit)
    the_three_have_their_turns(visit)
    it_is_hers(visit)
    svaram_is_asked(visit)
    the_night_is_over(visit)
    a_card_at_her_own_book(visit)
    nothing_has_travelled(visit)


def nobody_to_read_with(visit):
    phone = visit.phone
    phone.open(f"{visit.app.address}/club")
    phone.sees_word("nobody")
    phone.sees(phone.word("not_real")[1])
    phone.is_clean()
    assert phone.button("start_own").count() == ("= true" in STARTS.read_text(encoding="utf-8")), "no word of what cannot be done yet"
    phone.tap("join")


def the_count(visit):
    phone = visit.phone
    phone.page.locator(".counted").wait_for()
    assert phone.page.locator(".bench li").count() == 4, "all four are in sight"
    phone.is_clean()
    phone.tap("not_yet")
    phone.sees_word("nobody")
    phone.tap("join")
    phone.page.locator(".counted").wait_for()


def the_book_reads_the_end_of_the_night(visit):
    phone = visit.phone
    phone.wait_until(lambda: phone.place() == "reading" and phone.book()["playing"], why="the book is heard")
    first = next(state for state in visit.states() if state["you"]["place"] == "reading")
    assert first["you"]["line"] == FROM
    phone.sees(LINES[phone.language][FROM])
    phone.is_clean()
    phone.tap("stop")
    phone.sees(phone.word("stopped")[0])
    phone.is_clean()
    for away in ("ask_for_me", "ask", "stop_and_talk"):
        assert not phone.button(away).count(), "there is no call with the book"
    assert not visit.app.call.rooms and not visit.app.call.svarams, "and nobody is in one"
    phone.tap("and_then")
    phone.wait_until(lambda: phone.place() == "room" and phone.state()["discussion"], 12, "the talk opens by itself after the last line")
    assert phone.open_microphones() == 0 and phone.button("talk").count() == 1


def the_three_have_their_turns(visit):
    phone = visit.phone
    words = [turn["said"][phone.language] for turn in TURNS]
    phone.page.get_by_label(phone.word("label.speaking", name=phone.word("names")[0])).wait_for(timeout=6000)
    phone.sees(words[0])
    phone.is_clean()
    phone.sees(words[1], timeout=8000)
    phone.is_clean()
    phone.sees(FACT[phone.language], timeout=9000)
    phone.page.locator(".leaf", has_text=LINES[phone.language][5]).first.wait_for(timeout=2000)
    phone.page.get_by_label(phone.word("label.to", name=phone.word("names")[2])).wait_for()
    phone.is_clean()
    phone.sees(words[2], timeout=9000)
    assert not phone.page.locator(".board").count()
    heard = visit.began("//")  # what the page holds of a sound has an address of its own
    ended = [at for at in phone.ask_js("() => window.__phone.silenced.filter((one) => one.book).map((one) => one.at)") if at < heard[0]]
    assert len(heard) == len(TURNS) and heard[0] - ended[-1] < 3000, "from the last line to the first of the three"


def it_is_hers(visit):
    phone = visit.phone
    now, how = phone.word("now_you").split(". ", 1)
    phone.sees(f"{now}.", timeout=9000)
    phone.sees(how)
    phone.is_clean()
    phone.tap("talk")
    phone.button("mute").wait_for()
    three, svaram = phone.word("cannot_hear").split(". ", 1)
    phone.sees(f"{three}.")
    phone.sees(svaram)
    phone.is_clean()
    phone.page.wait_for_timeout(300)
    visit.says(LIKED[phone.language])
    phone.page.wait_for_timeout(2500)
    phone.tap("mute")
    assert phone.open_microphones() == 0


def svaram_is_asked(visit):
    phone = visit.phone
    phone.tap("ask_svaram")
    phone.button("done").wait_for()
    phone.page.wait_for_timeout(400)
    visit.says(ASKED[phone.language])
    phone.tap("done")
    phone.sees(ANSWER[phone.language], timeout=9000)
    phone.is_clean(ASKED[phone.language])
    phone.page.wait_for_timeout(1500)


def the_night_is_over(visit):
    phone = visit.phone
    phone.tap("and_then")
    phone.sees(phone.word("the_end")[0])
    phone.is_clean()
    phone.wait_until(lambda: not visit.app.call.rooms, 5, "no call is open any more")
    assert not phone.page.locator(".of-wood, .puppet").count(), "the three have gone"
    assert phone.state()["you"]["line"] == LAST


def a_card_at_her_own_book(visit):
    phone = visit.phone
    phone.tap("see")
    phone.page.wait_for_url("**/")
    phone.sees(phone.words["alone"]["promise"][0])
    phone.wait_until(lambda: phone.state()["t"] == "reader", why="her own book")
    reader = phone.state()
    assert reader["cards"] == {"has": True, "today": True}
    assert (reader["you"]["language"], reader["you"]["line"], reader["you"]["furthest"]) == (phone.language, FIRST, FIRST - 1), "and it has not moved"
    phone.tap("read_to_me")
    phone.wait_until(lambda: phone.place() == "reading", why="her own book begins at its beginning")
    phone.tap("label.back")
    phone.page.locator('button[data-press="cards"]').wait_for()
    phone.page.wait_for_timeout(850)
    phone.page.locator('button[data-press="cards"]').click()
    phone.wait_until(lambda: any(json.loads(text)["t"] == "cards" for text in phone.told), why="her cards")
    assert len(next(json.loads(text) for text in phone.told if json.loads(text)["t"] == "cards")["cards"]) == 3


def nothing_has_travelled(visit):
    assert not any(LIKED["en"] in line or HID in line for line in visit.log.lines), "nobody's words in a log"
    written = [name for name, _ in visit.talk.asked_to_write]
    assert written.count("answer") == 1 and written.count("english") == (2 if visit.phone.language == "kn" else 0), "nothing of the three was asked for"
    assert not any("discuss" in text or '"ask"' in text for text in visit.phone.sent if '"t"' in text)
