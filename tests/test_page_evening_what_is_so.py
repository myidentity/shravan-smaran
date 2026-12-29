"""What the open evening says of itself and of her: before the count is over what will be read and where the rest is; at its end no more than she has heard; and who Svaram is, until she has asked it once."""

import pytest

from tests.page_evening_browser import KEPT, browser, evening, into_the_talk, opens, says, tap, word  # noqa: F401
from tests.page_hindi import LANGUAGES
from tests.phone import of_night, words_in

pytestmark = pytest.mark.browser
WHO = "[data-key=who-svaram]"


def spoken(page, where):
    return " ".join(page.locator(where).inner_text().split())


@pytest.mark.parametrize("code", LANGUAGES)
def test_the_count_says_what_is_read_what_comes_then_and_where_the_rest_is(evening, opens, code):  # noqa: F811
    evening.speaks(code)
    evening.count_ms = 60_000
    page = opens(code)
    tap(page, "join_now")
    page.wait_for_selector(".counted")
    first, rest = (of_night(one, words_in(code)) for one in word(code, "near_the_end"))
    assert (spoken(page, "h1"), spoken(page, ".promise-box p")) == (first, rest)
    assert spoken(page, ".begins-in") == word(code, "begins_in")
    begins, number = page.locator(".begins-in").bounding_box(), page.locator(".counted").bounding_box()
    assert begins["y"] + begins["height"] <= number["y"] + 1, "over the number"
    assert page.locator("button.main").inner_text() == words_in(code)["together"]["not_now"]
    tap(page, "wait")
    page.wait_for_selector("[data-press=join_now]")


@pytest.mark.parametrize("finished", [False, True])
@pytest.mark.parametrize("code", LANGUAGES)
def test_at_the_end_it_says_that_she_reached_the_milestone_only_where_she_has(evening, opens, code, finished):  # noqa: F811
    evening.finished = finished
    page = into_the_talk(evening, opens, code, turn=4)
    tap(page, "end_evening")
    page.wait_for_selector("[data-press=cards]")
    words = words_in(code)
    said = words["alone"]["the_end"] if finished else words["evening"]["heard_the_end"]
    assert [spoken(page, "h1"), spoken(page, ".sheet .answer")] == [of_night(one, words) for one in said]
    assert (of_night(words["alone"]["the_end"][0], words) in page.locator("#app").inner_text()) == finished


@pytest.mark.parametrize("code", LANGUAGES)
def test_the_press_that_ends_the_evening_says_so_and_has_no_play_sign(evening, opens, code):  # noqa: F811
    page = into_the_talk(evening, opens, code, turn=4)
    main = page.locator("button.main")
    assert main.inner_text() == word(code, "end") and main.locator("svg").count() == 0


@pytest.mark.parametrize("code", LANGUAGES)
def test_who_svaram_is_stands_under_ask_svaram_until_she_has_asked_once(evening, opens, code):  # noqa: F811
    page = into_the_talk(evening, opens, code, turn=4)
    says(page, "turn", number=None)
    assert spoken(page, WHO) == words_in(code)["together"]["who_svaram"]
    tap(page, "ask_svaram")
    says(page, "asked", person=1)
    page.wait_for_selector(WHO, state="detached")
    says(page, "asked", person=None)
    page.wait_for_selector("[data-press=ask_svaram]")
    assert page.locator(WHO).count() == 0
    assert page.evaluate(f"JSON.parse(localStorage.getItem('{KEPT}')).asked") is True, "and not on her next evening either"


def test_while_svaram_can_no_more_nothing_says_that_it_answers(evening, opens):  # noqa: F811
    page = into_the_talk(evening, opens, turn=2)
    evening.tell_state(svaram_spent=True)
    page.wait_for_selector(WHO, state="detached")


def test_nothing_that_was_said_is_put_across_here(evening, opens):  # noqa: F811
    """The three speak in the visitor's own language, and nobody else is there: whatever comes, the evening has no place for it."""
    page = into_the_talk(evening, opens, turn=4)
    page.evaluate("call.join('p-9')")
    before = page.evaluate("document.getElementById('app').innerHTML")
    for person in (9, *(one["id"] for one in evening.people)):
        says(page, "put_across", person=person, language="kn", text="Same with us!", said="ನಮ್ಮಲ್ಲೂ ಹಾಗೇ!")
    page.wait_for_timeout(100)
    assert page.evaluate("document.getElementById('app').innerHTML") == before
