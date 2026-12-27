"""She asks aloud: by ear she is answered aloud and may ask on; by eye one press is one question, and the answer is read."""

import pytest

from tests.page_alone_browser import alone, browser, has, heard_of, opens, tap  # noqa: F401
from tests.page_browser import until, wait_for
from tests.page_server import FIRST
from tests.phone import words_in

pytestmark = pytest.mark.browser

ANSWER = {"t": "answer", "q": 7, "text": "He was ill.", "kind": "answer"}


def svaram(page, server, **message):
    page.evaluate("message => call.svaram(message)", {"ask": server.asks, **message})


def open_mics(page):
    return page.evaluate("phone.tracks.filter((track) => track.readyState === 'live').length")


def in_the_call(page, server):
    until(page, "window.call?.room")
    page.evaluate("call.join('svaram')")
    until(page, "call.published.length > 0")
    assert page.evaluate("call.published.at(-1).name") == f"ask-{server.asks}"


@pytest.fixture
def by_ear(alone, opens):
    alone.be(line=FIRST + 3)
    page = opens()
    tap(page, "go_on")
    until(page, "!book().paused && book().currentTime > 3.1")
    tap(page, "ask")
    in_the_call(page, alone)
    return page


@pytest.fixture
def by_eye(alone, opens):
    alone.be(line=FIRST + 3, way="eye")
    page = opens()
    tap(page, "go_on")
    tap(page, "ask")
    page.wait_for_selector("textarea")
    assert page.evaluate("phone.asked.length") == 0  # from the text she types; the microphone is a press of its own
    tap(page, "speak")
    in_the_call(page, alone)
    return page


def test_the_press_silences_the_book_and_opens_the_microphone_in_that_tap(by_ear, alone):
    assert by_ear.evaluate("book().paused")
    assert by_ear.evaluate("phone.asked.map((one) => one.tap)") == [True]
    line = alone.said("ask")[0]["line"]
    assert line >= FIRST + 3 and alone.you["furthest"] == line
    by_ear.wait_for_selector("text=I’m listening")


def test_no_call_and_no_library_before_a_question(alone, opens):
    page = opens()
    page.wait_for_timeout(300)
    assert not page.evaluate("Boolean(window.LivekitClient)")
    tap(page, "begin", "ear")
    until(page, "window.LivekitClient")  # fetched when the listening begins
    page.wait_for_timeout(500)
    assert alone.said("pass") == [] and page.evaluate("call.rooms.length") == 0


def test_by_ear_she_is_answered_and_may_ask_on(by_ear, alone):
    svaram(by_ear, alone, t="heard", text="Who was")
    by_ear.wait_for_selector("h1:text('Who was')")
    svaram(by_ear, alone, t="thinking", q=7, text="Who was ill?")
    by_ear.wait_for_selector("text=The book is thinking")
    svaram(by_ear, alone, **ANSWER)
    by_ear.wait_for_selector("text=He was ill.")
    assert open_mics(by_ear) == 1 and has(by_ear, "mic_off")  # still open, and it says so
    svaram(by_ear, alone, t="heard", text="And his father?")
    by_ear.wait_for_selector("h1:text('And his father?')")
    assert len(alone.said("ask")) == 1


def test_the_microphone_closed_under_an_answer_leaves_the_answer(by_ear, alone):
    svaram(by_ear, alone, t="thinking", q=7, text="Who was ill?")
    svaram(by_ear, alone, **ANSWER)
    tap(by_ear, "mic_off")
    assert open_mics(by_ear) == 0
    wait_for(by_ear, lambda: alone.you["place"] == "paused")
    by_ear.wait_for_selector("text=He was ill.")
    tap(by_ear, "speak")  # and something else
    wait_for(by_ear, lambda: len(alone.said("ask")) == 2 and alone.you["place"] == "asking")
    until(by_ear, "phone.tracks.at(-1).readyState === 'live'")


def test_a_call_that_is_refused_after_the_press_says_why(alone, opens):
    alone.be(line=FIRST + 3)
    alone.why = {"pass": "calls"}
    page = opens()
    tap(page, "go_on")
    tap(page, "ask")
    page.wait_for_selector("text=Talking does not work right now.")
    until(page, "phone.tracks.every((track) => track.readyState === 'ended')")
    wait_for(page, lambda: alone.you["place"] == "paused")


def test_and_then_goes_on_from_the_beginning_of_the_sentence(by_ear, alone):
    svaram(by_ear, alone, t="thinking", q=7, text="Who was ill?")
    svaram(by_ear, alone, **ANSWER)
    line = alone.you["line"]
    tap(by_ear, "go_on")
    assert not by_ear.evaluate("book().paused")
    assert by_ear.evaluate("book().currentTime") <= line - FIRST + 0.3
    wait_for(by_ear, lambda: alone.you["place"] == "reading")
    assert open_mics(by_ear) == 0
    assert by_ear.evaluate("call.told.at(-1).t") == "hush"
    until(by_ear, "!call.room")


def test_by_eye_the_microphone_closes_at_thinking_and_the_answer_is_read(by_eye, alone):
    svaram(by_eye, alone, t="heard", text="Who was ill?")
    assert open_mics(by_eye) == 1
    svaram(by_eye, alone, t="thinking", q=7, text="Who was ill?")
    until(by_eye, "phone.tracks.every((track) => track.readyState === 'ended')")
    assert alone.you["place"] == "asking" and by_eye.evaluate("Boolean(call.room)")  # the answer is still to come
    svaram(by_eye, alone, **ANSWER, book="Shyam looked for the key.", sound="Vq0w")
    by_eye.wait_for_selector(".rests >> text=Shyam looked for the key.")
    wait_for(by_eye, lambda: alone.you["place"] == "text")
    until(by_eye, "!call.room")
    assert by_eye.locator(".page").count() == 1
    assert alone.sounds_asked == []
    tap(by_eye, "hear_it")
    wait_for(by_eye, lambda: alone.sounds_asked)
    assert alone.sounds_asked[0] == "Vq0w"
    tap(by_eye, "go_on")
    by_eye.wait_for_selector('button[data-press="ask"]')
    assert heard_of(alone, "go_on")[-1:] == ["go_on"] and alone.said("go_on")[-1]["way"] == "eye"


def test_the_books_own_line_can_be_the_whole_answer(by_eye, alone):
    svaram(by_eye, alone, t="thinking", q=7, text="Who was ill?")
    svaram(by_eye, alone, t="answer", q=7, text="", kind="line", book="Shyam looked for the key.", sound=None)
    by_eye.wait_for_selector("text=From the book")
    assert by_eye.locator(".rests").inner_text() == "Shyam looked for the key."
    assert not has(by_eye, "hear_it") and by_eye.locator(".answer").count() == 0


def test_nothing_heard_lets_her_say_it_again(by_eye, alone):
    tap(by_eye, "done")
    assert by_eye.evaluate("call.told.at(-1).t") == "done"
    svaram(by_eye, alone, t="nothing")
    by_eye.wait_for_selector("text=I did not hear that. Say it again.")
    assert open_mics(by_eye) == 1


@pytest.mark.parametrize("code", ["en", "kn"])
@pytest.mark.parametrize(("answer", "why"), [("no", "refused"), ("none", "none"), ("busy", "failed")])
def test_where_the_phone_says_no_the_field_stands_there_at_once(alone, opens, code, answer, why):
    alone.be(code, line=FIRST + 3)
    page = opens()
    page.evaluate("answer => (phone.answer = answer)", answer)
    tap(page, "go_on")
    tap(page, "ask")
    page.wait_for_selector(".asks textarea")
    until(page, "document.activeElement.nodeName === 'TEXTAREA'")
    wait_for(page, lambda: alone.you["place"] == "paused")
    assert page.locator("h1").count() == 0, "no headline over it"
    assert page.locator(".no-mic").inner_text() == " ".join(words_in(code)["alone"]["no_mic"][why])
    assert page.locator(".mic").count() == 0, "no press for a microphone that is not there"


def test_what_she_had_typed_before_she_tried_to_speak_stands_in_the_field_again(alone, opens):
    alone.be(line=FIRST + 3, way="eye")
    page = opens()
    page.evaluate("phone.answer = 'no'")
    tap(page, "go_on")
    tap(page, "ask")
    page.locator("textarea").fill("Why does she")
    tap(page, "speak")
    page.wait_for_selector(".no-mic")
    assert page.locator("textarea").input_value() == "Why does she"


def test_again_beside_the_field_asks_the_phone_once_more(alone, opens):
    alone.be(line=FIRST + 3)
    page = opens()
    page.evaluate("phone.answer = 'no'")
    tap(page, "go_on")
    tap(page, "ask")
    page.wait_for_selector(".no-mic")
    page.evaluate("phone.answer = 'yes'")
    tap(page, "speak")
    page.wait_for_selector("text=I’m listening")
    assert open_mics(page) == 1 and [one["tap"] for one in page.evaluate("phone.asked")] == [True, True]


def test_a_phone_that_asks_first_says_what_to_press(alone, opens):
    alone.be(line=FIRST + 3)
    page = opens()
    page.evaluate("phone.answer = 'wait'")
    tap(page, "go_on")
    tap(page, "ask")
    page.wait_for_selector("text=Press “Allow”")
    page.evaluate("phone.decide()")
    page.wait_for_selector("text=I’m listening")


def test_typing_instead_closes_the_microphone(by_ear, alone):
    tap(by_ear, "type")
    by_ear.wait_for_selector("textarea")
    assert open_mics(by_ear) == 0
    wait_for(by_ear, lambda: alone.you["place"] == "paused")


def test_back_out_of_a_question_is_the_stopped_book(by_ear, alone):
    tap(by_ear, "back")
    by_ear.wait_for_selector("text=Your place is kept.")
    assert open_mics(by_ear) == 0
    wait_for(by_ear, lambda: alone.you["place"] == "paused")


def test_sixty_quiet_seconds_close_the_microphone(by_ear, alone):
    svaram(by_ear, alone, t="quiet")
    wait_for(by_ear, lambda: alone.you["place"] == "paused")
    assert open_mics(by_ear) == 0


def test_the_microphone_that_the_phone_takes_away_ends_the_question(by_ear, alone):
    by_ear.evaluate("phone.tracks.at(-1).stop(), phone.tracks.at(-1).dispatchEvent(new Event('ended'))")
    wait_for(by_ear, lambda: alone.you["place"] == "paused")
    by_ear.wait_for_selector('button[data-press="go_on"]')


def test_svaram_that_cannot_hear_now_leads_to_the_field(by_ear, alone):
    svaram(by_ear, alone, t="heard", text="Who was")
    svaram(by_ear, alone, t="failed")
    by_ear.wait_for_selector("textarea")
    assert by_ear.locator("textarea").input_value() == "Who was"
    by_ear.wait_for_selector("text=That did not work.")
    assert open_mics(by_ear) == 0
