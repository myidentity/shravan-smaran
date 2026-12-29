"""She types to Svaram at the open evening: the three are silent meanwhile, the evening does not end while letters come, and her question goes to Svaram alone."""

import json

import pytest

from tests.page_browser import until, wait_for
from tests.page_evening_browser import browser, evening, into_the_talk, opens, says, tap, told, word  # noqa: F401
from tests.page_hindi import LANGUAGES
from tests.page_server import a_sound
from tests.phone import words_in

pytestmark = pytest.mark.browser
FIELD = ".evening-talk textarea"
WHY = "Why was the zyxomma ashamed?"


def types(page):
    return page.evaluate("call.told.filter(({ t }) => t === 'types').map(({ on }) => on)")


def no_microphone(page, press):
    page.evaluate("phone.answer = 'no'")
    tap(page, press)
    page.wait_for_selector(FIELD)
    return page


@pytest.mark.parametrize("press", ["talk", "ask_svaram"])
@pytest.mark.parametrize("code", LANGUAGES)
def test_the_field_stands_there_at_once_whichever_she_pressed(evening, opens, code, press):  # noqa: F811
    page = no_microphone(into_the_talk(evening, opens, code, turn=4), press)
    says(page, "turn", number=None)
    words = words_in(code)
    assert page.locator(".no-mic").inner_text() == " ".join(words["alone"]["no_mic"]["refused"]), "nothing is said of others who would hear her: nobody is there"
    assert page.locator("h1").count() == 0
    assert page.get_by_text(word(code, "played")).count() == 1, "the three are still to be seen, so it stands there what they are"


def test_her_question_goes_to_svaram_alone_and_the_answer_comes_where_a_spoken_one_does(evening, opens):  # noqa: F811
    page = no_microphone(into_the_talk(evening, opens, turn=4), "talk")
    says(page, "turn", number=None)
    page.locator(FIELD).fill(WHY)
    page.locator(FIELD).press("Enter")
    until(page, "call.told.some(({ t }) => t === 'ask')")
    question = page.evaluate("call.told.find(({ t }) => t === 'ask')")
    assert (question["text"], question["to"]) == (WHY, ["svaram"]) and "zyxomma" not in json.dumps(evening.heard)
    says(page, "taken", q=question["q"])
    page.wait_for_selector(FIELD, state="detached")
    says(page, "says", q=9, kind="answer", text="Others might laugh.", sentences=["Others might laugh."])
    page.wait_for_selector(".board h1:has-text('Others might laugh.')")
    assert types(page) == [True, False]


@pytest.mark.parametrize("press", ["talk", "ask_svaram"])
def test_whoever_of_the_three_speaks_is_silent_while_she_types(evening, opens, press):  # noqa: F811
    evening.seconds, evening.sounds[2] = 30.0, a_sound(30.0)
    page = into_the_talk(evening, opens, turn=1)
    says(page, "turn", number=2)
    page.wait_for_selector(".speaking .of-wood")
    no_microphone(page, press)
    assert page.evaluate("sounds.every((sound) => sound.paused)") and page.locator(".speaking").count() == 0
    assert types(page) == [True]
    tap(page, "back_to_talk")
    until(page, "call.told.at(-1).t === 'types' && call.told.at(-1).on === false")
    assert told(page, "turn_over") == [], "it was not over, and is said anew"


def test_she_types_for_two_minutes_and_the_server_and_the_worker_hear_that_she_is_there(evening, opens):  # noqa: F811
    page = no_microphone(into_the_talk(evening, opens, turn=4, clock=True), "ask_svaram")
    before = evening.stirs
    for _ in range(60):
        page.locator(FIELD).press("a")
        page.clock.run_for(2000)
        evening.say({"t": "here"})
        page.wait_for_timeout(20)
    wait_for(page, lambda: evening.stirs - before >= 5)
    assert evening.stirs - before <= 6 and types(page) == [True] * (1 + evening.stirs - before)
