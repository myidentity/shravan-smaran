"""The open evening with everything real but LiveKit and Sarvam, when something comes between: the page is loaded again at every step, the server starts anew, two visit at once, and
the rupees end on the way."""

import json
import logging

import pytest

from server.live import Times
from tests.evening_phone import EveningPhone
from tests.made_call import LIBRARY, running
from tests.made_club_svaram import ClubSvaram
from tests.made_evening import TURNS
from tests.made_written import MadeWritten
from tests.phone import of_night
from tests.test_walk_evening import FACT, sounds  # noqa: F401 (sounds is a fixture)
from tests.walk import FONTS, Lines
from tests.walk import browser  # noqa: F401
from tests.worker_discussion_sarvam import HARMLESS, HID
from tests.worker_discussion_sarvam import Sarvam as SarvamOfTheTalk
from tests.worker_stand_ins import Sarvam

pytestmark = pytest.mark.browser
SAID = [turn["said"]["en"] for turn in TURNS]


class Banyan:
    def __init__(self, app, browser, written):  # noqa: F811
        self.app, self.browser, self.written, self.phones = app, browser, written, []

    def phone(self, code="en"):
        phone = EveningPhone(self.browser, code)
        phone.context.route("**/page/js/livekit.js", lambda route: route.fulfill(content_type="text/javascript", body=LIBRARY.read_text()))
        phone.context.route(FONTS, lambda route: route.abort())
        self.phones.append(phone)
        phone.open(f"{self.app.address}/club")
        return phone


@pytest.fixture
def banyan(request, tmp_path, made_night, sounds, browser):  # noqa: F811
    of = {said: HARMLESS for said in SAID if said != HID}
    talk, written, log = SarvamOfTheTalk(of=of), MadeWritten(), Lines()
    logging.getLogger().addHandler(log)
    times = getattr(request, "param", Times(count=1.0))
    try:
        with running(
            tmp_path, made_night, lambda person: Sarvam(), times=times, club_svaram=lambda room: ClubSvaram(room, talk), make_written=lambda app: written,
        ) as app:  # fmt: skip
            made = Banyan(app, browser, written)
            yield made
            errors = [error for phone in made.phones for error in phone.errors]
            for phone in made.phones:
                phone.close()
    finally:
        logging.getLogger().removeHandler(log)
    assert errors == []


def anew(phone):
    """The page is loaded again."""
    phone.told.clear()
    phone.page.reload()
    phone.page.wait_for_selector("button")


def test_loaded_again_at_every_step(banyan):
    phone = banyan.phone()
    phone.tap("join")
    phone.page.locator(".counted").wait_for()
    anew(phone)
    phone.wait_until(lambda: (phone.book() or {}).get("playing"), why="this browser lets a page sound that is loaded again; one that does not: page_evening_screens.py")
    phone.is_clean()
    anew(phone)
    phone.sees(phone.word("stopped")[0])
    phone.is_clean()
    phone.tap("and_then")
    phone.sees(SAID[0], timeout=12_000)
    phone.sees(SAID[1], timeout=9000)
    anew(phone)
    phone.sees(SAID[1], timeout=6000)  # it was not over, so it is said anew; the first one is not
    phone.is_clean()
    assert not phone.page.get_by_text(SAID[0]).count()
    phone.tap("tap_to_listen")
    phone.sees(FACT["en"], timeout=9000)
    phone.sees(SAID[2], timeout=9000)
    phone.sees(phone.word("now_you").split(". ")[0] + ".", timeout=9000)
    anew(phone)
    phone.sees(phone.word("now_you").split(". ")[0] + ".", timeout=6000)
    phone.tap("tap_to_listen")
    phone.tap("end")
    phone.sees(of_night(phone.word("heard_the_end")[0], phone.words))
    anew(phone)
    phone.sees_word("nobody")
    phone.is_clean()


def test_the_server_starts_anew_in_the_middle_of_the_talk(banyan):
    phone = banyan.phone()
    phone.tap("join")
    phone.sees(SAID[1], timeout=15_000)
    banyan.app.stop()
    banyan.app.start()
    phone.sees(SAID[2], timeout=20_000)
    phone.sees(phone.word("now_you").split(". ")[0] + ".", timeout=9000)
    phone.is_clean()
    phone.tap("end")
    phone.sees(of_night(phone.word("heard_the_end")[0], phone.words))


def test_two_visit_at_once_and_neither_hears_or_sees_the_other(banyan):
    one, two = banyan.phone("en"), banyan.phone("kn")
    for phone in (one, two):
        phone.tap("join")
    for phone in (one, two):
        phone.sees(TURNS[0]["said"][phone.language], timeout=15_000)
    rooms = {room: people for room, people in banyan.app.call.rooms.items() if people}
    assert len(rooms) == 2 and all(len([who for who in people if who.startswith("p-")]) == 1 for people in rooms.values())
    one.tap("label.back")
    one.sees_word("nobody")
    two.sees(TURNS[2]["said"]["kn"], timeout=20_000)
    for phone in (one, two):
        phone.is_clean()
        assert {person["name"] for text in phone.told if (state := json.loads(text))["t"] == "state" for person in state["people"]} <= {"Leela", "Arun", "Dev"}


@pytest.mark.parametrize("banyan", [Times(count=1.0, evening_last_words=1.0)], indirect=True)
def test_the_rupees_end_on_the_way(banyan):
    phone = banyan.phone()
    phone.tap("join")
    phone.sees(SAID[0], timeout=15_000)
    banyan.written.used_up = "talk"
    that_was, still = phone.word("that_was").split(". ")
    phone.sees(f"{that_was}.", timeout=6000)
    phone.sees(still)
    phone.is_clean()
    phone.wait_until(lambda: not banyan.app.call.rooms, 5, "no call is open")
    banyan.written.a_visit = False
    phone.tap("label.back")
    phone.sees(phone.word("over_today").split(". ")[1])
    phone.is_clean()


@pytest.mark.parametrize("banyan", [Times(count=1.0, evening_quiet=14.0)], indirect=True)
def test_when_nothing_is_said_or_pressed_for_long_it_is_over_but_not_while_the_three_have_their_turns(banyan):
    phone = banyan.phone()
    phone.tap("join")
    phone.sees(phone.word("now_you").split(". ")[0] + ".", timeout=30_000)
    phone.sees(of_night(phone.word("heard_the_end")[0], phone.words), timeout=17_000)
