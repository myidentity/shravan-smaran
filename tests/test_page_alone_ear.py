"""Somebody who reads alone is read to: the first press, stop, go on, again, the phone's own controls, the end."""

import pytest

from tests.page_alone_browser import KEPT, alone, browser, has, heard_of, opens, tap  # noqa: F401
from tests.page_alone_server import SECRET
from tests.page_browser import until, wait_for
from tests.page_server import FIRST, a_night

pytestmark = pytest.mark.browser

IN_THE_TAP = """
  window.inTap = [];
  const play = HTMLMediaElement.prototype.play;
  let tap = false;
  addEventListener("click", () => (tap = true), true);
  addEventListener("click", () => (tap = false));
  HTMLMediaElement.prototype.play = function () { if (tap) window.inTap.push(this.src); return play.call(this); };
"""
CONTROLS = """
  window.controls = {};
  navigator.mediaSession.setActionHandler = (name, act) => (window.controls[name] = act);
"""


def test_opening_the_address_makes_nothing_but_a_hello(alone, opens):
    page = opens()
    page.wait_for_timeout(1500)
    assert [message["t"] for message in alone.heard] == ["hello"]
    hello = alone.heard[0]
    assert hello["alone"] is True and hello["fresh"] is True and "link" not in hello and "secret" not in hello
    assert alone.made == 0 and alone.stirs == 0
    assert page.evaluate("localStorage.length") == 0


def test_the_first_press_makes_her_a_person_and_the_book_sounds_in_that_tap(alone, opens):
    page = opens(script=IN_THE_TAP)
    until(page, "book().src.includes('/sound/en')")
    tap(page, "begin", "ear")
    assert page.evaluate("inTap.some((address) => address.includes('/sound/en'))")
    until(page, "!book().paused && book().currentTime > 1.2")
    assert alone.said("begin") == [{"t": "begin", "n": alone.said("begin")[0]["n"], "code": "en", "way": "ear"}]
    until(page, f"JSON.parse(localStorage.getItem({KEPT!r}))?.secret === {SECRET!r}")
    wait_for(page, lambda: alone.you["line"] == FIRST + 1 and alone.you["furthest"] == FIRST + 1)
    assert page.evaluate("call = window.call, true") and alone.said("ask") == []


def test_the_first_line_counts_as_soon_as_it_sounds(alone, opens):
    alone.read(a_night(seconds_a_line=8.0))
    page = opens(script="window.real = HTMLMediaElement.prototype.play;")
    page.evaluate("() => { HTMLMediaElement.prototype.play = async () => {}; }")  # the phone holds the sound back
    tap(page, "begin", "ear")
    page.wait_for_selector("text=Tap to listen")
    assert (alone.you["line"], alone.you["furthest"]) == (FIRST, FIRST - 1)
    page.evaluate("() => { HTMLMediaElement.prototype.play = window.real; }")
    tap(page, "listen")
    wait_for(page, lambda: (alone.you["line"], alone.you["furthest"]) == (FIRST, FIRST))


def test_two_quick_taps_on_a_way_in_make_one_person(alone, opens):
    page = opens()
    page.wait_for_timeout(850)
    page.locator('button[data-press="begin"]').first.dblclick()
    page.wait_for_timeout(600)
    assert alone.made == 1 and len(alone.said("begin")) == 1


def test_a_browser_that_keeps_nothing_still_reads(alone, opens):
    page = opens(script="Storage.prototype.setItem = () => { throw new Error('nothing is kept'); };")
    tap(page, "begin", "ear")
    wait_for(page, lambda: alone.you and alone.you["line"] == FIRST + 1)
    alone.drop()
    wait_for(page, lambda: len(alone.said("hello")) == 2)
    assert alone.said("hello")[1]["secret"] == SECRET  # held as long as the page is open


def test_stop_go_on_and_again(alone, opens):
    alone.be(line=FIRST + 4)
    page = opens()
    tap(page, "go_on")
    until(page, "book().currentTime > 4.4 && !book().paused")
    tap(page, "again")
    assert page.evaluate("book().currentTime") < 5.4
    tap(page, "pause")
    assert page.evaluate("book().paused")
    wait_for(page, lambda: alone.you["place"] == "paused")
    line = alone.you["line"]
    page.wait_for_selector("text=Your place is kept.")
    tap(page, "go_on")
    assert page.evaluate("book().currentTime") <= line - FIRST + 0.4  # from the beginning of the sentence
    wait_for(page, lambda: alone.you["place"] == "reading")


def test_the_sentence_that_is_said_is_the_large_one_and_no_word_is_lit(alone, opens):
    alone.read(a_night(texts={"en": {FIRST: "One is here.", FIRST + 1: "Two is here.", FIRST + 2: "Three is here."}}))
    page = opens()
    tap(page, "begin", "ear")
    until(page, "document.querySelector('.now')?.innerText.trim() === 'Two is here.'")
    assert page.locator(".words p").all_inner_texts() == ["One is here.", "Two is here.", "Three is here."]
    assert page.locator(".now .word").count() == 0


def test_a_phone_that_holds_the_sound_back_gets_one_large_press(alone, opens):
    refuse = "HTMLMediaElement.prototype.play = async function () { if (window.no !== false) throw new DOMException('no', 'NotAllowedError'); return real.call(this); };"
    page = opens(script=f"const real = HTMLMediaElement.prototype.play; {refuse}")
    tap(page, "begin", "ear")
    page.wait_for_selector("text=Tap to listen")
    assert not has(page, "ask") and not has(page, "pause")
    page.evaluate("window.no = false")
    tap(page, "listen")
    until(page, "!book().paused")
    page.wait_for_selector('button[data-press="pause"]')


def test_the_phones_own_controls_do_the_same_as_the_buttons(alone, opens):
    page = opens(script=CONTROLS)
    tap(page, "begin", "ear")
    until(page, "book().currentTime > 1.1 && !book().paused")
    assert page.evaluate("navigator.mediaSession.metadata.title") == "The banyan tree"
    assert page.evaluate("navigator.mediaSession.playbackState") == "playing"
    page.evaluate("controls.pause()")
    wait_for(page, lambda: alone.you["place"] == "paused")
    assert page.evaluate("book().paused && navigator.mediaSession.playbackState === 'paused'")
    page.evaluate("controls.play()")
    wait_for(page, lambda: alone.you["place"] == "reading")
    until(page, "!book().paused")
    page.evaluate("controls.previoustrack()")
    assert not page.evaluate("book().paused")


def test_a_phone_that_stops_the_sound_by_itself_leaves_her_with_a_stopped_book(alone, opens):
    page = opens()
    tap(page, "begin", "ear")
    until(page, "book().currentTime > 1.1 && !book().paused")
    page.evaluate("book().pause()")  # a call comes in, or the headphones are pulled out
    wait_for(page, lambda: alone.you["place"] == "paused")
    page.wait_for_selector('button[data-press="go_on"]')


def test_it_plays_on_when_the_screen_goes_dark(alone, opens):
    page = opens()
    tap(page, "begin", "ear")
    until(page, "book().currentTime > 0.5 && !book().paused")
    page.evaluate("""() => {
      Object.defineProperty(document, "hidden", { get: () => true, configurable: true });
      Object.defineProperty(document, "visibilityState", { get: () => "hidden", configurable: true });
      document.dispatchEvent(new Event("visibilitychange"));
    }""")
    wait_for(page, lambda: alone.you["line"] >= FIRST + 2)
    assert not page.evaluate("book().paused")


def test_the_last_line_leads_to_the_end_and_from_there_everything_goes_on(alone, opens):
    alone.read(a_night(lines=8), None)  # nothing after Milestone One is here
    alone.be(line=FIRST + 6)
    page = opens()
    tap(page, "go_on")
    page.wait_for_selector("text=You reached Milestone One.")
    wait_for(page, lambda: alone.you["place"] == "ended")
    assert alone.you["line"] == alone.you["furthest"] == FIRST + 7
    assert page.evaluate("book().paused")
    assert has(page, "ask") and has(page, "restart")
    tap(page, "restart")
    assert not page.evaluate("book().paused")
    wait_for(page, lambda: alone.you["place"] == "reading")
    assert alone.you["line"] < FIRST + 3 and alone.you["furthest"] == FIRST + 7


def test_enough_for_today_leads_to_the_first_screen(alone, opens):
    alone.be(line=FIRST + 4)
    page = opens()
    tap(page, "go_on")
    tap(page, "pause")
    tap(page, "leave")
    page.wait_for_selector("text=Where were we?")
    wait_for(page, lambda: alone.you["place"] == "door")
    assert page.evaluate("book().paused")
    assert heard_of(alone, "go_on", "pause", "leave") == ["go_on", "pause", "leave"]
