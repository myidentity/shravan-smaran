"""The microphone of a talk: whoever comes in is muted, it opens by a tap alone, and Svaram hears it under this talk's own name."""

import pytest

from tests.page_alone_browser import has, tap
from tests.page_browser import until, wait_for
from tests.page_talk_browser import browser, club, into_the_talk, is_open, opens, svaram, text, tracks  # noqa: F401
from tests.page_talk_server import NUMBER, a_club

pytestmark = pytest.mark.browser


def in_the_open_room(club, opens):  # noqa: F811
    """Talking with somebody, and no talk is open yet."""
    club.be("en", "door", "Asha").people = a_club(2)
    page = opens()
    tap(page, "come_in")
    until(page, "window.call?.room")
    return page


def talks(page):
    """A tap on "Talk" in the room before the book, by a button of the test's own: that room is not what is tested here."""
    page.evaluate(
        """() => {
          const button = document.createElement("button");
          button.dataset.press = "talk";
          document.getElementById("app").append(button);
          button.click();
          button.remove();
        }"""
    )


def test_whoever_comes_in_is_muted(club, opens):  # noqa: F811
    page = into_the_talk(club, opens)
    page.wait_for_timeout(200)
    assert page.evaluate("phone.asked") == [] and tracks(page) == []
    assert has(page, "talk") and not has(page, "stop_talking")
    assert page.locator(".bench li").first.get_attribute("aria-label") == "Your microphone is off"


@pytest.mark.parametrize("answer", ["yes", "wait"])
def test_a_microphone_that_is_open_when_a_talk_opens_is_closed(club, opens, answer):  # noqa: F811
    page = in_the_open_room(club, opens)
    page.evaluate("answer => (phone.answer = answer)", answer)
    talks(page)
    if answer == "yes":
        until(page, "call.published.length")
        assert tracks(page) == ["talk"] and is_open(page)
    else:  # the phone is still asking when the talk opens
        until(page, "phone.decide !== null")
    club.opens().tell_state()
    page.wait_for_selector(".talk")
    if answer == "wait":
        page.evaluate("phone.decide()")
        until(page, "phone.tracks.length")
        page.wait_for_timeout(100)
    assert not is_open(page)
    assert f"talk-{NUMBER}" not in tracks(page)
    assert has(page, "talk") and page.locator(".bench li").first.get_attribute("aria-label") == "Your microphone is off"


def test_talk_opens_it_in_the_tap_under_the_talks_own_name_and_mute_closes_it(club, opens):  # noqa: F811
    page = into_the_talk(club, opens)
    assert page.locator(".lit").count() == 0, "a microphone that is off never wears the light of one that is on"
    tap(page, "talk")
    until(page, "call.published.length")
    assert page.locator(".lit").count() == 1
    assert [one["tap"] for one in page.evaluate("phone.asked")] == [True]
    assert tracks(page) == [f"talk-{NUMBER}"]
    assert text(page, 'button[data-press="stop_talking"]') == "Mute"
    tap(page, "stop_talking")
    page.wait_for_selector('button[data-press="talk"]')
    assert not is_open(page)
    until(page, "call.unpublished.length === 1")


def test_the_same_talk_told_again_leaves_an_open_microphone_alone(club, opens):  # noqa: F811
    page = into_the_talk(club, opens)
    tap(page, "talk")
    until(page, "call.published.length")
    club.tell_state(people=a_club(3))
    page.wait_for_selector(".bench li:nth-child(3)")
    assert is_open(page)


def test_the_next_talk_closes_it_again(club, opens):  # noqa: F811
    page = into_the_talk(club, opens)
    tap(page, "talk")
    until(page, "call.published.length")
    club.opens(number=77).tell_state()
    page.wait_for_selector('button[data-press="talk"]')
    assert not is_open(page)


def test_sixty_quiet_seconds_close_it_and_it_is_said(club, opens):  # noqa: F811
    page = into_the_talk(club, opens)
    tap(page, "talk")
    until(page, "call.published.length")
    svaram(page, "quiet")
    page.wait_for_selector("text=The microphone was open for long, and has closed.")
    assert not is_open(page)
    tap(page, "talk")
    page.wait_for_selector('button[data-press="stop_talking"]')
    assert text(page, ".notice") == ""


def test_going_on_with_the_book_closes_it_and_takes_only_this_reader(club, opens):  # noqa: F811
    page = into_the_talk(club, opens)
    tap(page, "talk")
    until(page, "call.published.length")
    tap(page, "go_on")
    wait_for(page, lambda: club.said("go_on"))
    page.wait_for_selector(".words")
    assert not is_open(page)
    assert page.evaluate("book().paused") is False
    assert [message["t"] for message in club.heard if message["t"] not in ("hello", "pass", "at")] == ["join", "go_on"]


def test_who_has_not_begun_the_book_has_no_way_into_it(club, opens):  # noqa: F811
    club.be("en", "door", "Asha").people = a_club(2)
    page = opens()
    club.opens()
    tap(page, "come_in")
    page.wait_for_selector('.talk button[data-press="ask_svaram"]')
    assert not has(page, "go_on")


def test_a_phone_that_says_no_is_told_and_can_be_asked_again(club, opens):  # noqa: F811
    page = into_the_talk(club, opens)
    page.evaluate("phone.answer = 'no'")
    tap(page, "talk")
    page.wait_for_selector("text=The microphone is off")
    page.evaluate("phone.answer = 'yes'")
    tap(page, "mic_again" if has(page, "mic_again") else "talk")
    page.wait_for_selector('button[data-press="stop_talking"]')
    assert is_open(page) and page.get_by_text("The microphone is off").count() == 0


def test_a_page_opened_anew_in_the_middle_asks_for_one_tap_before_it_can_sound(club, opens):  # noqa: F811
    club.be("en", "room", "Asha", line=260).people = a_club(2)
    club.you["in_book"] = True
    club.opens()
    page = opens()
    tap(page, "hear_them")
    page.wait_for_selector('button[data-press="go_on"]')
    assert not has(page, "hear_them")
    assert page.evaluate("phone.asked") == []
