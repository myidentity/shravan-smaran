"""A question to Svaram: the words said before anybody could hear them are kept, and every way out closes the microphone."""

import pytest

from tests.page_browser import box, browser, club, live, phone, press, until, wait_for  # noqa: F401
from tests.page_server import FIRST, somebody

pytestmark = pytest.mark.browser


@pytest.fixture
def reader(club, phone):
    """The book is read to her, and Svaram is in her own room."""
    club.be("en", "paused", "Amma", line=FIRST + 2).people = [somebody(1, "Rajesh", 0, "reading", FIRST + 6, True)]
    page = phone()
    until(page, "window.call?.room")
    page.evaluate("call.join('svaram')")
    press(page, "go_on")
    until(page, "book().currentTime > 2.1")
    return page


def ask(page):
    press(page, "ask")
    until(page, "call.published.length")
    live(page)


def svaram(page, club, **message):
    page.evaluate("(message) => call.svaram(message)", {"ask": club.asks, **message})


def closed(page):
    return page.evaluate("phone.tracks.length > 0 && phone.tracks.every((track) => track.readyState === 'ended')")


def told(page):
    return [{key: value for key, value in message.items() if key != "topic"} for message in page.evaluate("call.told")]


def test_the_tap_silences_the_book_and_opens_the_microphone(reader, club):
    club.silent.add("ask")
    press(reader, "ask")
    assert reader.evaluate("book().paused")
    assert reader.evaluate("phone.asked.map((one) => one.tap)") == [True]
    assert reader.locator(".ear").count() == 1
    assert club.said("ask")[0]["line"] in (FIRST + 2, FIRST + 3)


def test_the_track_carries_the_number_of_the_press_and_the_words_from_before(reader, club):
    ask(reader)
    assert reader.evaluate("call.published") == [{"name": "ask-41", "buffer": True, "state": "live"}]


def test_words_said_before_the_library_is_there_are_kept(club, phone):
    club.library.clear()
    club.be("en", "paused", "Amma")
    page = phone()
    press(page, "ask")
    page.wait_for_selector(".ear.on")
    club.library.set()
    until(page, "window.call?.published.length")
    assert page.evaluate("call.published[0]") == {"name": "ask-41", "buffer": True, "state": "live"}


def test_a_question_from_the_first_word_to_the_answer(reader, club):
    ask(reader)
    svaram(reader, club, t="heard", text="What does Bayo")
    assert reader.locator(".said").inner_text() == "What does Bayo"
    svaram(reader, club, t="thinking", q=7, text="What does Bayo mean?")
    assert reader.locator(".dots").count() == 1
    svaram(reader, club, t="answer", q=7, text="A fond name.", kind="answer")
    assert reader.locator(".words").inner_text() == "A fond name."
    assert reader.locator(".asked p").inner_text() == "What does Bayo mean?"
    live(reader)
    press(reader, "say_answer")
    svaram(reader, club, t="heard", text="And who")
    assert reader.locator(".said").inner_text() == "And who"
    assert told(reader) == [{"t": "again", "q": 7}]
    assert not closed(reader)


def test_a_message_for_another_press_changes_nothing(reader, club):
    ask(reader)
    svaram(reader, club, t="answer", ask=12, q=3, text="An old answer.", kind="answer")
    assert reader.locator(".ear").count() == 1


def test_done_shows_the_dots_at_once(reader, club):
    ask(reader)
    svaram(reader, club, t="heard", text="Who is she?")
    press(reader, "done")
    assert reader.locator(".dots").count() == 1
    assert told(reader) == [{"t": "done", "ask": 41}]
    svaram(reader, club, t="nothing")
    assert reader.locator(".said").inner_text() == "Svaram did not hear that. Say it again."
    assert not closed(reader)


def test_done_waits_for_svaram_to_be_there(club, phone):
    club.be("en", "paused", "Amma")
    page = phone()
    press(page, "ask")
    until(page, "window.call?.published.length")
    live(page)
    press(page, "done")
    assert told(page) == []
    page.evaluate("call.join('svaram')")
    assert told(page) == [{"t": "done", "ask": 41}]


def test_done_pressed_before_the_server_has_given_a_number_is_said_with_it(reader, club):
    club.silent.add("ask")
    press(reader, "ask")
    live(reader)
    press(reader, "done")
    assert reader.locator(".dots").count() == 1
    assert told(reader) == []
    club.move("asking", ask=41)
    club.say({"t": "ok", "n": club.said("ask")[0]["n"]})
    wait_for(reader, lambda: told(reader) == [{"t": "done", "ask": 41}])


def test_a_voice_that_fails_leaves_the_answer_to_read(reader, club):
    ask(reader)
    svaram(reader, club, t="answer", q=7, text="A fond name.", kind="answer")
    svaram(reader, club, t="failed", q=7)
    assert reader.locator(".words").inner_text() == "A fond name."
    assert reader.locator(".trouble").inner_text() == "That did not work. Press again."


def test_and_then_goes_on_with_the_book_in_the_same_tap(reader, club):
    ask(reader)
    svaram(reader, club, t="answer", q=7, text="A fond name.", kind="answer")
    live(reader)
    club.silent.add("go_on")
    press(reader, "go_on")
    assert closed(reader)
    assert not reader.evaluate("book().paused")
    assert reader.locator("button[data-press=pause]").count() == 1
    assert told(reader) == [{"t": "hush"}]


def test_the_microphone_off_while_she_asks_leads_to_the_paused_book(reader, club):
    ask(reader)
    press(reader, "mic_off")
    assert closed(reader)
    reader.wait_for_selector(".lines")
    wait_for(reader, lambda: club.you["place"] == "paused")
    until(reader, "call.unpublished.length === 1")


def test_the_microphone_off_under_an_answer_leaves_the_answer(reader, club):
    ask(reader)
    svaram(reader, club, t="answer", q=7, text="A fond name.", kind="answer")
    live(reader)
    press(reader, "mic_off")
    assert closed(reader)
    wait_for(reader, lambda: club.you["place"] == "paused")
    assert reader.locator(".words").inner_text() == "A fond name."
    assert reader.locator(".asked .badge.on").count() == 0
    live(reader)
    press(reader, "ask")
    reader.wait_for_selector(".ear.on")
    until(reader, "call.published.length === 2")
    assert reader.evaluate("call.published[1].name") == "ask-42"


def test_again_while_she_asks_closes_the_microphone_and_says_the_line(reader, club):
    ask(reader)
    press(reader, "say_line_closing")
    assert closed(reader)
    assert not reader.evaluate("book().paused")
    reader.wait_for_selector(".lines")
    until(reader, "book().paused")
    assert club.you["place"] == "paused"


@pytest.mark.parametrize("place", ["paused", "reading", "room", "door"])
def test_a_move_by_the_server_closes_it(reader, club, place):
    ask(reader)
    club.move(place)
    until(reader, "phone.tracks.every((track) => track.readyState === 'ended')")
    assert reader.locator(".ear").count() == 0


def test_sixty_quiet_seconds_close_it(reader, club):
    ask(reader)
    svaram(reader, club, t="quiet")
    assert closed(reader)
    reader.wait_for_selector(".lines")
    wait_for(reader, lambda: club.said("pause"))


def test_when_svaram_cannot_hear_the_microphone_closes_and_she_may_press_again(reader, club):
    ask(reader)
    svaram(reader, club, t="failed")
    assert closed(reader)
    assert reader.locator(".said").inner_text() == "That did not work. Press again."
    live(reader)
    press(reader, "ask")
    until(reader, "call.published.length === 2")


def test_after_three_seconds_it_says_so_and_after_ten_she_may_ask_again(reader, club):
    ask(reader)
    svaram(reader, club, t="thinking", q=7, text="Who?")
    wait = "(ms) => { const now = Date.now; Date.now = () => now() + ms; }"
    assert reader.locator(".note").inner_text() == ""
    reader.evaluate(wait, 3100)
    reader.wait_for_selector("text=No answer yet")
    assert reader.locator("button[data-press=retry]").count() == 0
    reader.evaluate(wait, 7000)
    reader.wait_for_selector("button[data-press=retry]")
    live(reader)
    press(reader, "retry")
    assert told(reader) == [{"t": "retry", "q": 7}]
    assert reader.locator(".note").inner_text() == ""


def test_a_no_of_the_phone_leads_on_with_the_book_or_to_another_try(reader, club):
    reader.evaluate("phone.answer = 'no'")
    press(reader, "ask")
    reader.wait_for_selector(".phone-no")
    live(reader)
    reader.evaluate("phone.answer = 'yes'")
    press(reader, "mic_again")
    until(reader, "call.published.length")
    assert reader.evaluate("call.published[0].name") == "ask-41"
    live(reader)
    press(reader, "mic_off")
    reader.wait_for_selector(".lines")
    live(reader)
    reader.evaluate("phone.answer = 'no'")
    press(reader, "ask")
    reader.wait_for_selector(".phone-no")
    live(reader)
    press(reader, "listen_only")
    until(reader, "!book().paused")
    wait_for(reader, lambda: club.you["place"] == "reading")


def test_an_answer_longer_than_its_box_is_moved_by_her_and_by_nobody_else(reader, club):
    """Nobody tells the page which word is being spoken, and a guessed speed takes away the line that she is reading."""
    ask(reader)
    long = "Shyam’s mother was called Bayo when she was small. " * 14
    svaram(reader, club, t="answer", q=7, text=long, kind="answer")
    before = box(reader, "go_on"), box(reader, "say_answer")
    assert before[0]["y"] == 750
    assert reader.evaluate("(() => { const box = document.querySelector('.words'); return box.scrollHeight > box.clientHeight + 50; })()")
    reader.evaluate("(() => { const now = Date.now; Date.now = () => now() + 15000; })()")
    reader.wait_for_timeout(700)
    svaram(reader, club, t="spoken", q=7)
    reader.wait_for_timeout(300)
    assert reader.evaluate("document.querySelector('.words').scrollTop") == 0
    reader.locator(".words").hover()
    reader.mouse.wheel(0, 90)
    until(reader, "document.querySelector('.words').scrollTop > 20")
    reader.wait_for_timeout(300)
    assert reader.evaluate("document.querySelector('.words').scrollTop") < 100
    assert (box(reader, "go_on"), box(reader, "say_answer")) == before


def test_svaram_is_not_heard_over_the_book(reader, club):
    reader.evaluate("""() => { const heard = window.heard = []; call.room.emit("TrackSubscribed",
      { kind: "audio", attach: (element) => heard.push(element), detach() {} }); }""")
    assert reader.evaluate("heard[0].muted") is True
    ask(reader)
    assert reader.evaluate("heard[0].muted") is False
