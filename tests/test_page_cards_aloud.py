"""The cards by ear: one element for every sound, begun in the tap; the front, four quiet seconds, the back, the next card; and what ends it. It marks nothing."""

import re

import pytest

from tests.page_alone_browser import alone, browser, has, opens, tap  # noqa: F401
from tests.page_browser import until, wait_for
from tests.page_cards_browser import AN_IPHONE, LISTENS, buttons, question, wall
from tests.page_cards_server import NIGHT, OWN, own
from tests.page_server import FIRST, a_night, a_sound

pytestmark = pytest.mark.browser
QUIET = 4.0  # seconds in which she tries to remember
FIRST_SOUND = 1.5  # seconds from the press at most, with an answer that is there already
NO_SOUND = "No sound just now. You can read it here."
USED_UP = "That is all the reading aloud for today. You can still read it here."


@pytest.fixture
def cards(alone, opens):
    """The cards of a later day, on a phone that plays only what a tap has begun."""

    def come(*held, script=AN_IPHONE + LISTENS, **phone):
        alone.be("en", line=FIRST + 3).hold(*held)
        page = opens(script=script, **phone)
        page.set_default_timeout(9000)
        tap(page, "cards")
        page.wait_for_selector(".tabs [data-press=cards][aria-current]")
        return page

    return come


def reads(page):
    return page.locator('button[data-press="say"]').inner_text()


def spoken(page):
    return page.evaluate("window.spoken")


def is_silent(page):
    return page.evaluate("window.sounds.every((one) => one.paused)")


@pytest.mark.parametrize(("many", "word"), [(1, "Read it to me"), (2, "Read both to me"), (3, "Read them to me"), (4, "Read them to me")])
def test_the_press_says_how_much_is_read(cards, many, word):
    page = cards(*[OWN, *NIGHT][:many])
    assert reads(page) == word


def test_both_are_read_with_four_quiet_seconds_each_and_nothing_is_marked(alone, cards):
    page = cards(OWN, NIGHT[0])
    tap(page, "say")
    page.wait_for_selector(".quiet-now")
    assert page.locator(".crown p").inner_text() == "Take your time." and page.locator(".turned").count() == 0
    page.wait_for_selector(".turned")
    page.wait_for_selector(".keep:not(.turned)")
    assert question(page) == NIGHT[0]["question"]["en"] and page.locator(".crown h1").inner_text().replace("\n", " ") == "And the last one for today."
    page.wait_for_selector(".turned")
    until(page, "window.spoken.length === 4 && window.spoken[3][1] !== null")
    page.wait_for_timeout(300)
    heard = spoken(page)
    at = f"/said/w{OWN['number']}"
    assert [path for _, _, path in heard] == [f"{at}/front", f"{at}/back", "/card-sound/en/7/front.m4a", "/card-sound/en/7/back.m4a"]
    for front, back in ((0, 1), (2, 3)):
        assert QUIET - 0.1 < (heard[back][0] - heard[front][1]) / 1000 < QUIET + 0.6
    assert (heard[2][0] - heard[1][1]) / 1000 < 1, "between two cards there is no such while"
    assert page.evaluate("window.spokenBy.size") == 1 and page.evaluate("window.refused") == 0, "one element, begun in the tap"
    assert page.locator(".turned").count() == 1 and is_silent(page), "it stays at the last one"
    assert alone.counted == [] and [m["t"] for m in alone.heard] == ["hello", "cards"], "and nothing is marked"


def test_what_was_read_can_be_answered_then_and_the_other_one_comes_after_it(alone, cards):
    alone.card_sound_bytes = a_sound(0.2)
    page = cards(OWN, NIGHT[0])
    tap(page, "say")
    until(page, f"document.querySelector('.keep h1')?.textContent === {NIGHT[0]['question']['en']!r}")
    tap(page, "show")
    assert is_silent(page)
    tap(page, "remembered")
    page.wait_for_selector(".keep:not(.turned)")
    assert question(page) == OWN["question"]["en"] and alone.counted == [("remembered", NIGHT[0]["number"])]


@pytest.mark.parametrize("press", ["show", "say", "book", "not_today"])
def test_any_press_of_hers_ends_it(alone, cards, press):
    alone.card_sound_bytes = a_sound(3)
    page = cards(OWN, NIGHT[0])
    tap(page, "say")
    until(page, "window.spoken.length === 1")
    tap(page, press)
    assert is_silent(page)
    page.wait_for_timeout(int(QUIET * 1000) + 600)
    assert len(spoken(page)) == 1, "and it does not go on by itself"
    if press == "say":
        assert page.locator('button[data-press="say"]').get_attribute("aria-pressed") == "false" and question(page) == OWN["question"]["en"]


def test_also_a_press_in_the_quiet_seconds(cards):
    page = cards(OWN, NIGHT[0])
    tap(page, "say")
    page.wait_for_selector(".quiet-now")
    tap(page, "show")
    page.wait_for_timeout(int(QUIET * 1000))
    assert page.locator(".turned").count() == 1 and len(spoken(page)) == 1


def test_read_it_to_me_reads_the_side_that_is_shown_and_no_more(cards):
    page = cards(OWN)
    tap(page, "say")
    until(page, "window.spoken.length === 1 && window.spoken[0][1] !== null")
    page.wait_for_timeout(300)
    assert page.locator(".quiet-now, .turned").count() == 0 and page.locator(".saying").count() == 0
    tap(page, "show")
    tap(page, "say")
    until(page, "window.spoken.length === 2")
    assert [path.split("/")[-1] for _, _, path in spoken(page)] == ["front", "back"]


def test_from_the_press_to_the_first_sound_are_at_most_a_second_and_a_half(cards):
    page = cards(OWN)
    page.wait_for_timeout(900)
    page.evaluate("() => addEventListener('click', () => (window.tapped = performance.now()), true)")
    tap(page, "say")
    until(page, "window.spoken.length === 1")
    assert page.evaluate("(window.spoken[0][0] - window.tapped) / 1000") < FIRST_SOUND


def test_until_it_is_heard_the_voice_hangs_still(alone, cards):
    alone.card_sound_late = 1
    alone.card_sound_bytes = a_sound(3)
    page = cards(OWN)
    tap(page, "say")
    page.wait_for_selector('.saying .voice.still')
    assert page.locator('button[data-press="say"]').get_attribute("aria-pressed") == "true"
    page.wait_for_selector(".saying .voice:not(.still)")


def test_a_sound_that_does_not_come_is_said_and_the_card_stands(alone, cards):
    alone.card_sound_fails = True
    page = cards(OWN, NIGHT[0])
    tap(page, "say")
    page.wait_for_selector(".note")
    assert page.locator(".note").inner_text() == NO_SOUND and question(page) == OWN["question"]["en"] and has(page, "say")
    page.wait_for_timeout(int(QUIET * 1000) + 300)
    assert question(page) == OWN["question"]["en"], "nothing goes on without a voice"
    tap(page, "show")
    assert page.locator(".note").count() == 0


def test_a_voice_that_breaks_off_is_no_voice(alone, opens):
    """The file says that it is longer than what comes of it, and the line hangs."""
    alone.be("en", line=FIRST + 3).hold(OWN)
    hangs = LISTENS + "addEventListener('click', () => setTimeout(() => { const one = sounds.at(-1); one.pause = () => {}; Object.defineProperty(one, 'currentTime', { get: () => 0 }); }), true);"
    page = opens(script=hangs, clock=True)
    page.clock.run_for(1000)
    page.locator('button[data-press="cards"]').click()
    page.wait_for_selector(".keep")
    page.clock.run_for(1000)
    page.locator('button[data-press="say"]').click()
    page.wait_for_timeout(100)
    page.evaluate("sounds.at(-1).dispatchEvent(new Event('timeupdate'))")
    page.clock.run_for(7000)
    assert page.locator(".note").count() == 0
    page.clock.run_for(1500)
    page.wait_for_selector(".note")
    assert page.locator(".note").inner_text() == NO_SOUND


def test_a_side_without_a_sound_has_no_press_for_it(cards):
    page = cards({**OWN, "sounds": {"front": None, "back": "/said/w1/back"}})
    assert not has(page, "say") and buttons(page) == ["not_today", "show", "book", "shelf", "club"]
    tap(page, "show")
    assert has(page, "say")
    page.reload()
    page.wait_for_selector(".tabs")


def test_what_cannot_be_heard_whole_is_passed_over(alone, cards):
    alone.card_sound_bytes = a_sound(1)
    page = cards(NIGHT[0], {**NIGHT[1], "sounds": {"front": None, "back": None}}, NIGHT[2])
    assert reads(page) == "Read both to me"
    tap(page, "say")
    page.wait_for_selector(".turned")
    page.wait_for_selector(".keep:not(.turned)")
    assert question(page) == NIGHT[2]["question"]["en"]


def test_when_reading_aloud_is_used_up_her_own_card_is_still_shown_and_those_of_the_night_are_read(alone, cards):
    alone.aloud = False
    page = cards(OWN, NIGHT[0])
    assert question(page) == OWN["question"]["en"] and not has(page, "say")
    assert page.locator(".note").inner_text().replace("\n", " ") == USED_UP
    tap(page, "show")
    assert "Bayo is a fond name" in page.locator(".keep").inner_text() and not has(page, "say") and USED_UP in wall(page)
    tap(page, "remembered")
    page.wait_for_selector(".keep:not(.turned)")
    assert reads(page) == "Read it to me" and page.locator(".note").count() == 0
    tap(page, "say")
    until(page, "window.spoken.length === 1")


def test_used_up_in_the_middle_ends_there_and_is_said(alone, cards):
    page = cards(OWN, own(1))
    tap(page, "say")
    page.wait_for_selector(".quiet-now")
    alone.aloud = False
    alone.tell_state()
    page.wait_for_selector(".turned")
    page.wait_for_timeout(200)
    assert page.locator(".note").inner_text().replace("\n", " ") == USED_UP and len(spoken(page)) == 1


def test_a_card_is_silent_when_the_book_begins_and_the_book_while_a_card_is_read(alone, cards):
    alone.card_sound_bytes = a_sound(20)
    page = cards(OWN)
    assert page.evaluate("book().paused")
    tap(page, "say")
    until(page, "window.spoken.length === 1")
    assert page.evaluate("book().paused")
    tap(page, "book")
    assert is_silent(page)
    tap(page, "go_on")
    until(page, "!book().paused")
    assert spoken(page)[0][1] is not None and page.evaluate("window.sounds.filter((one) => !one.paused).length") == 1


def test_at_the_nights_end_too_it_is_one_press_for_one_side(alone, opens):
    alone.read(a_night(lines=8, seconds_a_line=0.4), None)  # nothing after Milestone One is here
    alone.be("en", line=FIRST + 7, furthest=FIRST + 6).gives = NIGHT
    page = opens(script=AN_IPHONE + LISTENS)
    tap(page, "go_on")
    page.wait_for_selector(".keep")
    tap(page, "say")
    until(page, "window.spoken.length === 1 && window.spoken[0][1] !== null")
    page.wait_for_timeout(300)
    assert page.locator(".quiet-now, .turned").count() == 0 and page.evaluate("window.refused") == 0


def test_a_newer_page_of_hers_makes_this_one_silent(alone, cards):
    alone.card_sound_bytes = a_sound(20)
    page = cards(OWN)
    tap(page, "say")
    until(page, "window.spoken.length === 1")
    alone.say({"t": "replaced"})
    page.wait_for_selector(".keep", state="detached")
    assert is_silent(page)
    alone.you = {**alone.you, "place": "door"}
    tap(page, "cards")
    page.wait_for_selector(".keep")
    assert alone.said("hello")[-1]["fresh"] is True, "a press makes it hers again"


def test_no_word_of_a_card_is_in_an_address(alone, cards):
    page = cards(OWN)
    tap(page, "say")
    wait_for(page, lambda: alone.card_sounds)
    assert all(re.fullmatch(r"/(said/\w+/(front|back)|card-sound/\w+/\d+/(front|back)\.m4a)", path) for path in alone.card_sounds)
