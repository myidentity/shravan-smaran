"""What the tree's lamps said, on paper: whether somebody is heard, whether the book stands still or thinks, and whether her microphone is open. And what a
drawing must not take away: the height of what she types, the foot of an answer that runs on."""

import pytest

from tests.page_alone_browser import alone, browser, hold, opens, tap  # noqa: F401
from tests.page_alone_paper import signs
from tests.page_browser import until
from tests.page_server import FIRST, a_night, a_sound

pytestmark = pytest.mark.browser


def svaram(page, server, **message):
    page.evaluate("message => call.svaram(message)", {"ask": server.asks, **message})


@pytest.fixture
def heard(alone, opens):
    alone.read(a_night(lines=60, seconds_a_line=4.0))
    alone.be(line=FIRST + 3)
    page = opens()
    tap(page, "go_on")
    until(page, "!book().paused")
    return page


def test_from_the_book_to_an_answer_each_step_has_its_own(heard, alone):
    assert signs(heard) == ["heard"]
    tap(heard, "pause")
    assert signs(heard) == []
    heard.evaluate("phone.answer = 'wait'")
    tap(heard, "ask")
    heard.wait_for_selector("[data-hold]")
    assert signs(heard) == []
    hold(heard, opens=False)
    heard.wait_for_selector("text=Press “Allow”")
    assert signs(heard) == [], "nobody hears her yet, and nothing says so"
    heard.evaluate("phone.decide()")
    heard.wait_for_selector("text=I’m listening")
    assert signs(heard) == ["open"]
    until(heard, "window.call?.room")
    svaram(heard, alone, t="thinking", q=7, text="Who?")
    heard.wait_for_selector("text=The book is thinking")
    assert signs(heard) == ["thinks"] and heard.locator(".crown .mic").count() == 0, "no microphone is open any more"
    svaram(heard, alone, t="answer", q=7, text="He.", kind="answer")
    heard.wait_for_selector("text=The book answers")
    assert signs(heard) == ["heard"], "as long as it is said"
    svaram(heard, alone, t="spoken", q=7)
    until(heard, "!document.querySelector('.voice-of')")
    assert signs(heard) == []


def test_a_written_answer_is_heard_while_it_is_said_to_her(heard, alone):
    alone.sound_bytes = a_sound(1.5)
    tap(heard, "ask")
    tap(heard, "type")
    assert signs(heard) == []
    heard.locator("textarea").fill("Who?")
    tap(heard, "send")
    heard.wait_for_selector("text=She has malaria.")
    assert signs(heard) == []
    tap(heard, "hear_it")
    until(heard, "document.querySelector('.heard-now')")
    until(heard, "!document.querySelector('.voice-of')")
    tap(heard, "hear_it")
    until(heard, "document.querySelector('.heard-now')")
    tap(heard, "type")
    tap(heard, "back")
    assert signs(heard) == [], "and silent when she goes away from it"


def test_what_she_types_keeps_its_height_when_the_page_is_drawn_again(heard, alone):
    tap(heard, "ask")
    tap(heard, "type")
    heard.locator("textarea").fill("Why does she want him to walk round a tree so many times, and does he do it?")
    high = "document.querySelector('textarea').getBoundingClientRect().height"
    before = heard.evaluate(high)
    assert before > 60, "two rows or more"
    alone.tell_state()
    heard.wait_for_timeout(200)
    assert heard.evaluate(high) == before


def test_an_answer_that_is_too_long_fades_at_its_foot_and_can_be_read_to_its_end(heard, alone):
    heard.set_viewport_size({"width": 390, "height": 664})
    alone.answer = {**alone.answer, "text": "He walked along the river until the evening came. " * 14}
    tap(heard, "ask")
    tap(heard, "type")
    heard.locator("textarea").fill("Who?")
    tap(heard, "send")
    heard.wait_for_selector(".told.runs-on")
    heard.evaluate("() => { const told = document.querySelector('.told'); told.scrollTop = told.scrollHeight; }")
    ends = heard.evaluate("[document.querySelector('.rests').getBoundingClientRect().bottom, document.querySelector('.wall').getBoundingClientRect().top]")
    assert ends[0] <= ends[1] - 8, "its last words stand clear of the panel"
    alone.tell_state()
    heard.wait_for_timeout(200)
    assert heard.locator(".told.runs-on").count() == 1 and heard.evaluate("document.querySelector('.told').scrollTop") > 0


@pytest.mark.parametrize(("locale", "word"), [("en-IN", "Stopped."), ("kn-IN", None)])
def test_a_book_that_stands_still_says_so_in_words_over_the_sentence_and_keeps_the_sentence_as_large(alone, opens, locale, word):
    alone.read(a_night(lines=60, seconds_a_line=4.0))
    alone.be(line=FIRST + 3)
    page = opens(locale=locale)
    tap(page, "go_on")
    until(page, "!book().paused")
    size = page.evaluate("getComputedStyle(document.querySelector('.sheet p.now')).fontSize")
    tap(page, "pause")
    page.wait_for_selector(".sheet .place-kept")
    said = page.locator(".place-kept").inner_text().split()
    assert len(said) >= 2 and (word is None or said[0] == word), "that it stands, and that her place is kept"
    box = page.evaluate("() => ({ kept: document.querySelector('.place-kept').getBoundingClientRect().bottom, now: document.querySelector('.sheet p.now').getBoundingClientRect().top })")
    assert box["kept"] <= box["now"] + 1, "where the sentence before it stood"
    assert page.evaluate("getComputedStyle(document.querySelector('.sheet p.now')).fontSize") == size
