"""A question in writing: it stays in the field until it is taken, is asked once, is answered in writing, and is said on a press."""

import re

import pytest

from tests.page_alone_browser import asks_aloud, alone, browser, has, opens, tap  # noqa: F401
from tests.page_browser import until, wait_for
from tests.page_server import FIRST, a_night

pytestmark = pytest.mark.browser

WORD = "Zyxomma"


@pytest.fixture
def typing(alone, opens):
    alone.be(line=FIRST + 3, way="eye")
    page = opens()
    tap(page, "go_on")
    to_the_field(page)
    return page


def to_the_field(page):
    """The press leads to the one that is held while she speaks, and beside it stands the way to the field."""
    tap(page, "ask")
    tap(page, "type")
    page.wait_for_selector("textarea")


def ask(page, text):
    page.locator("textarea").fill(text)
    tap(page, "send")


def test_it_is_asked_answered_and_said_on_a_press(typing, alone):
    assert typing.evaluate("document.activeElement.nodeName") == "TEXTAREA"
    ask(typing, "  What is his mother ill with? ")
    typing.wait_for_selector("text=She has malaria.")
    sent = alone.said("typed")[0]
    assert sent["text"] == "What is his mother ill with?" and isinstance(sent["q"], int)
    assert typing.locator(".rests").inner_text() == "Shyam looked for the key."
    assert typing.locator(".quoted").inner_text() == "“What is his mother ill with?”"
    assert alone.said("ask") == [] == alone.said("pass"), "to type opens no call"
    assert typing.evaluate("!window.call?.room && phone.tracks.every((track) => track.readyState === 'ended')"), "is closed"
    assert typing.evaluate("sounds.filter((sound) => !sound.paused).length") == 0
    typing.evaluate("sounds.forEach((sound) => (sound.before = sound.src))")
    tap(typing, "hear_it")
    wait_for(typing, lambda: alone.sounds_asked)
    tap(typing, "type")
    assert typing.locator("textarea").input_value() == ""
    ask(typing, "And his father?")
    wait_for(typing, lambda: alone.paid == 2)
    assert len({message["q"] for message in alone.said("typed")}) == 2


def test_enter_sends_and_an_empty_field_does_not(typing, alone):
    typing.locator("textarea").press("Enter")
    tap(typing, "send")
    typing.wait_for_timeout(200)
    assert alone.said("typed") == []
    typing.locator("textarea").fill("Who?")
    typing.locator("textarea").press("Enter")
    wait_for(typing, lambda: alone.paid == 1)


def test_three_hundred_letters_and_no_more(typing, alone):
    typing.locator("textarea").press_sequentially("ಕ" * 5)
    typing.evaluate("document.querySelector('textarea').value = ''")
    typing.locator("textarea").focus()
    typing.keyboard.insert_text("ಕ" * 310)
    assert len(typing.locator("textarea").input_value()) == 300
    tap(typing, "send")
    wait_for(typing, lambda: alone.paid == 1)
    assert len(alone.said("typed")[0]["text"]) == 300


def test_what_she_types_stands_there_as_letters(typing, alone):
    alone.answer = {**alone.answer, "text": "<b>No</b> <img src=x onerror=boom()>", "book": "<i>line</i>"}
    ask(typing, "<img src=x onerror=boom()>")
    typing.wait_for_selector(".quoted")
    assert typing.locator(".quoted").inner_text() == "“<img src=x onerror=boom()>”"
    assert typing.locator(".answer").inner_text() == "<b>No</b> <img src=x onerror=boom()>"
    assert typing.locator(".rests").inner_text() == "<i>line</i>"
    assert typing.locator("#app .wall img, #app [onerror], #app .answer b, #app .leaf i").count() == 0


def test_it_stays_in_the_field_until_the_server_has_taken_it(typing, alone):
    alone.silent = {"typed"}
    ask(typing, WORD)
    typing.wait_for_timeout(300)
    assert typing.locator("textarea").input_value() == WORD
    assert typing.locator('button[data-press="send"]').get_attribute("aria-disabled") == "true"
    alone.silent = set()
    typing.wait_for_selector("text=She has malaria.", timeout=9000)
    assert {message["q"] for message in alone.said("typed")} == {alone.said("typed")[0]["q"]} and alone.paid == 1


def test_a_line_that_dies_before_the_answer_asks_and_pays_once(typing, alone):
    alone.answer, known = None, alone.answer
    ask(typing, WORD)
    typing.wait_for_selector("text=The book is thinking")
    alone.drop(stay_away=True)
    typing.wait_for_timeout(300)
    alone.answer, alone.open = known, True
    typing.wait_for_selector("text=She has malaria.", timeout=9000)
    assert len(alone.said("typed")) == 2 and alone.paid == 1
    assert alone.said("typed")[0]["q"] == alone.said("typed")[1]["q"]


def test_a_question_typed_without_any_line_goes_out_when_it_is_back(typing, alone):
    alone.drop(stay_away=True)
    ask(typing, WORD)
    typing.wait_for_selector("text=Looking for the connection", timeout=6000)
    assert typing.locator("textarea").input_value() == WORD
    alone.open = True
    typing.wait_for_selector("text=She has malaria.", timeout=9000)
    assert alone.paid == 1


def test_her_words_are_in_no_address_no_title_and_not_kept(typing, alone):
    addresses = []
    typing.on("request", lambda request: addresses.append(request.url))
    ask(typing, WORD)
    typing.wait_for_selector("text=She has malaria.")
    tap(typing, "hear_it")
    typing.wait_for_timeout(200)
    assert addresses and not any(WORD in address for address in [*addresses, typing.url])
    assert WORD not in typing.title() + typing.evaluate("JSON.stringify([localStorage, sessionStorage])")


def test_and_then_leads_back_to_the_text_where_it_stood(typing, alone):
    tap(typing, "back")
    typing.wait_for_selector(".page")
    top = "document.querySelector('.page').scrollTop"
    typing.evaluate(f"{top} += 130")
    typing.wait_for_timeout(100)
    stood = typing.evaluate(top)
    to_the_field(typing)
    ask(typing, "Who?")
    typing.wait_for_selector("text=She has malaria.")
    assert typing.evaluate(top) == pytest.approx(stood, abs=2)
    tap(typing, "go_on")
    typing.wait_for_selector('button[data-press="ask"]')
    assert typing.evaluate(top) == pytest.approx(stood, abs=2)
    assert alone.said("go_on")[-1]["way"] == "eye" and alone.said("view")


def test_after_the_last_line_she_can_still_ask_and_is_at_the_end_again(alone, opens):
    alone.read(a_night(lines=4), None)
    alone.be(line=FIRST + 3, finished=False)
    page = opens()
    tap(page, "go_on")
    page.wait_for_selector("text=You reached Milestone One.")
    to_the_field(page)
    ask(page, "Who?")
    page.wait_for_selector("text=She has malaria.")
    assert alone.you["furthest"] == FIRST + 3
    alone.over = "talk"
    alone.move("ended")
    tap(page, "go_on")
    page.wait_for_selector('button[data-press="ask"], button[data-press="pause"]')


def test_no_answer_for_long_offers_the_same_question_again(typing, alone):
    alone.answer = None
    ask(typing, "Who?")
    typing.wait_for_selector("text=No answer yet", timeout=6000)
    typing.evaluate("() => { const now = Date.now; Date.now = () => now() + 11000; }")
    typing.wait_for_selector('button[data-press="retry"]')
    tap(typing, "retry")
    wait_for(typing, lambda: len(alone.said("typed")) == 2)
    assert alone.paid == 1
    alone.write(kind="answer", text="Here.", book=None, sound=None)
    typing.wait_for_selector("text=Here.")
    assert not has(typing, "hear_it") and typing.locator(".rests").count() == 0


def test_an_answer_that_cannot_be_heard_says_so_and_stays(typing, alone):
    alone.sound_fails = True
    ask(typing, "Who?")
    typing.wait_for_selector("text=She has malaria.")
    tap(typing, "hear_it")
    typing.wait_for_selector("text=That did not work.")
    typing.wait_for_selector("text=She has malaria.")


def test_it_works_without_the_calls_library(alone, opens):
    alone.library.clear()
    alone.be(line=FIRST + 3)
    page = opens()
    tap(page, "go_on")
    until(page, "!book().paused")
    page.evaluate("phone.answer = 'no'")
    asks_aloud(page, opens=False)
    page.mouse.up()
    ask(page, "Who?")
    page.wait_for_selector("text=She has malaria.")
    assert re.search("The book answers", page.locator("#app").inner_text())
    tap(page, "go_on")
    wait_for(page, lambda: alone.you["place"] == "reading")
