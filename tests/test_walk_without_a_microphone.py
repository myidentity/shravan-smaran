"""Two walks on phones that give no microphone, by presses alone and without a reload: the real pages, the real server and the real Svaram, with a made-up LiveKit and a made-up Sarvam. Somebody who has five minutes, in
English, from the first screen over a typed question and the open evening to a card; and two sisters in Kannada, on two phones, from "Start a club of your own" to the talk, in which both type."""

import json

import pytest

from server.limits import Limits
from server.live import Times
from tests.evening_phone import EveningPhone
from tests.made_call import LIBRARY, running
from tests.made_club_svaram import ClubSvaram
from tests.made_evening import TURNS
from tests.made_night import LAST
from tests.page_alone_browser import hold
from tests.phone import of_night
from tests.starting_walk import Phone, takes_a_name
from tests.test_walk_evening import sounds  # noqa: F401 (a fixture)
from tests.walk import FONTS
from tests.walk import browser  # noqa: F401
from tests.worker_discussion_sarvam import HARMLESS, HID
from tests.worker_discussion_sarvam import Sarvam as SarvamOfTheTalk
from tests.worker_stand_ins import Sarvam

pytestmark = pytest.mark.browser
NO_MICROPHONE = "window.__phone.refuse = true;"
WHERE, ANSWER = "Where did he hide it?", {"en": "He hid it under the mat.", "kn": "ಅವನು ಅದನ್ನು ಚಾಪೆಯ ಕೆಳಗೆ ಬಚ್ಚಿಟ್ಟ."}
SUMA, REKHA, CLUB = "ಸುಮಾ", "ರೇಖಾ", "ಭಾನುವಾರದ ಓದುಗರು"
SUMA_ASKS, REKHA_ASKS = "ಅವನು ಅದನ್ನು ಎಲ್ಲಿ ಬಚ್ಚಿಟ್ಟ?", "ಕೀಲಿ ಯಾರ ಬಳಿ ಇದೆ?"


def the_talks_sarvam():
    of = {turn["said"]["en"]: HARMLESS for turn in TURNS if turn["said"]["en"] != HID}
    return SarvamOfTheTalk(of=of, english={SUMA_ASKS: WHERE, REKHA_ASKS: "Who has the key?"})


def types(phone, words):
    """The field stands there at once; she writes, and the keyboard's own key sends it."""
    field = phone.page.locator("textarea.ask")
    field.wait_for()
    phone.sees(phone.words["alone"]["no_mic"]["refused"][0])
    assert phone.open_microphones() == 0 and phone.page.locator("h1.headline").count() == 0
    field.fill(words)
    phone.page.wait_for_timeout(850)
    field.press("Enter")


# Five minutes, in English


@pytest.fixture
def visitor(tmp_path, made_night, sounds, browser):  # noqa: F811
    talk = the_talks_sarvam()
    with running(tmp_path, made_night, lambda person: Sarvam(), times=Times(count=2.0), club_svaram=lambda room: ClubSvaram(room, talk)) as app:
        phone = EveningPhone(browser, "en")
        phone.context.add_init_script(NO_MICROPHONE)
        phone.context.route("**/page/js/livekit.js", lambda route: route.fulfill(content_type="text/javascript", body=LIBRARY.read_text()))
        phone.context.route(FONTS, lambda route: route.abort())
        yield app, phone
        errors = phone.errors
        phone.close()
    assert errors == []


def test_in_five_minutes_without_a_microphone_somebody_asks_twice_and_has_a_card(visitor):
    app, phone = visitor
    at_her_own_book(app, phone)
    at_the_evening(app, phone)
    a_card(phone)


def at_her_own_book(app, phone):
    phone.open(f"{app.address}/")
    phone.tap("read_to_me")
    phone.wait_until(lambda: phone.book() and phone.book()["playing"], why="the book is heard")
    phone.tap("ask")
    phone.page.locator("[data-hold]").wait_for()
    hold(phone.page, opens=False)  # the phone says no, and the field is there without another press
    phone.page.locator("textarea.ask").wait_for()
    phone.page.mouse.up()
    types(phone, WHERE)
    phone.sees(ANSWER["en"])
    phone.tap("and_then")
    phone.wait_until(lambda: phone.book()["playing"], why="And then? plays")
    phone.tap("label.back")
    phone.page.locator('.tabs [data-press="club"]').wait_for()
    phone.page.wait_for_timeout(850)
    phone.page.locator('.tabs [data-press="club"]').click()


def at_the_evening(app, phone):
    phone.tap("join")
    phone.sees(of_night(phone.word("near_the_end")[1], phone.words))
    phone.sees(phone.word("begins_in"))
    phone.is_clean()
    phone.sees(phone.word("who_svaram"), timeout=15000)
    phone.sees(phone.word("now_you").split(". ")[0], timeout=40000)
    phone.tap("talk")
    types(phone, WHERE)
    phone.page.locator(".board", has_text=ANSWER["en"]).wait_for(timeout=9000)
    assert phone.page.get_by_text(phone.word("who_svaram")).count() == 0, "she has asked it"
    phone.is_clean()
    assert not any(WHERE in text for text in phone.sent if '"typed"' not in text), "to the server goes only what is asked at her own book"
    phone.page.wait_for_timeout(1500)
    phone.tap("end")
    phone.sees(of_night(phone.word("heard_the_end")[0], phone.words))
    assert of_night(phone.word("the_end")[0], phone.words) not in phone.page.locator("#app").inner_text()
    phone.is_clean()


def a_card(phone):
    phone.tap("see")
    phone.page.wait_for_url("**/")
    phone.page.locator(".keep h1").wait_for()
    phone.sees(of_night(phone.words["cards"]["of_the_evening"][2], phone.words))
    phone.sees(phone.words["cards"]["not_heard_yet"])
    phone.tap("show_it")
    phone.page.locator(".keep.turned blockquote").wait_for()
    phone.tap("remembered") if phone.button("remembered").count() else phone.page.locator('[data-press="remembered"]').click()
    phone.page.locator(".keep h1").wait_for()


# Two sisters, in Kannada


@pytest.fixture
def sisters(tmp_path, made_night, browser):  # noqa: F811
    talk, limits = the_talks_sarvam(), Limits(only_when_asked_in="")
    with running(tmp_path, made_night, lambda person: Sarvam(), times=Times(count=1.5), limits=limits, club_svaram=lambda room: ClubSvaram(room, talk)) as app:
        phones = [Phone(browser, "kn", [SUMA, REKHA, CLUB]) for _ in range(2)]
        for phone in phones:
            phone.context.add_init_script(NO_MICROPHONE)
        yield app, *phones
        errors = [error for phone in phones for error in phone.errors]
        for phone in phones:
            phone.close()
    assert errors == []


def test_two_sisters_start_a_club_read_come_back_to_it_and_type_in_the_talk(sisters):
    app, suma, rekha = sisters
    invitation = suma_starts_it(app, suma)
    takes_a_name(rekha, invitation, REKHA, SUMA)
    suma.wait_until(lambda: suma.state()["page"]["people"][0]["in"], why="Rekha has come")
    assert suma.page.locator(".foot [data-press=invite]").count() == 0 and suma.page.locator(".with-others[data-press=invite]").count() == 1
    for phone in (suma, rekha):
        reads_and_comes_back(app, phone)
    suma_is_the_first(suma)
    rekha.tap("to_the_talk")
    for phone in (suma, rekha):
        phone.page.locator(".talk").wait_for()
        phone.sees(phone.word("who_svaram"))
        phone.clean()
    one_types_and_the_other_is_told_no_word_of_it(app, suma, rekha, "ask_svaram", SUMA_ASKS)
    one_types_and_the_other_is_told_no_word_of_it(app, rekha, suma, "talk", REKHA_ASKS)


def suma_starts_it(app, suma):
    suma.open(f"{app.address}/club")
    suma.tap("start_own")
    suma.press("way", "apart")
    suma.tap("next")
    suma.press("add_name")
    suma.page.wait_for_timeout(850)
    suma.page.keyboard.insert_text(REKHA)
    suma.page.keyboard.press("Enter")
    suma.tap("done")
    suma.page.fill("#her-name", SUMA)
    suma.tap("send")
    suma.page.locator(".to-copy").wait_for()
    assert suma.button("i_copied_it").count() == 0, "nothing was copied yet"
    suma.tap("copy")
    suma.sees(suma.word("copied"))
    _, address = suma.copied()
    suma.tap("to_our_club")
    suma.at_the_clubs_page()
    suma.clean()
    return address


def reads_and_comes_back(app, phone):
    """ "Read to Milestone One": the book at once, or one tap where the phone holds the sound back; then its first screen, which knows the club by its name."""
    phone.page.get_by_role("button", name=of_night(phone.words["letters"]["step"]["read"], phone.words)).click()
    phone.page.wait_for_url("**/")
    phone.page.locator("main.sheet").wait_for()
    if phone.button("tap_to_listen").count():
        phone.tap("tap_to_listen")
    phone.wait_until(lambda: phone.book() and phone.book()["playing"], why="the book is heard")
    phone.wait_until(lambda: phone.state()["you"]["line"] == LAST or phone.state()["you"]["place"] == "ended", 20, "it is read to its end")
    phone.page.locator(".the-turn").wait_for(timeout=8000)
    phone.press("pause")  # Milestone Two is here, and the book would go on into it: she stops it at the end
    phone.page.locator(".the-end").wait_for()
    name = phone.page.locator('button[data-press="to_her_club"]')
    name.wait_for()
    assert name.inner_text() == phone.word("to_club", club=CLUB)
    assert not [text for text in phone.told if '"t": "reader"' in text and CLUB in text], "the server says nothing of a club there"
    phone.page.wait_for_timeout(850)
    name.click()
    phone.at_the_clubs_page()


def suma_is_the_first(suma):
    suma.tap("to_the_talk")
    suma.sees(suma.word("some_here")[0])
    suma.clean()


def one_types_and_the_other_is_told_no_word_of_it(app, writes, other, press, words):
    writes.tap(press)
    writes.page.locator(".talk textarea.ask").wait_for()
    assert writes.page.get_by_text(writes.word("only_svaram_reads")).count() == (press == "talk")
    writes.clean()
    types(writes, words)
    for phone in (writes, other):
        phone.page.locator(".board", has_text=ANSWER["kn"]).wait_for(timeout=9000)
    escaped = json.dumps(words)[1:-1]
    assert not [text for _, _, text in app.call.sent if words in text or escaped in text], "no phone in the call was handed it"
    for phone in (writes, other):
        assert not [text for text in (*phone.told, *phone.sent) if words in text or escaped in text], "nor did it pass the server"
    assert writes.page.get_by_text(writes.word("who_svaram")).count() == 0
    writes.page.wait_for_timeout(1500)
