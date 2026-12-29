"""Asking the shelf of clubs on its page, typed and aloud: what is sent and how often, what may come of it, and the way out of each. What it has from the shelf of books is tested there too
(`test_page_shelf_asking.py`, `test_page_shelf_spoken.py`); here it is tested that it holds for the clubs."""

import pytest

from tests.back_key import COUNTS, back_key, is_left_by_the_next
from tests.page_browser import wait_for
from tests.page_clubs_browser import browser, clubs, names, opens, says, shown, tap, word  # noqa: F401
from tests.page_clubs_screens import reasons
from tests.page_hindi import LANGUAGES, speaks_the_language_of_each_test
from tests.page_clubs_server import KANNADA, MOTHERS, OWN, SLOW, SUNDAY, THE_APPS, found
from tests.test_page_shelf_asking import told
from tests.test_page_shelf_spoken import LISTENS, is_shut, speaks

pytestmark = pytest.mark.browser
in_its_language = speaks_the_language_of_each_test("clubs")
WISH = "Somebody to write to"


def asked(server):
    return [message["text"] for message in server.said("ask_clubs")]


@pytest.fixture
def shelf(clubs, opens):  # noqa: F811
    page = opens("en", script=COUNTS)
    page.wait_for_timeout(850)
    return page


@pytest.fixture
def ticking(clubs, opens):  # noqa: F811
    """The phone's clock stands still but where a test turns it."""
    page = opens("en", clock=True)
    page.clock.run_for(900)
    return page


@pytest.mark.parametrize("code", LANGUAGES)
@pytest.mark.parametrize("number", [1, 2, 3])
def test_an_example_is_asked_by_one_press_in_her_language_and_stands_in_the_field(clubs, opens, number, code):  # noqa: F811
    page = opens(code)
    example = clubs.visit["shelf"]["examples"][code][number - 1]
    page.wait_for_timeout(850)
    page.locator(f'[data-press="example"][data-value="{number}"]').click()
    page.wait_for_selector(".three-of-them")
    (sent,) = clubs.said("ask_clubs")
    assert (sent["text"], sent["code"]) == (example, code) and isinstance(sent["q"], int) and page.locator("textarea").input_value() == example
    assert clubs.said("ask_shelf") == [], "the books are not asked"


def test_what_she_types_is_sent_once_and_with_enter_too(clubs, shelf):  # noqa: F811
    field, send = shelf.locator(".mood textarea"), shelf.locator(".sends")
    assert field.get_attribute("maxlength") == "300" and send.get_attribute("aria-disabled") == "true" and send.get_attribute("aria-label") == "Look for a club"
    field.fill(f"  {WISH} ")
    shelf.evaluate("() => { const send = document.querySelector('.sends'); send.click(); send.click(); }")
    shelf.wait_for_selector(".three-of-them")
    assert asked(clubs) == [WISH]
    field.fill("Another")
    field.press("Enter")
    wait_for(shelf, lambda: asked(clubs) == [WISH, "Another"])


def test_up_to_three_clubs_stand_there_in_their_order_each_with_what_speaks_for_it(clubs, shelf):  # noqa: F811
    clubs.brings = reasons("en", OWN, SLOW, MOTHERS)
    says(shelf, WISH)
    shelf.wait_for_selector(".three-of-them")
    assert shown(shelf) == [(one["id"], one["why"]) for one in clubs.brings["clubs"]] and shelf.locator(".the-evening, .examples").count() == 0
    assert shelf.locator(".its-club").first.get_attribute("aria-label").startswith("Each in their own language. They write to each other") and shelf.locator(".choice button").inner_text() == "All the clubs"
    tap(shelf, "whole_shelf")
    assert len(names(shelf)) == 6 and shelf.locator("textarea").input_value() == "" and shelf.locator(".examples button").count() == 3


def test_a_club_that_does_not_stand_there_is_not_drawn(clubs, shelf):  # noqa: F811
    clubs.brings = {"how": "found", "clubs": [{"id": "w-gone", "why": "Long."}, {"id": SLOW, "why": "Slow."}, {"id": "toString", "why": "No."}]}
    says(shelf, WISH)
    shelf.wait_for_selector(".three-of-them")
    assert shown(shelf) == [(SLOW, "Slow.")] and "Long." not in shelf.locator("#app").inner_text()
    clubs.brings = {"how": "found", "clubs": [{"id": "w-gone", "why": "Long."}]}
    says(shelf, "Another")
    shelf.wait_for_selector("[data-press=ask_anew]")


def test_a_club_that_leaves_the_shelf_while_its_answer_stands_there_leaves_the_answer(clubs, shelf):  # noqa: F811
    clubs.brings = reasons("en", SLOW, OWN)
    says(shelf, WISH)
    shelf.wait_for_selector(".three-of-them")
    clubs.stands([one for one in THE_APPS if one["id"] != SLOW], tell=True)
    wait_for(shelf, lambda: [one for one, _ in shown(shelf)] == [OWN])


def test_an_answer_to_an_older_request_is_not_shown(clubs, shelf):  # noqa: F811
    clubs.brings = None
    says(shelf, WISH)
    shelf.wait_for_selector(".looks")
    tap(shelf, "whole_shelf")
    says(shelf, "Another")
    shelf.wait_for_selector(".looks")
    older, newer = [message["q"] for message in clubs.said("ask_clubs")]
    clubs.say(found(older, clubs=[{"id": SLOW, "why": "The older."}]))
    shelf.wait_for_timeout(300)
    assert shown(shelf) == [] and shelf.locator(".looks").count() == 1
    clubs.say(found(newer, clubs=[{"id": OWN, "why": "The newer."}]))
    shelf.wait_for_selector(".three-of-them")
    clubs.say(found(older, clubs=[{"id": SLOW, "why": "The older."}]))
    shelf.wait_for_timeout(300)
    assert shown(shelf) == [(OWN, "The newer.")]


def test_while_it_looks_her_words_stay_and_nothing_can_be_sent(clubs, shelf):  # noqa: F811
    clubs.brings = None
    shelf.locator("[data-press=example]").nth(1).click()
    shelf.wait_for_selector(".looks")
    assert told(shelf) == "Looking along the clubs" and shelf.locator("textarea").input_value() == "I read in Kannada"
    assert shelf.locator("textarea").get_attribute("readonly") is not None and shelf.locator(".sends").get_attribute("aria-disabled") == "true"
    assert shelf.evaluate("document.activeElement.innerText?.trim()") == "Looking along the clubs", "a screen reader stands at the sentence"


@pytest.mark.parametrize("way", ["arrow", "stop", "key", "own"])
def test_whatever_leads_away_ends_it_and_what_comes_later_is_not_shown(clubs, shelf, way):  # noqa: F811
    clubs.brings = None
    says(shelf, WISH)
    shelf.wait_for_selector(".looks")
    if way == "key":
        back_key(shelf)
    else:
        shelf.wait_for_timeout(850)
        shelf.locator({"arrow": "button.round", "stop": ".choice button", "own": "[data-press=start_a_club]"}[way]).click()
    clubs.say(found(clubs.said("ask_clubs")[0]["q"], clubs=[{"id": SLOW, "why": "Late."}]))
    shelf.wait_for_timeout(300)
    if way == "own":
        assert shelf.locator(".ways").count() == 1
        return
    assert shown(shelf) == [] and shelf.locator("textarea").input_value() == WISH and len(names(shelf)) == 6
    assert shelf.evaluate("untouched") == [] and is_left_by_the_next(shelf)


@pytest.mark.parametrize("brings", [reasons("en", SLOW), {"how": "none"}, {"how": "failed"}, {"how": "over"}], ids=lambda one: one["how"])
def test_every_answer_has_the_arrow_and_one_press_in_words_and_the_phones_key_leads_to_the_clubs(clubs, shelf, brings):  # noqa: F811
    clubs.brings = brings
    says(shelf, WISH)
    shelf.wait_for_selector(".looks", state="detached")
    assert shelf.locator("button.round[data-press=whole_shelf]").count() == 1 and shelf.locator(".choice button").count() == 1
    back_key(shelf)
    shelf.wait_for_selector(".the-evening")
    assert shelf.locator(".told-you, .three-of-them").count() == 0 and is_left_by_the_next(shelf)


def test_where_nothing_suits_one_can_ask_anew_or_start_one(clubs, shelf):  # noqa: F811
    clubs.brings = {"how": "none"}
    says(shelf, "Detective stories")
    shelf.wait_for_selector("[data-press=ask_anew]")
    assert told(shelf).split("\n") == ["No club here is quite that.", "Start one of your own."] and len(names(shelf)) == 6
    tap(shelf, "ask_anew")
    assert shelf.locator("textarea").input_value() == "" and shelf.evaluate("document.activeElement.matches('textarea')")


def test_after_ten_seconds_it_no_longer_looks(clubs, ticking):  # noqa: F811
    clubs.brings = None
    ticking.locator(".mood textarea").fill(WISH)
    ticking.locator(".sends").click()
    wait_for(ticking, lambda: len(asked(clubs)) == 1)
    ticking.wait_for_timeout(100)
    ticking.clock.run_for(9700)
    assert told(ticking) == "Looking along the clubs"
    ticking.clock.run_for(600)
    assert told(ticking) == "That took too long. Ask again." and ticking.locator("textarea").input_value() == WISH
    ticking.clock.run_for(30_000)
    assert len(asked(clubs)) == 1, "nothing is asked again by itself"


def test_a_line_that_goes_ends_the_looking_and_the_shelf_comes_back_with_it(clubs, shelf):  # noqa: F811
    clubs.brings = None
    says(shelf, WISH)
    shelf.wait_for_selector(".looks")
    shelf.wait_for_timeout(200)
    clubs.drop()
    shelf.wait_for_selector(".told-you:not(.looks)", timeout=1500)
    assert told(shelf) == "That took too long. Ask again."
    wait_for(shelf, lambda: len(clubs.said("hello")) == 2)
    shelf.wait_for_timeout(200)
    assert told(shelf) == "That took too long. Ask again." and shelf.locator("textarea").input_value() == WISH and len(asked(clubs)) == 1


@pytest.mark.parametrize("way", ["sorry", "over", "aloud"])
def test_when_all_the_asking_of_the_day_is_used_up_it_says_so_and_asks_no_more(clubs, shelf, way):  # noqa: F811
    clubs.brings = {"how": "over"}
    if way != "over":
        clubs.whys = {"ask_clubs": "all", "hear_shelf": "all"}
    if way == "aloud":
        shelf.locator(".mic").click()
    else:
        says(shelf, WISH)
    shelf.wait_for_selector(".told-you:not(.looks)")
    assert told(shelf).split("\n") == ["That is all the asking for today.", "The clubs are here."] and is_shut(shelf)
    assert shelf.locator("textarea, .sends, .mic, .examples").count() == 0 and len(names(shelf)) == 6
    tap(shelf, "whole_shelf")
    assert shelf.locator(".told-you, textarea, .sends, .mic, .examples").count() == 0 and shelf.locator(".crown").inner_text() == "Nobody to read with?"


# Aloud


def test_what_she_says_goes_once_and_comes_back_as_words_in_the_field_and_is_asked(clubs, shelf):  # noqa: F811
    assert shelf.evaluate("phone.asked.length") == 0, "nothing but her tap opens it"
    speaks(shelf)
    assert shelf.evaluate("phone.asked.map(({ tap }) => tap)") == [True] and shelf.locator("h1").inner_text() == "What kind of club would suit you?"
    shelf.wait_for_timeout(900)
    tap(shelf, "done_speaking")
    assert is_shut(shelf), "it is closed before anything is sent"
    shelf.wait_for_selector(".three-of-them")
    ((kind, sound),) = clubs.recordings
    assert kind.startswith("audio/webm") and len(sound) > 1000 and asked(clubs) == ["a ghost, please"] == [shelf.locator("textarea").input_value()]
    assert [message["code"] for message in clubs.said("hear_shelf")] == ["en"]


def test_after_twelve_seconds_it_ends_by_itself(clubs, ticking):  # noqa: F811
    ticking.locator(".mic").click()
    ticking.wait_for_selector(LISTENS)
    ticking.clock.run_for(11_800)
    assert clubs.recordings == [] and not is_shut(ticking)
    ticking.clock.run_for(400)
    assert is_shut(ticking)
    wait_for(ticking, lambda: len(clubs.recordings) == 1)


@pytest.mark.parametrize("way", ["arrow", "key", "example", "sheet", "own", "evening"])
def test_whatever_leads_away_closes_the_microphone_and_nothing_is_sent(clubs, shelf, way):  # noqa: F811
    speaks(shelf)
    shelf.wait_for_timeout(900)
    if way == "key":
        back_key(shelf)
    else:
        press = {"arrow": "whole_shelf", "example": "example", "sheet": "one_club", "own": "start_a_club", "evening": "join_now"}[way]
        shelf.locator(f"[data-press={press}]").first.click()
    assert is_shut(shelf)
    shelf.wait_for_timeout(500)
    assert clubs.recordings == [] and asked(clubs) == ([] if way != "example" else ["Somebody to write to, without a fixed hour"])


def test_a_phone_that_says_no_leads_to_the_field(clubs, shelf):  # noqa: F811
    shelf.evaluate("phone.answer = 'no'")
    shelf.locator(".mic").click()
    shelf.wait_for_selector("[data-press=type_shelf]")
    assert shelf.locator(".no-mic").inner_text() == " ".join(word("en", "no_mic.refused", "alone")) and shelf.locator(".told-you").count() == 0
    tap(shelf, "type_shelf")
    assert shelf.evaluate("document.activeElement.matches('textarea')") and clubs.recordings == []


def test_where_a_phone_records_nothing_there_is_no_microphone(clubs, opens):  # noqa: F811
    page = opens("en", script="delete window.MediaRecorder;")
    assert page.locator(".mic").count() == 0 and page.locator("textarea").count() == 1


def test_what_speaks_for_a_club_can_never_become_markup(clubs, shelf):  # noqa: F811
    clubs.brings = {"how": "found", "clubs": [{"id": KANNADA, "why": "<img src=x onerror=alert(1)>"}, {"id": SUNDAY, "why": None}]}
    says(shelf, WISH)
    shelf.wait_for_selector(".three-of-them")
    assert shown(shelf)[0] == (KANNADA, "<img src=x onerror=alert(1)>") and shelf.locator(".three-of-them img").count() == 0
