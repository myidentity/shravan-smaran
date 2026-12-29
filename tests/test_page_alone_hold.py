"""The microphone hears only while a finger holds the press: one hold is one question, letting go completes it, and between two holds nothing of the room is heard."""

import pytest

from tests.page_alone_browser import HELD, alone, asks_aloud, browser, has, hold, let_go, opens, tap  # noqa: F401
from tests.page_browser import until, wait_for
from tests.page_server import FIRST
from tests.phone import words_in
from tests.test_page_alone_aloud import ANSWER, open_mics, svaram

pytestmark = pytest.mark.browser

WAYS = pytest.mark.parametrize("way", ["ear", "eye"])
SOUND = "phone.tracks.filter((track) => track.readyState === 'live' && track.enabled).length"  # microphones to which the room is loud
BESIDE = {"book": "Shyam looked for the key.", "sound": None}


def reads(alone, opens, way="ear", code="en", **phone):  # noqa: F811
    if code == "hi":
        alone.speaks("hi")
    alone.be(code, line=FIRST + 3, way=way)
    page = opens(locale=f"{code}-IN", **phone)
    tap(page, "go_on")
    page.wait_for_selector("button[data-press=ask]")
    return page


def says(page, code, key):
    words = words_in(code)["alone"]
    for part in key.split("."):
        words = words[part]
    page.get_by_text(words, exact=True).first.wait_for()


def in_the_call(page, server):
    until(page, "window.call?.room")
    page.evaluate("call.join('svaram')")
    until(page, "call.published.length > 0")
    svaram(page, server, t="ear", open=True)


def told(page, kind="done"):
    return page.evaluate("kind => call.told.filter(({ t }) => t === kind).map(({ ask }) => ask)", kind)


# ---- between two holds nothing is heard


@WAYS
def test_ask_the_book_opens_no_microphone_and_no_call_and_tells_nobody(alone, opens, way):  # noqa: F811
    page = reads(alone, opens, way)
    tap(page, "ask")
    says(page, "en", "hold.head")
    page.wait_for_timeout(600)
    assert page.evaluate("phone.asked") == [] and page.locator(".open-now").count() == 0
    assert alone.said("ask") == [] == alone.said("pass") and alone.you["place"] == {"ear": "paused", "eye": "text"}[way]
    assert has(page, "type") and page.locator(HELD).count() == 1 and not has(page, "done")


@WAYS
def test_letting_go_completes_the_question_without_a_second_press(alone, opens, way):  # noqa: F811
    page = reads(alone, opens, way)
    asks_aloud(page)
    in_the_call(page, alone)
    assert page.evaluate("call.published.at(-1).name") == f"held-{alone.asks}" and page.evaluate(SOUND) == 1
    assert not has(page, "done")
    let_go(page)
    assert page.evaluate(SOUND) == 0, "from this moment on the room is silent"
    page.wait_for_selector("text=The book is thinking")
    wait_for(page, lambda: told(page) == [alone.asks])
    svaram(page, alone, t="thinking", q=7, text="Who was ill?")
    until(page, "phone.tracks.every((track) => track.readyState === 'ended')")
    svaram(page, alone, **ANSWER, **(BESIDE if way == "eye" else {}))
    page.wait_for_selector("text=He was ill.")
    page.wait_for_timeout(500)
    assert open_mics(page) == 0 and len(alone.said("ask")) == 1, "nothing is open under the answer"


def test_by_ear_the_next_question_is_a_hold_of_its_own_under_the_answer(alone, opens):  # noqa: F811
    page = reads(alone, opens)
    asks_aloud(page)
    in_the_call(page, alone)
    let_go(page)
    first = alone.asks
    wait_for(page, lambda: told(page) == [first])
    svaram(page, alone, t="thinking", q=7, text="Who was ill?")
    svaram(page, alone, **ANSWER)
    page.wait_for_selector("text=He was ill.")
    wait_for(page, lambda: alone.you["place"] == "paused")
    svaram(page, alone, t="heard", text="somebody in the room")  # it cannot come, for no microphone is open. If it came it would be nobody's question
    page.wait_for_timeout(200)
    assert page.get_by_text("He was ill.").is_visible() and page.get_by_text("somebody in the room").count() == 0
    under = page.locator(HELD).bounding_box()
    hold(page)
    wait_for(page, lambda: len(alone.said("ask")) == 2 and alone.asks != first)
    assert told(page, "hush"), "Svaram is silent while she speaks"
    until(page, f"call.published.at(-1).name === 'held-{alone.asks}'")
    assert page.locator(HELD).bounding_box() == under, "the press stays under her finger"
    svaram(page, alone, t="ear", open=True)
    let_go(page)
    wait_for(page, lambda: told(page) == [first, alone.asks])
    assert page.evaluate(SOUND) == 0


# ---- a tap, the phone's own question, and everything that takes the finger away


@WAYS
@pytest.mark.parametrize("code", ["en", "kn", "hi"])
def test_a_tap_asks_nothing_and_says_to_hold(alone, opens, way, code):  # noqa: F811
    page = reads(alone, opens, way, code)
    tap(page, "ask")
    page.locator(HELD).click()
    says(page, code, "hold.keep")
    until(page, "phone.tracks.every((track) => track.readyState === 'ended')")
    page.wait_for_timeout(400)
    assert told(page) == [] if page.evaluate("Boolean(window.call)") else True
    assert page.locator(HELD).inner_text().strip() == words_in(code)["alone"]["hold"]["word"]
    wait_for(page, lambda: alone.you["place"] == {"ear": "paused", "eye": "text"}[way])


def test_the_phones_own_question_ends_the_hold_and_then_the_screen_says_hold(alone, opens):  # noqa: F811
    page = reads(alone, opens)
    page.evaluate("phone.answer = 'wait'")
    asks_aloud(page, opens=False)
    page.wait_for_selector("text=Press “Allow”")
    page.mouse.up()
    page.wait_for_timeout(200)
    page.evaluate("phone.decide()")
    says(page, "en", "hold.keep")
    until(page, "phone.tracks.length === 1 && phone.tracks[0].readyState === 'ended'")
    page.evaluate("phone.answer = 'yes'")
    hold(page)
    in_the_call(page, alone)
    let_go(page)
    wait_for(page, lambda: told(page) == [alone.asks])


GOES = {
    "it slides off": lambda page: page.mouse.move(20, 200),
    "the phone takes it": lambda page: page.evaluate("dispatchEvent(new PointerEvent('pointercancel', { pointerId: 1 }))"),
    "a second finger": lambda page: page.evaluate("document.body.dispatchEvent(new PointerEvent('pointerdown', { pointerId: 9, bubbles: true }))"),
    "the page is hidden": lambda page: page.evaluate("Object.defineProperty(document, 'hidden', { value: true, configurable: true }), document.dispatchEvent(new Event('visibilitychange'))"),
    "another window": lambda page: page.evaluate("dispatchEvent(new Event('blur'))"),
    "the page goes": lambda page: page.evaluate("dispatchEvent(new Event('pagehide'))"),
}


@pytest.mark.parametrize("how", GOES)
def test_whatever_takes_the_finger_away_is_a_letting_go(alone, opens, how):  # noqa: F811
    page = reads(alone, opens)
    asks_aloud(page)
    in_the_call(page, alone)
    page.wait_for_timeout(450)
    GOES[how](page)
    assert page.evaluate(SOUND) == 0
    wait_for(page, lambda: told(page) == [alone.asks])


def test_a_finger_that_rolls_a_little_still_holds(alone, opens):  # noqa: F811
    page = reads(alone, opens)
    asks_aloud(page)
    box = page.locator(HELD).bounding_box()
    page.mouse.move(box["x"] + box["width"] / 2 + 30, box["y"] - 25)
    page.wait_for_timeout(450)
    assert page.evaluate(SOUND) == 1 and page.locator(".large-mic.open-now").count() == 1


def test_a_resting_finger_brings_no_menu_and_marks_no_words(alone, opens):  # noqa: F811
    page = reads(alone, opens)
    tap(page, "ask")
    page.wait_for_selector(HELD)
    look = page.evaluate("(({ touchAction, userSelect }) => [touchAction, userSelect])(getComputedStyle(document.querySelector('button[data-hold]')))")
    assert look == ["none", "none"] and page.evaluate("getComputedStyle(document.querySelector('.sheet')).userSelect") == "none"
    asked = "(kind) => { const event = new Event(kind, { bubbles: true, cancelable: true }); document.querySelector('button[data-hold] .word-on').dispatchEvent(event); return event.defaultPrevented; }"
    assert [page.evaluate(asked, kind) for kind in ("contextmenu", "selectstart", "dragstart")] == [True] * 3


def test_a_hold_has_a_longest_length_and_the_screen_says_when_it_has_closed(alone, opens):  # noqa: F811
    page = reads(alone, opens, clock=False, script="const timer = window.setTimeout; window.setTimeout = (what, wait, ...more) => timer(what, wait === 30000 ? 1500 : wait, ...more);")
    asks_aloud(page)
    in_the_call(page, alone)
    says(page, "en", "hold_long")
    assert page.evaluate(SOUND) == 0
    wait_for(page, lambda: told(page) == [alone.asks])


# ---- without a finger


@pytest.mark.parametrize("by", ["keyboard", "click"])
def test_whoever_cannot_hold_begins_with_one_press_and_ends_with_the_next(alone, opens, by):  # noqa: F811
    page = reads(alone, opens)
    tap(page, "ask")
    page.wait_for_selector(HELD)
    press = (lambda: page.locator(HELD).press("Enter")) if by == "keyboard" else (lambda: page.evaluate("document.querySelector('button[data-hold]').click()"))
    press()
    page.wait_for_selector(".large-mic.open-now")
    in_the_call(page, alone)
    page.wait_for_timeout(450)
    assert page.evaluate(SOUND) == 1 and page.locator(HELD).get_attribute("aria-pressed") == "true"
    press()
    assert page.evaluate(SOUND) == 0
    wait_for(page, lambda: told(page) == [alone.asks])


# ---- what was said is not lost


def test_what_was_said_before_the_call_stood_is_complete_only_when_svaram_can_hear(alone, opens):  # noqa: F811
    """ "Done" before Svaram's ear is there would be lost, and with it her question."""
    page = reads(alone, opens)
    asks_aloud(page)
    let_go(page)
    until(page, "window.call?.room")
    page.evaluate("call.join('svaram')")
    until(page, "call.published.length > 0")
    page.wait_for_timeout(500)
    assert told(page) == [] and page.evaluate("phone.tracks.at(-1).readyState") == "live", "what was kept of her words is still on its way"
    svaram(page, alone, t="ear", open=True)
    wait_for(page, lambda: told(page) == [alone.asks])


@WAYS
def test_not_a_word_heard_leads_back_to_the_press(alone, opens, way):  # noqa: F811
    page = reads(alone, opens, way)
    asks_aloud(page)
    in_the_call(page, alone)
    let_go(page)
    svaram(page, alone, t="nothing")
    says(page, "en", "hold.not_heard")
    assert open_mics(page) == 0 and page.locator(HELD).count() == 1


# ---- a finger, as the browser makes one: its touches, not a mouse's


class Finger:
    def __init__(self, page):
        self.sends = page.context.new_cdp_session(page)
        box = page.locator(HELD).bounding_box()
        self.at = {"x": box["x"] + box["width"] / 2, "y": box["y"] + box["height"] / 2}

    def does(self, what, *points):
        self.sends.send("Input.dispatchTouchEvent", {"type": what, "touchPoints": list(points)})

    def lands(self):
        self.does("touchStart", {**self.at, "id": 1})


WAYS_OFF = {
    "lifted": lambda finger: finger.does("touchEnd"),
    "taken by the phone": lambda finger: finger.does("touchCancel"),
    "slid off": lambda finger: finger.does("touchMove", {"x": 60, "y": 150, "id": 1}),
    "joined by a second": lambda finger: finger.does("touchStart", {**finger.at, "id": 1}, {"x": 60, "y": 150, "id": 2}),
}


@pytest.mark.parametrize("way", ["ear", "eye"])
@pytest.mark.parametrize("how", WAYS_OFF)
def test_a_touch_holds_for_as_long_as_it_rests_and_not_longer(alone, opens, how, way):  # noqa: F811
    page = reads(alone, opens, way)
    tap(page, "ask")
    page.wait_for_selector(HELD)
    finger = Finger(page)
    finger.lands()
    page.wait_for_selector(".large-mic.open-now")
    in_the_call(page, alone)
    page.wait_for_timeout(1500)  # longer than a phone waits before it takes a resting finger for a long press
    assert page.evaluate(SOUND) == 1 and page.locator(".is-held").count() == 1 and page.evaluate("getSelection().toString()") == ""
    WAYS_OFF[how](finger)
    until(page, f"{SOUND} === 0")
    wait_for(page, lambda: told(page) == [alone.asks])
    assert len(alone.said("ask")) == 1


def test_a_short_touch_says_to_hold(alone, opens):  # noqa: F811
    page = reads(alone, opens)
    tap(page, "ask")
    page.wait_for_selector(HELD)
    finger = Finger(page)
    finger.lands()
    finger.does("touchEnd")
    says(page, "en", "hold.keep")
    page.wait_for_timeout(500)
    assert open_mics(page) == 0 and page.locator(HELD).get_attribute("aria-pressed") == "false"
