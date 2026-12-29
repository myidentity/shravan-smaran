"""The turns of the three on the page: each is heard once, its words stand there, and the worker is told when it began and when it was over, also where the sound is no kinder than
it can be: it never ends, it does not come, the phone holds it back."""

import pytest

from tests.page_browser import live
from tests.page_evening_browser import browser, evening, into_the_talk, opens, press, says, settle, tap, told, until, wait_for, word  # noqa: F401
from tests.page_evening_screens import a_fact
from tests.page_evening_server import THE_EVENING
from tests.page_hindi import LANGUAGES
from tests.page_server import a_sound

pytestmark = pytest.mark.browser
SPEAKS = ".speaking .of-wood"


def words_of(number, code="en"):
    return THE_EVENING.turn(number).said[code]


def is_over(page, number):
    until(page, f"call.told.some(({{ t, number }}) => t === 'turn_over' && number === {number})")


@pytest.mark.parametrize("code", LANGUAGES)
def test_a_turn_is_played_with_its_words_and_the_worker_is_told_when_it_began_and_was_over(evening, opens, code):  # noqa: F811
    page = into_the_talk(evening, opens, code)
    says(page, "turn", number=1)
    page.wait_for_selector(SPEAKS)
    assert page.locator(".says-it").inner_text() == words_of(1, code)
    assert page.locator(".speaking").get_attribute("aria-label") == word(code, "label.speaking", name=word(code, "names")[0])
    is_over(page, 1)
    assert told(page) == [["turn_began", 1], ["turn_over", 1]]
    assert page.locator(SPEAKS).count() == 0 and page.locator(".says-it").count() == 1, "the words stay until something new is said"
    says(page, "turn", number=2)
    page.get_by_text(words_of(2, code)).wait_for()
    assert page.locator(".says-it").count() == 1
    is_over(page, 2)


def test_the_sounds_are_there_before_the_talk(evening, opens):  # noqa: F811
    fetched = []
    evening.count_ms = 60_000
    page = opens()
    page.on("request", lambda request: fetched.append(request.url.split("/")[-1]) if "/evening-sound/" in request.url else None)
    assert fetched == [], "nothing is fetched for whoever only looks"
    tap(page, "join_now")
    wait_for(page, lambda: sorted(fetched) == [f"{number}.m4a" for number in range(1, 5)])


def test_a_sound_that_never_ends_is_taken_to_be_over_a_moment_after_its_length(evening, opens):  # noqa: F811
    evening.sounds[1] = a_sound(60)
    page = into_the_talk(evening, opens)
    says(page, "turn", number=1)
    page.wait_for_selector(SPEAKS)
    is_over(page, 1)
    assert page.evaluate("sounds.every((sound) => sound.paused)")


@pytest.mark.parametrize("how", ["nobody has made it", "it is gone", "the phone holds it back", "it does not begin"])
def test_without_a_sound_the_words_stand_alone_for_as_long_as_saying_them_takes(evening, opens, how):  # noqa: F811
    if how == "nobody has made it":
        evening.sounds = {}
    page = into_the_talk(evening, opens)
    if how == "it is gone":
        page.evaluate("() => { HTMLMediaElement.prototype.play = () => Promise.reject(new DOMException('gone', 'NotSupportedError')); }")
    elif how == "the phone holds it back":
        page.evaluate("() => { HTMLMediaElement.prototype.play = () => Promise.reject(new DOMException('no', 'NotAllowedError')); }")
    elif how == "it does not begin":
        page.evaluate("() => { HTMLMediaElement.prototype.play = () => new Promise(() => {}); }")
    says(page, "turn", number=1)
    page.get_by_text(words_of(1)).wait_for()
    is_over(page, 1)
    assert told(page) == [["turn_began", 1], ["turn_over", 1]]
    assert page.locator(".says-it").get_attribute("aria-live") == "polite", "now it is read out"


def test_ask_svaram_silences_the_turn_in_the_tap_and_it_is_said_anew_when_the_worker_says_so(evening, opens):  # noqa: F811
    evening.seconds, evening.sounds[1] = 30, a_sound(30)
    page = into_the_talk(evening, opens)
    says(page, "turn", number=1)
    page.wait_for_selector(SPEAKS)
    tap(page, "ask_svaram")
    assert page.locator(".says-it").count() == 0 and page.evaluate("sounds.every((sound) => sound.paused)")
    page.wait_for_selector("[data-press=svaram_done]")
    until(page, "call.told.some(({ t }) => t === 'ask')")  # the worker is told a moment after the press stands there
    assert told(page) == [["turn_began", 1], ["ask", None]], "it was not over"
    says(page, "says", q=3, kind="answer", text="Yes.", sentences=["Yes."])
    says(page, "asked", person=1)
    says(page, "asked", person=None)
    page.wait_for_selector(".board")
    says(page, "turn", number=1)
    page.wait_for_selector(SPEAKS)
    assert page.locator(".board").count() == 0 and page.locator(".says-it").inner_text() == words_of(1)


def test_a_turn_that_is_told_twice_is_said_once(evening, opens):  # noqa: F811
    evening.seconds, evening.sounds[1] = 30, a_sound(30)
    page = into_the_talk(evening, opens)
    says(page, "turn", number=1)
    page.wait_for_selector(SPEAKS)
    page.wait_for_timeout(300)
    before = page.evaluate("Math.max(...sounds.map((sound) => sound.paused ? 0 : sound.currentTime))")
    says(page, "turn", number=1)
    page.wait_for_timeout(200)
    assert page.evaluate("Math.max(...sounds.map((sound) => sound.paused ? 0 : sound.currentTime))") > before > 0, "it goes on"
    assert told(page) == [["turn_began", 1]] * 2, "and the worker is told once more that it has begun"


def test_a_turn_of_another_talk_or_one_that_is_not_there_changes_nothing(evening, opens):  # noqa: F811
    page = into_the_talk(evening, opens)
    page.evaluate("call.svaram({ t: 'turn', discussion: 5, number: 1 })")
    says(page, "turn", number=9)
    page.evaluate("call.says('p-7', { t: 'turn', discussion: 8812734551, number: 1 })")  # from somebody who is not the worker
    page.wait_for_timeout(300)
    assert page.locator(".says-it").count() == 0 and told(page) == []


def test_a_fact_that_is_put_right_hangs_with_the_one_whose_words_it_is_until_the_next_turn(evening, opens):  # noqa: F811
    page = into_the_talk(evening, opens, turn=2)
    says(page, "turn", number=3)
    is_over(page, 3)
    a_fact(page, "en")
    page.get_by_label(word("en", "label.to", name="Dev")).wait_for()
    assert page.locator(".says-it").count() == 0
    says(page, "turn", number=4)
    page.get_by_text(words_of(4)).wait_for()
    assert page.locator(".board").count() == 0


def test_what_is_put_right_of_her_own_words_shows_none_of_the_three(evening, opens):  # noqa: F811
    page = into_the_talk(evening, opens, turn=4)
    a_fact(page, "en", whose=1)
    page.wait_for_selector(".board")
    assert page.locator(".board .face").count() == 0


def test_after_the_last_turn_it_is_hers_and_nothing_of_the_three_stands_there(evening, opens):  # noqa: F811
    page = into_the_talk(evening, opens, turn=3)
    says(page, "turn", number=4)
    is_over(page, 4)
    assert page.locator(".promise-box").count() == 0, "not before the worker says so: Svaram may still put it right"
    says(page, "turn", number=None)
    page.locator(".promise-box").wait_for()
    assert page.locator(".says-it").count() == 0 and page.locator(".of-wood.rests").count() == 3


def test_a_page_that_is_loaded_after_the_last_turn_knows_that_it_is_hers(evening, opens):  # noqa: F811
    evening.in_the_talk("en", turn=4)
    page = opens()
    page.locator(".promise-box").wait_for()
    page.locator("[data-press=hear_them]").wait_for()


def test_tap_to_listen_does_not_silence_the_turn_that_is_being_said(evening, opens):  # noqa: F811
    """The page was loaded in the middle of the talk, and this browser lets it sound all the same."""
    evening.seconds, evening.sounds[1] = 30, a_sound(30)
    evening.in_the_talk("en")
    page = opens()
    until(page, "window.call?.room")
    page.evaluate("call.join('svaram')")
    says(page, "turn", number=1)
    page.wait_for_selector(SPEAKS)
    assert page.locator(".says-it").get_attribute("aria-live") == "off", "it is heard, and does not stand alone"
    tap(page, "hear_them")
    page.wait_for_timeout(200)
    assert page.evaluate("sounds.some((sound) => !sound.paused && sound.currentTime > 0)")


def test_nobody_pretends_to_listen_while_she_speaks(evening, opens):  # noqa: F811
    page = into_the_talk(evening, opens, turn=1)
    tap(page, "talk")
    page.wait_for_selector("[data-press=stop_talking]")
    three, svaram = word("en", "cannot_hear").split(". ")
    page.get_by_text(f"{three}.").wait_for()
    assert page.locator(".of-wood.rests").count() == 3 and page.get_by_text(svaram).count() == 1
    tap(page, "stop_talking")
    until(page, "!document.querySelector('.hears-whom')")


def test_when_svaram_is_not_there_the_worker_is_told_nothing_late(evening, opens):  # noqa: F811
    """What was kept for a new worker would end a turn that this one has just begun."""
    page = into_the_talk(evening, opens)
    says(page, "turn", number=1)
    page.wait_for_selector(SPEAKS)
    page.evaluate("call.part('svaram')")
    until(page, "!document.querySelector('.speaking')")
    page.evaluate("call.join('svaram')")
    page.wait_for_timeout(200)
    assert told(page) == [["turn_began", 1]]


def test_svaram_that_does_not_come_is_sent_for_again(evening, opens):  # noqa: F811
    page = into_the_talk(evening, opens, svaram_is_there=False, clock=True)
    page.clock.run_for(9_000)
    wait_for(page, lambda: len(evening.said("call_svaram")) == 1)
    stirs = evening.stirs
    page.clock.run_for(4_000)
    assert len(evening.said("call_svaram")) == 1 and evening.stirs == stirs, "and that is no press of hers"


def test_the_words_of_the_three_come_from_a_file_that_may_come_late(evening, opens):  # noqa: F811
    evening.file_fails = True
    page = opens()
    evening.file_fails = False
    evening.count_ms = 100
    tap(page, "join_now")
    page.wait_for_selector(".sheet")
    evening.in_the_talk("en").tell_state()
    until(page, "window.call?.room")
    page.evaluate("call.join('svaram')")
    says(page, "turn", number=1)
    page.get_by_text(words_of(1)).wait_for()


__all__ = ["live", "press", "settle"]
