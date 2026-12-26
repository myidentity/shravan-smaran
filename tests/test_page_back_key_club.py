"""The phone's own back key at a club's address: it does what the arrow on the screen does, and leaves the app only from the club's page, or from the door."""

import pytest

from tests.back_key import COUNTS, back_key, entries, goes_forward, is_left_by_the_next
from tests.page_browser import opener
from tests.page_club_screens import stands
from tests.page_letters_screens import they_have_written
from tests.page_letters_server import LettersServer
from tests.page_server import FIRST
from tests.page_starting_screens import door_somebody_else
from tests.page_together_browser import browser, club, friend, live, phone, press, until, wait_for  # noqa: F401
from tests.test_page_club_page import tap

pytestmark = pytest.mark.browser
PAGE, KEY = "main.our-club:not(.leaving):not(.choosing):not(.locked-out)", "s3cret-of-the-inviter"


def on_its_page(club, phone, **more):  # noqa: F811
    stands(club, "en", **more)
    page = phone(wait=PAGE)
    page.evaluate(COUNTS)
    return page


def test_from_the_room_to_the_clubs_page_and_then_out(club, phone):
    page = on_its_page(club, phone)
    address = page.url
    tap(page, "come_in")
    page.wait_for_selector("main.gather")
    back_key(page)
    page.wait_for_selector(PAGE)
    wait_for(page, lambda: club.said("leave"))
    assert page.url == address and club.you["place"] == "door"
    assert page.evaluate("untouched") == [] and is_left_by_the_next(page)


def test_from_a_question_to_the_stopped_book_and_from_there_to_the_clubs_page(club, phone):
    page = on_its_page(club, phone)
    club.people = [friend(0, "reading", FIRST + 22)]
    club.move("paused", line=FIRST + 20)
    page.wait_for_selector("[data-press=go_on]")
    tap(page, "go_on")
    tap(page, "ask")
    page.wait_for_selector("[data-press=done]")
    back_key(page)
    page.wait_for_selector("[data-press=go_on]")
    wait_for(page, lambda: club.you["place"] == "paused")
    until(page, "phone.tracks.every((track) => track.readyState === 'ended')")
    assert club.said("leave") == []
    back_key(page)
    page.wait_for_selector(PAGE)
    assert page.evaluate("untouched") == [] and is_left_by_the_next(page)


@pytest.mark.parametrize(("name", "there"), [("when", ".choosing"), ("leave_club", ".leaving")])
def test_what_stands_behind_a_press_of_the_clubs_page_is_shut_and_nothing_is_done(club, phone, name, there):
    page = on_its_page(club, phone, started=True)
    tap(page, name)
    page.wait_for_selector(there)
    heard = len(club.heard)
    back_key(page)
    page.wait_for_selector(PAGE)
    assert [one["t"] for one in club.heard[heard:] if one["t"] not in ("stir", "ping")] == []
    goes_forward(page)
    assert page.locator(PAGE).count() == 1 and is_left_by_the_next(page)


def test_the_key_of_whoever_started_the_club_is_in_no_entry(club, phone):
    stands(club, "en", started=True)
    page = phone(secret=KEY, wait=PAGE)
    tap(page, "come_in")
    page.wait_for_selector("main.gather")
    told = entries(page)
    assert len(told) > 2 and not [one for one in told if KEY in one or "#" in one] and len(set(told[1:])) == 1
    assert KEY not in page.evaluate("JSON.stringify(history.state)")


def test_an_arrow_that_waits_for_its_answer_is_not_pressed_twice(club, phone):
    page = on_its_page(club, phone)
    tap(page, "come_in")
    page.wait_for_selector("main.gather")
    club.silent.add("leave")
    live(page)
    page.evaluate("document.querySelector('button.round').setAttribute('aria-busy', 'true')")
    back_key(page)
    assert club.said("leave") == [] and page.locator("main.gather").count() == 1


def test_at_the_door_it_leads_from_a_name_of_ones_own_to_the_names(club, phone):
    then = door_somebody_else(club, "en")
    page = phone()
    page.evaluate(COUNTS)
    then(page)
    page.wait_for_selector("[data-press=to_names]")
    back_key(page)
    page.wait_for_selector(".whom")
    assert page.evaluate("untouched") == [] and is_left_by_the_next(page)


@pytest.fixture
def writing(browser, tmp_path):  # noqa: F811
    """The page of a club that writes, where three have written and she has finished."""
    server, opened = LettersServer(tmp_path), []
    they_have_written(server, "en")
    page = opener(browser, server, opened)(wait=PAGE)
    page.evaluate(COUNTS)
    yield page
    problems = page.problems
    for context in opened:
        context.close()
    server.stop()
    assert problems == []


def test_from_the_letter_she_writes_to_the_letters_and_to_the_clubs_page_and_her_words_stay(writing):
    page = writing
    tap(page, "letters")
    page.wait_for_selector(".letters")
    tap(page, "write")
    page.locator("#letter").fill("My mother too.")
    back_key(page)
    page.wait_for_selector(".letters")
    back_key(page)
    page.wait_for_selector(PAGE)
    assert page.evaluate("untouched") == []
    tap(page, "letters")
    tap(page, "write")
    assert page.input_value("#letter") == "My mother too."
    for _ in range(2):
        back_key(page)
    page.wait_for_selector(PAGE)
    assert is_left_by_the_next(page)
