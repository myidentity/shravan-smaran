"""Asking the shelf aloud: her own tap opens the microphone, twelve seconds at most, the sound goes once, and the words that come of it stand in the field and are asked."""

import pytest

from tests.back_key import COUNTS, back_key, is_left_by_the_next
from tests.page_alone_browser import alone, browser, has, opens, tap  # noqa: F401
from tests.page_browser import wait_for
from tests.page_shelf_screens import to_the_shelf
from tests.phone import words_in

pytestmark = pytest.mark.browser
OPEN = "phone.tracks.filter((track) => track.readyState === 'live').length"
LISTENS = ".is-heard [data-press=done_speaking]:not([aria-disabled])"


@pytest.fixture
def shelf(alone, opens):  # noqa: F811
    page = opens(script=COUNTS)
    to_the_shelf(page)
    page.wait_for_timeout(850)
    return page


def speaks(page):
    page.locator(".mood .mic").click()
    page.wait_for_selector(LISTENS)


def is_shut(page):
    return page.evaluate(OPEN) == 0


def test_what_she_says_goes_once_and_comes_back_as_words_in_the_field(alone, shelf):  # noqa: F811
    assert shelf.evaluate("phone.asked.length") == 0, "nothing but her tap opens it"
    speaks(shelf)
    assert shelf.evaluate("phone.asked.map(({ tap }) => tap)") == [True] and shelf.evaluate(OPEN) == 1
    assert shelf.locator(".is-heard").inner_text().split("\n")[0] == "I’m listening" and shelf.locator("textarea").count() == 0
    shelf.wait_for_timeout(900)
    tap(shelf, "done_speaking")
    assert is_shut(shelf), "it is closed before anything is sent"
    shelf.wait_for_selector(".three-found")
    ((kind, sound),) = alone.recordings
    assert kind.startswith("audio/webm") and sound[:4] == b"\x1a\x45\xdf\xa3" and len(sound) > 1000, "what this phone records, and as that"
    assert [message["text"] for message in alone.said("ask_shelf")] == ["a ghost, please"] and shelf.locator("textarea").input_value() == "a ghost, please"
    assert [message["code"] for message in alone.said("hear_shelf")] == ["en"] and alone.made == 0


def test_a_done_that_comes_twice_sends_once(alone, shelf):  # noqa: F811
    speaks(shelf)
    shelf.wait_for_timeout(900)
    shelf.evaluate("() => { const done = document.querySelector('[data-press=done_speaking]'); done.click(); done.click(); }")
    shelf.wait_for_selector(".three-found")
    assert len(alone.recordings) == 1 == len(alone.said("ask_shelf"))


@pytest.mark.parametrize("way", ["arrow", "key", "cards", "book", "example", "sheet"])
def test_whatever_leads_away_closes_the_microphone_and_nothing_is_sent(alone, shelf, way):  # noqa: F811
    speaks(shelf)
    shelf.wait_for_timeout(900)
    if way == "key":
        back_key(shelf)
    else:
        shelf.locator({"arrow": "button.round", "cards": ".tabs [data-press=cards]", "book": ".tabs [data-press=book]", "example": "[data-press=example]", "sheet": "[data-press=one_book]"}[way]).first.click()
    assert is_shut(shelf)
    shelf.wait_for_timeout(500)
    assert alone.recordings == [] and [message["text"] for message in alone.said("ask_shelf")] == ([] if way != "example" else ["A love story with a ghost in it"])
    if way in ("arrow", "key"):
        assert has(shelf, "example") and shelf.locator(".books li").count() == 21 and is_left_by_the_next(shelf)


def test_words_that_come_after_the_arrow_are_not_asked(alone, shelf):  # noqa: F811
    alone.hears_after = 1.5
    speaks(shelf)
    shelf.wait_for_timeout(900)
    shelf.locator("[data-press=done_speaking]").click()
    wait_for(shelf, lambda: alone.recordings)
    assert shelf.locator(".told-you").inner_text() == "Looking along the shelf"
    shelf.wait_for_timeout(850)
    shelf.locator("button.round").click()
    shelf.wait_for_timeout(1500)
    assert alone.said("ask_shelf") == [] and shelf.locator("textarea").input_value() == "" and has(shelf, "example")


def test_after_twelve_seconds_it_ends_by_itself_and_is_sent(alone, opens):  # noqa: F811
    page = opens(clock=True)
    page.clock.run_for(900)
    page.locator("[data-press=shelf]").click()
    page.wait_for_selector(".books li")
    page.clock.run_for(900)
    page.locator(".mood .mic").click()
    page.wait_for_selector(LISTENS)
    page.clock.run_for(11_800)
    assert page.evaluate(OPEN) == 1 and page.locator(".is-heard").count() == 1
    page.clock.run_for(400)
    assert is_shut(page)
    wait_for(page, lambda: len(alone.recordings) == 1)
    page.wait_for_selector(".three-found")


def test_the_words_she_had_typed_come_back_when_she_thinks_better_of_it(alone, shelf):  # noqa: F811
    shelf.locator("textarea").fill("a deer")
    speaks(shelf)
    tap(shelf, "whole_shelf")
    assert shelf.locator("textarea").input_value() == "a deer"


def test_where_the_phone_says_no_it_says_so_and_she_may_type(alone, shelf):  # noqa: F811
    shelf.evaluate("phone.answer = 'no'")
    shelf.locator(".mood .mic").click()
    shelf.wait_for_selector("[data-press=type_shelf]")
    assert shelf.locator(".no-mic").inner_text() == " ".join(words_in("en")["alone"]["no_mic"]["refused"]) and shelf.locator("button.round").count() == 1
    assert shelf.locator(".told-you").count() == 0 and shelf.locator("textarea").count() == 1, "small, beside the field that is there"
    tap(shelf, "type_shelf")
    assert shelf.evaluate("document.activeElement.matches('textarea')") and shelf.locator(".no-mic").count() == 0
    assert alone.recordings == [] == alone.said("ask_shelf")


def test_while_the_phone_asks_nothing_says_that_she_is_heard(alone, shelf):  # noqa: F811
    shelf.evaluate("phone.answer = 'wait'")
    shelf.locator(".mood .mic").click()
    shelf.wait_for_timeout(500)
    assert shelf.locator(".is-heard .says").inner_text() == "Press “Allow”" and shelf.locator("[data-press=done_speaking]").get_attribute("aria-disabled") == "true"
    shelf.locator("button.round").click()
    shelf.evaluate("phone.decide()")
    shelf.wait_for_timeout(300)
    assert is_shut(shelf) and shelf.locator(".is-heard").count() == 0, "an Allow that comes too late opens nothing"


def test_where_nothing_was_heard_it_says_so_and_she_may_say_it_again(alone, shelf):  # noqa: F811
    alone.hears = "  "
    speaks(shelf)
    shelf.wait_for_timeout(900)
    tap(shelf, "done_speaking")
    shelf.wait_for_selector(".choice [data-press=speak_shelf]")
    assert shelf.locator(".told-you").inner_text() == "I did not hear that. Say it again." and alone.said("ask_shelf") == []
    alone.hears = "a ghost"
    tap(shelf, "speak_shelf")
    shelf.wait_for_selector(LISTENS)
    shelf.wait_for_timeout(900)
    tap(shelf, "done_speaking")
    shelf.wait_for_selector(".three-found")
    assert len(alone.recordings) == 2 == len(alone.said("hear_shelf")), "each recording has a word of its own"


def test_where_no_words_come_it_took_too_long_and_the_press_is_not_dead(alone, shelf):  # noqa: F811
    alone.hears = None
    speaks(shelf)
    shelf.wait_for_timeout(900)
    tap(shelf, "done_speaking")
    shelf.wait_for_selector(".told-you:not(.looks)")
    assert shelf.locator(".told-you").inner_text() == "That took too long. Ask again." and shelf.locator(".choice button").get_attribute("data-press") == "speak_shelf"
    assert len(alone.recordings) == 1 and alone.said("ask_shelf") == []


def test_past_the_top_of_the_day_her_microphone_is_closed_again(alone, shelf):  # noqa: F811
    alone.why = {"hear_shelf": "all"}
    shelf.locator(".mood .mic").click()
    shelf.wait_for_selector(".told-you:not(.looks)")
    assert shelf.locator(".told-you").inner_text().startswith("That is all the asking for today.") and shelf.locator(".mic").count() == 0
    shelf.wait_for_timeout(400)
    assert is_shut(shelf) and len(alone.said("hear_shelf")) == 1 and alone.recordings == []


def test_a_microphone_that_the_phone_takes_away_sends_nothing(alone, shelf):  # noqa: F811
    speaks(shelf)
    shelf.wait_for_timeout(600)
    shelf.evaluate("() => { const [track] = phone.tracks; track.stop(); track.dispatchEvent(new Event('ended')); }")
    shelf.wait_for_selector(".examples")
    shelf.wait_for_timeout(300)
    assert shelf.locator(".is-heard").count() == 0 and alone.recordings == []


def test_a_newer_page_of_hers_closes_the_microphone_of_this_one(alone, opens):  # noqa: F811
    alone.be()
    page = opens()
    to_the_shelf(page)
    page.wait_for_timeout(850)
    speaks(page)
    alone.say({"t": "replaced"})
    page.wait_for_selector(".is-heard", state="detached")
    assert is_shut(page)


def test_a_phone_that_cannot_record_has_no_press_for_it(alone, opens):  # noqa: F811
    page = opens(script="delete window.MediaRecorder")
    to_the_shelf(page)
    assert page.locator(".mic").count() == 0 and page.locator(".sends").count() == 1
