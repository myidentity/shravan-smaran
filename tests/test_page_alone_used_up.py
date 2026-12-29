"""What is used up today: each no in one plain sentence, and the book never stops for it."""

import pytest

from tests.page_alone_browser import alone, asks_aloud, browser, has, heard_of, opens, tap  # noqa: F401
from tests.page_browser import until, wait_for
from tests.page_server import FIRST

pytestmark = pytest.mark.browser


def reads(page):
    until(page, "!book().paused && book().currentTime > 0.2")


def test_talking_that_is_over_leads_to_typing_and_opens_no_microphone(alone, opens):
    alone.be(line=FIRST + 2)
    alone.over = "talk"
    page = opens()
    tap(page, "go_on")
    tap(page, "ask")
    page.wait_for_selector("text=That is all the talking for today.")
    page.wait_for_selector("text=You can still type your question.")
    assert page.evaluate("phone.asked.length") == 0 and alone.said("ask") == []
    wait_for(page, lambda: alone.you["place"] == "paused")
    tap(page, "type")
    page.wait_for_selector("textarea")
    assert not has(page, "speak")


@pytest.mark.parametrize(("why", "sentence"), [("talk", "That is all the talking for today."), ("calls", "Talking does not work right now.")])
def test_a_refused_call_says_why_and_the_microphone_is_off(alone, opens, why, sentence):
    alone.be(line=FIRST + 2)
    alone.why = {"ask": why}
    page = opens()
    tap(page, "go_on")
    asks_aloud(page, opens=False)
    page.wait_for_selector(f"text={sentence}")
    until(page, "phone.tracks.every((track) => track.readyState === 'ended')")
    wait_for(page, lambda: alone.you["place"] == "paused")
    tap(page, "go_on")
    reads(page)


def test_no_more_questions_never_stops_the_book(alone, opens):
    alone.be(line=FIRST + 2)
    page = opens()
    tap(page, "go_on")
    reads(page)
    alone.why = {"ask": "all"}  # the page does not know it yet
    asks_aloud(page, opens=False)
    page.wait_for_selector("text=No more questions today.")
    page.wait_for_selector("text=The book reads on, and tomorrow you can ask again.")
    page.mouse.up()
    tap(page, "go_on")
    reads(page)
    alone.tell_state(over="all")
    tap(page, "ask")
    page.wait_for_selector("text=No more questions today.")
    assert not page.evaluate("book().paused") and len(alone.said("ask")) == 1
    until(page, "phone.tracks.every((track) => track.readyState === 'ended')")


@pytest.mark.parametrize(("why", "sentence"), [("all", "No more questions today."), ("busy", "One moment. Press again in a minute.")])
def test_a_question_in_writing_that_is_refused_says_why(alone, opens, why, sentence):
    alone.be(line=FIRST + 2, way="eye")
    alone.why = {"typed": why}
    page = opens()
    tap(page, "go_on")
    tap(page, "ask")
    tap(page, "type")
    page.locator("textarea").fill("Who?")
    tap(page, "send")
    page.wait_for_selector(f"text={sentence}")
    if why == "busy":
        assert page.locator("textarea").input_value() == "Who?"
    else:
        tap(page, "go_on")
        page.wait_for_selector(".page")


def test_money_that_ends_on_the_way_says_the_same(alone, opens):
    alone.be(line=FIRST + 2, way="eye")
    alone.answer = {"kind": "over", "text": "", "book": None, "sound": None}
    page = opens()
    tap(page, "go_on")
    tap(page, "ask")
    tap(page, "type")
    page.locator("textarea").fill("Who?")
    tap(page, "send")
    page.wait_for_selector("text=No more questions today.")


def test_talking_that_ends_in_mid_question_leaves_her_words_in_the_field(alone, opens):
    alone.be(line=FIRST + 2)
    page = opens()
    tap(page, "go_on")
    asks_aloud(page)
    until(page, "window.call?.published.length > 0")
    page.evaluate("ask => call.svaram({ t: 'heard', ask, text: 'What is his mother' })", alone.asks)
    page.wait_for_selector("h1:text('What is his mother')")
    alone.over = "talk"
    alone.move("paused")
    page.wait_for_selector("textarea")
    assert page.locator("textarea").input_value() == "What is his mother"
    page.wait_for_selector("text=That is all the talking for today.")
    until(page, "phone.tracks.every((track) => track.readyState === 'ended')")
    tap(page, "send")
    page.wait_for_selector("text=She has malaria.")


@pytest.mark.parametrize(("why", "sentence"), [("people", "One moment. Press again in a minute."), ("people_today", "That is all for today. Come back tomorrow.")])
def test_too_many_new_people_leaves_her_at_the_first_screen(alone, opens, why, sentence):
    alone.why = {"begin": why}
    page = opens()
    tap(page, "begin", "ear")
    page.wait_for_selector(f"text={sentence}")
    assert page.evaluate("book().paused") and has(page, "begin")
    alone.why = {}
    tap(page, "begin", "ear")
    reads(page)
    wait_for(page, lambda: alone.made == 1)
    assert heard_of(alone, "begin") == ["begin", "begin"]
