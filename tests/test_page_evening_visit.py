"""The way through the open evening on the page: what "Join now" does in the tap itself, who the visitor is, that nothing asks for a microphone or a call before the talk, and what is
seen when something fails on the way."""

import json
import re

import pytest

from tests.page_browser import live
from tests.page_evening_browser import KEPT, browser, evening, into_the_talk, opens, press, says, tap, until, wait_for, word  # noqa: F401
from tests.page_evening_server import FROM
from tests.page_hindi import LANGUAGES

pytestmark = pytest.mark.browser
WATCH_SOUND = """
  window.played = [];
  const play = HTMLMediaElement.prototype.play;
  let tap = false;
  addEventListener("click", () => (tap = true), true);
  addEventListener("click", () => (tap = false));
  HTMLMediaElement.prototype.play = function () { played.push({ tap, which: sounds.indexOf(this) }); return play.call(this); };
"""


def test_join_now_wakes_every_sound_in_the_tap_itself(evening, opens):  # noqa: F811
    """An iPhone lets an element sound later only if a finger has once started it: the book's, the one of the three, and those of the call."""
    page = opens(script=WATCH_SOUND)
    tap(page, "join_now")
    page.wait_for_selector(".counted")
    woken = {one["which"] for one in page.evaluate("played") if one["tap"]}
    assert woken == set(range(page.evaluate("sounds.length"))) and len(woken) == 6, "the book, the three, and four voices"


def test_who_becomes_a_person_here_is_the_one_who_reads_alone(evening, opens):  # noqa: F811
    page = opens()
    assert "secret" not in evening.said("hello")[0] and page.evaluate("localStorage.length") == 0
    tap(page, "join_now")
    page.wait_for_selector(".counted")
    evening.say({"t": "who", "secret": "a-new-secret"})
    until(page, f"JSON.parse(localStorage.getItem('{KEPT}') ?? '{{}}').secret === 'a-new-secret'")
    page.reload()
    page.wait_for_selector("button")
    hello = evening.said("hello")[-1]
    assert (hello["secret"], hello["evening"], hello["fresh"]) == ("a-new-secret", True, True) and "a-new-secret" not in page.url


def test_the_secret_of_the_bare_address_is_found_and_her_language_with_it(evening, opens):  # noqa: F811
    evening.visit["you"] = {"language": "kn"}
    page = opens("en", known="from-before")
    page.get_by_role("button", name=word("kn", "join")).wait_for()
    assert evening.said("hello")[0]["secret"] == "from-before"
    tap(page, "join_now")
    wait_for(page, lambda: evening.said("join_now"))
    assert evening.said("join_now")[0]["code"] == "kn"


def test_nothing_asks_for_a_microphone_or_a_call_before_the_talk(evening, opens):  # noqa: F811
    evening.count_ms = 300
    page = opens()
    tap(page, "join_now")
    page.wait_for_selector("[data-press=pause]")
    tap(page, "pause")
    page.wait_for_selector("[data-press=go_on]")
    assert page.locator("[data-press=ask], [data-press=discuss], [data-press=talk], [data-press=join]").count() == 0
    assert evening.said("pass") == [] and page.evaluate("phone.asked.length") == 0
    assert page.evaluate("Boolean(window.LivekitClient)"), "but what the call needs is fetched already"


def test_the_talk_opens_by_itself_after_the_last_line_and_she_is_muted(evening, opens):  # noqa: F811
    evening.visits("en", "paused", line=evening.last)
    page = opens()
    tap(page, "go_on")
    page.wait_for_selector(".evening-talk", timeout=6000)
    until(page, "window.call?.room")
    assert [one["room"] for one in evening.said("pass")] == ["club"] and page.evaluate("phone.asked.length") == 0
    assert page.locator(".crown .where").inner_text().replace("\n", " ") == word("en", "title")


def test_while_they_count_the_sound_is_brought_to_where_the_book_begins(evening, opens):  # noqa: F811
    evening.count_ms = 60_000
    page = opens()
    tap(page, "join_now")
    page.wait_for_selector(".counted")
    begins = evening.night["en"]["starts"][str(FROM)]
    page.wait_for_function(f"Math.abs(book().currentTime - {begins}) < 0.1")
    assert page.evaluate("book().paused")


def test_not_yet_leads_back_and_join_now_leads_in_again(evening, opens):  # noqa: F811
    page = opens()
    tap(page, "join_now")
    tap(page, "wait")
    page.wait_for_selector("[data-press=join_now]")
    assert len(evening.said("leave")) == 1 and evening.said("wait") == []
    tap(page, "join_now")
    page.wait_for_selector(".counted")


def test_a_double_tap_on_join_now_does_not_press_not_yet(evening, opens):  # noqa: F811
    page = opens()
    live(page)
    page.locator("[data-press=join_now]").dblclick()
    page.wait_for_selector(".counted")
    page.wait_for_timeout(300)
    assert len(evening.said("join_now")) == 1 and evening.said("leave") == []


READS_TO_HER, HER_CARDS = "/#read-to-me", "/#cards"  # both signs open the first book, which is the evening's; the page there takes them out of its address (`test_page_alone_go_on.py`, `test_page_see_the_cards.py`)


# The tops, and what fails


@pytest.mark.parametrize("code", LANGUAGES)
def test_a_top_that_is_found_at_the_press_says_one_sentence_and_offers_the_book(evening, opens, code):  # noqa: F811
    evening.speaks(code)
    page = opens(code)
    evening.visit = {**evening.visit, "over": True}
    tap(page, "join_now")
    over = re.split(r"[.।] ", word(code, "over_today"))[0]
    page.wait_for_function("over => document.querySelector('h1').innerText.replace(/\\s+/g, ' ').startsWith(over)", arg=over)
    assert page.locator(".notice:not(:empty)").count() == 0, "never an error in its place"
    assert page.locator("button.main").count() == 1
    tap(page, "read_to_me")
    page.wait_for_url(f"{evening.address}{READS_TO_HER}")


def test_when_the_press_does_not_arrive_it_can_be_pressed_again(evening, opens):  # noqa: F811
    page = opens()
    evening.silent.add("join_now")
    tap(page, "join_now")
    page.wait_for_selector(".notice:not(:empty)")
    evening.silent.clear()
    tap(page, "join_now")
    page.wait_for_selector(".counted")


@pytest.mark.parametrize("used_up", ["enough", "svaram_spent"])
def test_a_top_on_the_way_is_no_error_and_no_sentence_of_a_club(evening, opens, used_up):  # noqa: F811
    page = into_the_talk(evening, opens, turn=2)
    evening.tell_state(**{used_up: True})
    if used_up == "svaram_spent":  # with the minutes the call has gone too
        says(page, "cannot")
    page.wait_for_timeout(200)
    assert page.locator(".notice:not(:empty), .note, .knows").count() == 0
    evening.is_over("top")
    that_was, still = word("en", "that_was").split(". ")
    page.get_by_text(f"{that_was}.").wait_for()
    assert page.get_by_text(still).count() == 1 and page.locator("button.main").get_attribute("data-press") == "cards"


# The talk's end


def test_the_press_that_ends_the_evening_ends_it_and_the_cards_are_at_her_own_book(evening, opens):  # noqa: F811
    page = into_the_talk(evening, opens, turn=4)
    tap(page, "talk")
    page.wait_for_selector("[data-press=stop_talking]")
    tap(page, "end_evening")
    page.wait_for_selector("[data-press=cards]")
    assert len(evening.said("enough")) == 1 and evening.said("go_on") == []
    assert not page.evaluate("phone.tracks.some((track) => track.readyState === 'live')") and page.locator(".of-wood").count() == 0
    until(page, "!window.call.room")
    tap(page, "cards")
    page.wait_for_url(f"{evening.address}{HER_CARDS}")


def test_back_from_the_talk_is_the_first_screen(evening, opens):  # noqa: F811
    page = into_the_talk(evening, opens, turn=1)
    says(page, "turn", number=2)
    page.wait_for_selector(".says-it")
    tap(page, "leave")
    page.wait_for_selector("[data-press=join_now]")
    until(page, "!window.call.room")
    assert page.evaluate("sounds.every((sound) => sound.paused)")
    page.wait_for_timeout(700)
    assert page.locator("[data-press=join_now]").count() == 1, "nothing of the evening comes back"


def test_a_second_evening_on_the_same_page_begins_with_nothing_of_the_first(evening, opens):  # noqa: F811
    page = into_the_talk(evening, opens, turn=3)
    says(page, "turn", number=4)
    says(page, "turn", number=None)
    page.wait_for_selector(".promise-box")
    tap(page, "leave")
    evening.turn = 0
    tap(page, "join_now")
    page.wait_for_selector(".sheet")
    evening.in_the_talk("en").tell_state()
    page.wait_for_selector(".evening-talk")
    assert page.locator(".promise-box").count() == 0 and page.locator(".says-it").count() == 0


# A line that dies, another tab


def test_a_line_that_dies_in_the_talk_comes_back_without_a_new_page(evening, opens):  # noqa: F811
    page = into_the_talk(evening, opens, turn=1)
    evening.drop()
    wait_for(page, lambda: len(evening.said("hello")) == 2)
    assert evening.said("hello")[-1]["fresh"] is False and page.locator(".evening-talk").count() == 1


def test_another_tab_has_taken_the_evening_and_join_now_takes_it_back(evening, opens):  # noqa: F811
    page = into_the_talk(evening, opens, turn=1)
    evening.say({"t": "replaced"})
    page.wait_for_selector("[data-press=join_now]")
    until(page, "!window.call.room")
    hellos = len(evening.said("hello"))
    page.wait_for_timeout(1200)
    assert len(evening.said("hello")) == hellos, "it does not come back by itself"
    tap(page, "join_now")
    page.wait_for_selector(".evening-talk")
    assert evening.said("hello")[-1]["fresh"] is True and len(evening.said("join_now")) == 2


def test_the_page_is_silent_about_what_it_holds(evening, opens):  # noqa: F811
    page = into_the_talk(evening, opens, turn=1)
    said = json.dumps(evening.heard)
    assert "grandmother" not in said and page.url == f"{evening.address}/club"
