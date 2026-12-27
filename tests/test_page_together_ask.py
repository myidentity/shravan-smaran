"""A question for one reader of a club: the words said before anybody could hear them are kept, a padlock says that only they see it, and every way out
closes the microphone."""

import pytest

from tests.page_server import FIRST
from tests.page_together_browser import browser, club, friend, live, phone, press, until, wait_for, words  # noqa: F401

pytestmark = pytest.mark.browser
ASKS = "button[data-press=done]"  # on the screen on which a question is heard, and on no other
LISTENS = f"{ASKS}:not([aria-disabled])"  # and the microphone is open
THINKS = "text=The book is thinking"


@pytest.fixture
def reader(club, phone):
    """The book is read to them, and Svaram is in their own room."""
    club.be("en", "paused", "Amma", line=FIRST + 2).people = [friend(0, "reading", FIRST + 6)]
    club.may_discuss = True
    page = phone()
    until(page, "window.call?.room")
    page.evaluate("call.join('svaram')")
    press(page, "go_on")
    until(page, "book().currentTime > 2.1")
    live(page)  # "Ask" stands where "And then?" was pressed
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


def spoken(page):
    return page.locator("h1").inner_text().replace("\n", " ")


def test_the_tap_silences_the_book_and_opens_the_microphone(reader, club):
    club.silent.add("ask")
    press(reader, "ask")
    assert reader.evaluate("book().paused")
    assert reader.evaluate("phone.asked.map((one) => one.tap)") == [True]
    assert reader.locator(ASKS).count() == 1
    assert club.said("ask")[0]["line"] in (FIRST + 2, FIRST + 3)


def test_the_track_carries_the_number_of_the_press_and_the_words_from_before(reader, club):
    ask(reader)
    assert reader.evaluate("call.published") == [{"name": "ask-41", "buffer": True, "state": "live"}]


def test_words_said_before_the_library_is_there_are_kept(club, phone):
    club.library.clear()
    club.be("en", "paused", "Amma")
    page = phone()
    press(page, "ask")
    page.wait_for_selector(LISTENS)
    club.library.set()
    until(page, "window.call?.published.length")
    assert page.evaluate("call.published[0]") == {"name": "ask-41", "buffer": True, "state": "live"}


def test_a_question_from_the_first_word_to_the_answer_with_a_padlock_all_the_way(reader, club):
    assert reader.locator(".lock").count() == 0
    ask(reader)
    padlock = reader.locator(".lock")
    assert padlock.get_attribute("aria-label") == "Just you and the book"
    svaram(reader, club, t="heard", text="What does Bayo")
    assert spoken(reader) == "What does Bayo"
    svaram(reader, club, t="thinking", q=7, text="What does Bayo mean?")
    assert reader.locator(THINKS).count() == 1 and padlock.count() == 1
    svaram(reader, club, t="answer", q=7, text="A fond name.", kind="answer")
    assert reader.locator(".answer").inner_text() == "A fond name."
    assert reader.locator(".quoted").inner_text() == "“What does Bayo mean?”"
    assert padlock.count() == 1 and not closed(reader)
    svaram(reader, club, t="heard", text="And who")
    assert spoken(reader) == "And who", "the same open microphone takes the next one"


def test_nothing_of_it_offers_to_type_or_shows_another_figure_than_their_own(reader, club):
    ask(reader)
    assert reader.locator("button[data-press=type], textarea").count() == 0
    assert all("--friend-1" in drawn for drawn in reader.locator("main .person").evaluate_all("(all) => all.map((one) => one.outerHTML)"))


def test_a_message_for_another_press_changes_nothing(reader, club):
    ask(reader)
    svaram(reader, club, t="answer", ask=12, q=3, text="An old answer.", kind="answer")
    assert reader.locator(ASKS).count() == 1 and "An old answer" not in words(reader)


def test_done_shows_at_once_that_it_is_thought_about(reader, club):
    ask(reader)
    svaram(reader, club, t="heard", text="Who is she?")
    press(reader, "done")
    assert reader.locator(THINKS).count() == 1
    assert told(reader) == [{"t": "done", "ask": 41, "to": ["svaram"]}]
    svaram(reader, club, t="nothing")
    assert "I did not hear that. Say it again." in words(reader)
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
    assert told(page) == [{"t": "done", "ask": 41, "to": ["svaram"]}]


def test_done_pressed_before_the_server_has_given_a_number_is_said_with_it(reader, club):
    club.silent.add("ask")
    press(reader, "ask")
    live(reader)
    press(reader, "done")
    assert reader.locator(THINKS).count() == 1
    assert told(reader) == []
    club.move("asking", ask=41)
    club.say({"t": "ok", "n": club.said("ask")[0]["n"]})
    wait_for(reader, lambda: told(reader) == [{"t": "done", "ask": 41, "to": ["svaram"]}])


def test_a_voice_that_fails_leaves_the_answer_to_read(reader, club):
    ask(reader)
    svaram(reader, club, t="answer", q=7, text="A fond name.", kind="answer")
    svaram(reader, club, t="failed", q=7)
    assert reader.locator(".answer").inner_text() == "A fond name."
    assert reader.locator(".notice").inner_text() == "That did not work. Press again."


def test_and_then_goes_on_with_the_book_in_the_same_tap(reader, club):
    ask(reader)
    svaram(reader, club, t="answer", q=7, text="A fond name.", kind="answer")
    live(reader)
    club.silent.add("go_on")
    press(reader, "go_on")
    assert closed(reader)
    assert not reader.evaluate("book().paused")
    assert reader.locator("button[data-press=pause]").count() == 1
    assert told(reader) == [{"t": "hush", "to": ["svaram"]}]


def test_the_way_back_while_they_ask_leads_to_the_stopped_book(reader, club):
    ask(reader)
    press(reader, "back")
    assert closed(reader)
    reader.wait_for_selector(".place-kept")
    wait_for(reader, lambda: club.you["place"] == "paused")
    until(reader, "call.unpublished.length === 1")
    assert told(reader) == [{"t": "hush", "to": ["svaram"]}]


def test_what_was_to_be_told_of_a_question_that_is_over_does_not_reach_svaram_in_the_next_one(club, phone):
    """Svaram comes only after the first question has been given up: a "hush" that waited for it would silence the second."""
    club.be("en", "paused", "Amma")
    page = phone()
    press(page, "ask")
    until(page, "window.call?.published.length")
    live(page)
    press(page, "back")
    page.wait_for_selector(".place-kept")
    live(page)
    press(page, "ask")
    until(page, "call.published.length === 2")
    page.evaluate("call.join('svaram')")
    page.wait_for_timeout(100)
    assert told(page) == []


def test_the_microphone_off_under_an_answer_leaves_the_answer_and_another_question_opens_it_again(reader, club):
    ask(reader)
    svaram(reader, club, t="answer", q=7, text="A fond name.", kind="answer")
    live(reader)
    press(reader, "mic_off")
    assert closed(reader)
    wait_for(reader, lambda: club.you["place"] == "paused")
    assert reader.locator(".answer").inner_text() == "A fond name."
    assert reader.locator("button[data-press=mic_off]").count() == 0
    live(reader)
    press(reader, "speak")
    reader.wait_for_selector(LISTENS)
    until(reader, "call.published.length === 2")
    assert reader.evaluate("call.published[1].name") == "ask-42"


@pytest.mark.parametrize("place", ["paused", "reading", "room", "door"])
def test_a_move_by_the_server_closes_it(reader, club, place):
    ask(reader)
    club.move(place)
    until(reader, "phone.tracks.every((track) => track.readyState === 'ended')")
    assert reader.locator(ASKS).count() == 0


def test_sixty_quiet_seconds_close_it(reader, club):
    ask(reader)
    svaram(reader, club, t="quiet")
    assert closed(reader)
    reader.wait_for_selector(".place-kept")
    wait_for(reader, lambda: club.said("pause"))


def test_when_svaram_cannot_hear_the_microphone_closes_and_they_may_press_again(reader, club):
    ask(reader)
    svaram(reader, club, t="failed")
    assert closed(reader)
    assert reader.locator(".notice").inner_text() == "That did not work. Press again."
    assert reader.locator(".lock").count() == 1
    live(reader)
    press(reader, "ask")
    until(reader, "call.published.length === 2")


def test_after_three_seconds_it_says_so_and_after_ten_they_may_ask_again(reader, club):
    ask(reader)
    svaram(reader, club, t="thinking", q=7, text="Who?")
    wait = "(ms) => { const now = Date.now; Date.now = () => now() + ms; }"
    assert "No answer yet" not in words(reader)
    reader.evaluate(wait, 3100)
    reader.wait_for_selector("text=No answer yet")
    assert reader.locator("button[data-press=retry]").count() == 0
    reader.evaluate(wait, 7000)
    reader.wait_for_selector("button[data-press=retry]")
    live(reader)
    press(reader, "retry")
    assert told(reader) == [{"t": "retry", "q": 7, "to": ["svaram"]}]
    until(reader, "!document.body.innerText.includes('No answer yet')")


def test_a_no_of_the_phone_leads_on_with_the_book_or_to_another_try(reader, club):
    reader.evaluate("phone.answer = 'no'")
    press(reader, "ask")
    reader.wait_for_selector("text=The microphone is off")
    live(reader)
    reader.evaluate("phone.answer = 'yes'")
    press(reader, "mic_again")
    until(reader, "call.published.length")
    assert reader.evaluate("call.published[0].name") == "ask-41"
    live(reader)
    press(reader, "back")
    reader.wait_for_selector(".place-kept")
    live(reader)
    reader.evaluate("phone.answer = 'no'")
    press(reader, "ask")
    reader.wait_for_selector("text=The microphone is off")
    live(reader)
    press(reader, "go_on")
    until(reader, "!book().paused")
    wait_for(reader, lambda: club.you["place"] == "reading")


def test_an_answer_longer_than_its_place_is_moved_by_them_and_by_nobody_else(reader, club):
    ask(reader)
    long = "Shyam’s mother was called Bayo when she was small. " * 24
    svaram(reader, club, t="answer", q=7, text=long, kind="answer")
    presses = "[...document.querySelectorAll('.foot button')].map((one) => one.getBoundingClientRect().y)"
    before = reader.evaluate(presses)
    assert reader.evaluate("(() => { const box = document.querySelector('.told'); return box.scrollHeight > box.clientHeight + 50; })()")
    reader.evaluate("(() => { const now = Date.now; Date.now = () => now() + 15000; })()")
    svaram(reader, club, t="spoken", q=7)
    reader.wait_for_timeout(500)
    assert reader.evaluate("document.querySelector('.told').scrollTop") == 0
    reader.locator(".told").hover()
    reader.mouse.wheel(0, 90)
    until(reader, "document.querySelector('.told').scrollTop > 20")
    reader.wait_for_timeout(300)
    assert reader.evaluate("document.querySelector('.told').scrollTop") < 100
    assert reader.evaluate(presses) == before


def test_svaram_is_not_heard_over_the_book(reader, club):
    reader.evaluate("""() => { const heard = window.heard = []; call.room.emit("TrackSubscribed",
      { kind: "audio", attach: (element) => heard.push(element), detach() {} }); }""")
    assert reader.evaluate("heard[0].muted") is True
    ask(reader)
    assert reader.evaluate("heard[0].muted") is False


def test_nobody_else_is_told_that_somebody_asks(reader, club):
    """All that goes to the server is the press; not a word of it, nor of the answer."""
    ask(reader)
    svaram(reader, club, t="thinking", q=7, text="Who is she?")
    svaram(reader, club, t="answer", q=7, text="A fond name.", kind="answer")
    live(reader)
    press(reader, "go_on")
    wait_for(reader, lambda: club.said("go_on"))
    assert "fond" not in repr(club.heard) and "Who is" not in repr(club.heard)
