"""A club that anybody may find, whole, on two phones and in both languages, by the presses of the pages alone and without a reload: one starts it, open, and is on its page; somebody whom she does not
know comes by its address, is told nobody's name before they are in it, and writes, once in a way that cannot stand there; she takes them out, their page is at their own book, and shuts the door; and
they find that nobody new comes in. The real server and the real pages, with a guard that asks nobody."""

import json
import logging

import pytest

from server.live import Times
from tests.guard_stand_ins import MadeGuard
from tests.made_call import running
from tests.starting_walk import Phone
from tests.test_walk_letters import MOTHER, SAID, SHY, Written, finishes_the_night, waits_for_the_page, went, writes
from tests.walk import Lines
from tests.walk import browser  # noqa: F401
from tests.worker_stand_ins import Sarvam
from worker.guard import NOT

pytestmark = pytest.mark.browser
ASHA, FARIDA = "Asha", "Farida"
KNIT = {"en": "Hear the book, and knit.", "kn": "ಪುಸ್ತಕ ಕೇಳುತ್ತಾ ಹೆಣೆಯೋಣ."}
BAD = {"en": "Zibbledorf, call me.", "kn": "ಜಿಬಲ್‌ಡಾರ್ಫ್, ಕರೆ ಮಾಡಿ."}
TYPED = [ASHA, FARIDA, *SAID, *KNIT.values(), *BAD.values()]


class Guarded(Written):
    def __init__(self):
        super().__init__()
        self.guard = MadeGuard()
        self.guard.of = {words: NOT for words in BAD.values()}


@pytest.fixture(params=[("en", "kn"), ("kn", "en")], ids=["asha-en", "asha-kn"])
def two(request, tmp_path, made_night, browser):  # noqa: F811
    log = Lines()
    logging.getLogger().addHandler(log)
    try:
        with running(tmp_path, made_night, lambda person: Sarvam(), times=Times(count=1.5), make_written=lambda app: Guarded()) as app:
            phones = [Phone(browser, code, TYPED) for code in request.param]
            for phone in phones:
                phone.typed.append(phones[0].words["starting"]["sunday_readers"])  # the club's name stays as she left it, in her language
            yield app, *phones
            errors = [error for phone in phones for error in phone.errors]
            for phone in phones:
                phone.close()
    finally:
        logging.getLogger().removeHandler(log)
    assert errors == [] and not [line for line in log.lines if any(one in line for one in TYPED)], "nobody's words and nobody's name in a log"


def own(phone, key, **values):
    return phone.words["open_club"][key].format(**values)


def test_from_an_open_club_to_a_door_that_is_shut(two):
    app, asha, farida = two
    address = she_starts_it(app, asha)
    they_come_by_its_address_and_are_told_nobodys_name(farida, address)
    both_stand_on_its_page(asha, farida)
    what_she_was_told_of_is_there(asha)
    a_letter_goes_through_the_guard(farida, asha)
    she_takes_them_out(asha, farida)
    she_shuts_the_door(asha)
    they_find_that_nobody_new_comes_in(farida, address)
    club = "/c/" + address.rsplit("/", 1)[1]
    assert (went(asha), went(farida)) == (["/club", club], [club, "/", club, "/", club, "/club"]), "by the presses alone, and nothing was loaded anew"


def she_starts_it(app, asha):
    asha.open(f"{app.address}/club")
    asha.tap("start_own")
    asha.press("way", "letters")
    asha.tap("next")
    asha.page.fill("#her-name", ASHA)
    asha.press("anybody_finds")
    assert asha.page.locator(".later").inner_text() == own(asha, "later")
    for words in (BAD, KNIT):
        asha.page.fill("#what-for", words[asha.language])
        asha.press("start_the_club")
        if words is BAD:
            asha.sees(own(asha, "cannot_stand"))
            assert asha.page.locator(".what-for.is-wrong").count() == 1 and asha.page.input_value("#what-for") == BAD[asha.language]
            asha.clean()
    waits_for_the_page(asha)
    club = asha.state()["club"]
    assert (club["door"], club["about"], club["kind"]) == ("open", KNIT[asha.language], "letters")
    assert asha.page.locator(".its-door small").inner_text().strip() == asha.words["open_club"]["door"]["open"]
    asha.clean()
    return asha.page.url


def they_come_by_its_address_and_are_told_nobodys_name(farida, address):
    farida.open(address)
    farida.page.locator("main.open-door").wait_for()
    assert farida.heading() == farida.state()["club"]["name"]
    farida.clean()
    assert ASHA not in farida.shown[1] and ASHA not in json.dumps(farida.told), "nor in anything that this page was told"
    farida.page.fill("#name", FARIDA)
    farida.says_this_is_me()


def both_stand_on_its_page(asha, farida):
    waits_for_the_page(farida)
    asha.wait_until(lambda: list(asha.others()) == [FARIDA], why="told on the open page")
    farida.wait_until(lambda: list(farida.others()) == [ASHA], why="now they are in it")
    assert farida.page.locator(".its-door, [data-press=who]").count() == 0
    for phone in (asha, farida):
        phone.clean()


def what_she_was_told_of_is_there(asha):
    """Where she turned the choice on she read of three things that she can do later on the club's page: each has its press there, now that somebody has come in. She looks at them, and does none."""
    asha.press("its_door")
    asha.page.locator(".who-finds").wait_for()
    assert asha.page.locator(".wall button").evaluate_all("all => all.map((one) => one.dataset.press)") == ["take_off", "let_nobody", "our_page"]
    asha.sees(own(asha, "takes_out"))
    asha.clean()
    asha.press("our_page")
    waits_for_the_page(asha)
    asha.press("who")
    asha.page.locator("[data-press=take_out]").wait_for()
    assert asha.page.locator("[data-press=take_out]").inner_text() == own(asha, "take_out", name=FARIDA)
    asha.press("our_page")
    waits_for_the_page(asha)
    assert asha.state()["club"]["door"] == "open" and list(asha.others()) == [FARIDA], "nothing has been done"


def a_letter_goes_through_the_guard(farida, asha):
    """The first cannot stand there: it is not sent, nobody hears of it, and the words stay in the field."""
    finishes_the_night(farida, "write")
    writes(farida, BAD[farida.language])
    farida.sees(own(farida, "cannot_stand"))
    assert farida.page.input_value("#letter") == BAD[farida.language]
    asha.page.wait_for_timeout(300)
    assert asha.state()["page"]["nights"] == [], "nor that somebody has written"
    writes(farida, MOTHER[farida.language])
    farida.page.locator(".letter.is-hers").wait_for()
    farida.clean()
    asha.wait_until(lambda: [one["name"] for night in asha.state()["page"]["nights"] for one in night["wrote"]] == [FARIDA], why="told of the one that passed")
    farida.press("write")
    writes(farida, SHY[farida.language])
    farida.wait_until(lambda: farida.page.locator(".letter.is-hers").count() == 2)


def she_takes_them_out(asha, farida):
    asha.press("who")
    assert asha.page.locator("[data-press=let_in_again]").count() == 0
    asha.clean()
    asha.press("take_out")
    assert asha.heading() == own(asha, "take_out_sure", name=FARIDA)
    asha.press("take_out_sure")
    farida.wait_until(lambda: farida.state() and farida.state()["t"] == "reader" and farida.state()["you"], why="at their own book, and somebody there")
    assert farida.loaded[-1].split("#")[0] == "/" and farida.ask_js("() => Object.keys(localStorage).filter((name) => name.startsWith('club:'))") == ["club:/"]
    farida.clean()


def she_shuts_the_door(asha):
    asha.page.locator("[data-press=let_nobody]").wait_for()
    assert asha.heading() == own(asha, "nobody_new")
    asha.clean()
    asha.press("let_nobody")
    waits_for_the_page(asha)
    asha.wait_until(lambda: asha.state()["club"]["door"] == "shut" and asha.others() == {}, why="shut, and nobody but her")
    assert asha.page.locator(".its-door small").inner_text().strip() == asha.words["open_club"]["door"]["shut"]
    asha.clean()


def they_find_that_nobody_new_comes_in(farida, address):
    farida.open(address)
    farida.page.locator("main.friend-door").wait_for()
    assert farida.heading() == own(farida, "door_shut") and farida.page.locator("input").count() == 0
    farida.clean()
    farida.press("back_to_clubs")
    farida.wait_until(lambda: farida.loaded[-1] == "/club", why="there are other clubs")
