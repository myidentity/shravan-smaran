"""What somebody said, beside everything else that has something to say there: Svaram's words stay as they are; who Svaram is gives way; what is wrong now stands in its place for as long as it is so,
and what became of this reader's own question until it can have been read."""

import pytest

from tests.page_alone_browser import tap
from tests.page_browser import until
from tests.page_talk_across import CAPTION, NEXT, SHORT, TOLD, WHO, across, is_shown, line_on
from tests.page_talk_browser import browser, club, into_the_talk, opens, passes, svaram, text  # noqa: F401
from tests.page_talk_screens import a_fact, says
from tests.page_talk_server import ME
from tests.phone import words_in

pytestmark = pytest.mark.browser


@pytest.fixture
def page(club, opens):  # noqa: F811
    return into_the_talk(club, opens, many=3)


def test_what_svaram_said_last_stays_as_it_is(page):
    a_fact(page, "en")
    before = page.locator(".hung").evaluate("(one) => one.innerHTML")
    across(page, "en")
    assert is_shown(page) and page.locator(".hung").evaluate("(one) => one.innerHTML") == before
    says(page, "answer", ["It is a tree."], q=8)
    assert text(page, ".board h1") == "It is a tree." and line_on(page) == SHORT["en"][0], "and what Svaram says takes nothing of hers away"


def test_who_svaram_is_gives_way_to_it_and_comes_back(page):
    assert page.locator(WHO).count() == 1
    across(page, "en")
    assert is_shown(page) and page.locator(WHO).count() == 0
    page.evaluate("call.part('p-3')")
    page.wait_for_selector(WHO)


def _allow(page, club):  # noqa: F811
    page.evaluate("phone.answer = 'wait'")
    tap(page, "talk")


def _not_heard(page, club):  # noqa: F811
    tap(page, "ask_svaram")
    until(page, "call.told.length")
    svaram(page, "asked", person=ME)
    svaram(page, "nothing")


def _did_not_work(page, club):  # noqa: F811
    club.refused.add("go_on")
    tap(page, "go_on")


NOTICES = {
    "did_not_work": _did_not_work,
    "press_allow": _allow,
    "svaram_not_heard": _not_heard,
    "enough": lambda page, club: club.tell_state(enough=True),
    "svaram_not_today": lambda page, club: svaram(page, "cannot"),
}


@pytest.mark.parametrize("key", NOTICES)
def test_what_is_wrong_now_stands_in_its_place(page, club, key):  # noqa: F811
    across(page, "en")
    NOTICES[key](page, club)
    words = words_in("en")
    page.wait_for_selector(f"text={(words['together'].get(key) or words['alone'][key]).split('.')[0]}")
    assert not is_shown(page) and page.locator(".points").count() == 0
    if key != "enough":  # then the call is closed too, and nothing can come
        across(page, "en", NEXT)
        page.wait_for_timeout(50)
        assert not is_shown(page)


def test_no_connection_stands_in_its_place(club, opens):  # noqa: F811
    page = into_the_talk(club, opens, many=3, clock=True)
    across(page, "en")
    club.drop(stay_away=True)
    page.clock.run_for(26_000)
    page.wait_for_selector("text=Looking for the connection")
    assert not is_shown(page)
    across(page, "en", NEXT)
    page.wait_for_timeout(50)
    assert not is_shown(page)


def test_after_what_was_wrong_it_stands_there_again(page):
    _allow(page, None)
    page.wait_for_selector("text=Press “Allow”")
    across(page, "en")
    page.evaluate("phone.decide()")
    page.wait_for_selector(CAPTION)
    assert line_on(page) == SHORT["en"][0]


NOTES = {"nothing": "Svaram did not hear that. Say it again.", "failed": "Svaram could not answer that. Ask again."}


def _asked_in_vain(club, opens, end):  # noqa: F811
    """Her own question to Svaram has just come to nothing, and that is said to her."""
    page = into_the_talk(club, opens, many=3, clock=True)
    tap(page, "ask_svaram")
    until(page, "call.told.length")
    svaram(page, "asked", person=ME)
    svaram(page, end)
    page.wait_for_selector(f"text={NOTES[end]}")
    return page


@pytest.mark.parametrize("end", NOTES)
def test_what_became_of_her_own_question_can_be_read_before_a_line_takes_its_place(club, opens, end):  # noqa: F811
    page = _asked_in_vain(club, opens, end)
    page.clock.run_for(2_000)
    across(page, "en")
    page.clock.run_for(5_000)
    assert not is_shown(page) and text(page, ".notice") == NOTES[end]
    page.clock.run_for(1_500)
    assert line_on(page) == SHORT["en"][0] and page.locator(".notice").inner_text() == "", "a line that still stands is seen then"
    passes(page, 30)
    assert not is_shown(page) and page.locator(".notice").inner_text() == "", "it was read, and does not come back"


@pytest.mark.parametrize("end", NOTES)
def test_a_line_that_comes_later_takes_its_place_at_once_and_without_one_it_stays(club, opens, end):  # noqa: F811
    page = _asked_in_vain(club, opens, end)
    passes(page, 40)
    assert text(page, ".notice") == NOTES[end]
    across(page, "en")
    assert line_on(page) == SHORT["en"][0] and page.locator(".notice").inner_text() == ""


def test_what_became_of_the_next_question_has_its_own_time(club, opens):  # noqa: F811
    page = _asked_in_vain(club, opens, "nothing")
    page.clock.run_for(7_000)
    tap(page, "ask_svaram")
    until(page, "call.told.length > 1")
    svaram(page, "asked", person=ME)
    svaram(page, "nothing")
    across(page, "en")
    page.clock.run_for(6_000)
    assert not is_shown(page) and text(page, ".notice") == NOTES["nothing"]
    page.clock.run_for(2_500)
    assert is_shown(page)


LONG = words_in("en")["together"]["was_long"]


def _sixty_quiet_seconds(page, club):  # noqa: F811
    """She opened her microphone once, and listens."""
    tap(page, "talk")
    until(page, "call.published.length")
    svaram(page, "quiet")


def _the_longest_time(page, club):  # noqa: F811
    """Her microphone was open for an hour, and the phone's own clock has let the call go. Then somebody else presses something, and she is in it again."""
    page.evaluate("call.join('p-3', true)")
    tap(page, "talk")
    until(page, "call.published.length")
    for minutes in [5] * 11 + [6]:
        page.clock.fast_forward(minutes * 60_000)
        page.wait_for_timeout(300)
    until(page, "!call.room")
    club.tell_state(stirred=77)
    until(page, "call.room")
    page.evaluate("call.join('p-3'); call.join('svaram')")


@pytest.mark.parametrize("closes", [_sixty_quiet_seconds, _the_longest_time])
def test_that_her_microphone_has_closed_is_read_once_and_then_whoever_listens_sees_the_lines_again(club, opens, closes):  # noqa: F811
    page = into_the_talk(club, opens, many=3, clock=True)
    closes(page, club)
    page.wait_for_selector(f"text={LONG}")
    page.clock.run_for(2_000)
    across(page, "en")
    page.clock.run_for(4_000)
    assert not is_shown(page) and text(page, ".notice") == LONG
    page.clock.run_for(2_500)
    assert line_on(page) == SHORT["en"][0] and page.locator(".notice").inner_text() == ""
    passes(page, 30)
    assert not is_shown(page) and page.locator(".notice").inner_text() == "", "it does not come back"


@pytest.mark.parametrize("closes", [_sixty_quiet_seconds, _the_longest_time])
def test_a_line_that_comes_nine_seconds_after_her_microphone_closed_stands_there_at_once(club, opens, closes):  # noqa: F811
    page = into_the_talk(club, opens, many=3, clock=True)
    closes(page, club)
    page.wait_for_selector(f"text={LONG}")
    page.clock.run_for(9_000)
    assert text(page, ".notice") == LONG, "without a line it stays"
    across(page, "en")
    assert line_on(page) == SHORT["en"][0] and page.locator(".notice").inner_text() == ""


def test_a_note_over_the_field_she_types_in_stays_though_a_line_goes_that_nobody_saw(club, opens):  # noqa: F811
    page = _asked_in_vain(club, opens, "failed")
    page.evaluate("phone.answer = 'no'")
    tap(page, "talk")
    page.wait_for_selector(".talk textarea")
    assert text(page, ".notice") == NOTES["failed"]
    page.clock.run_for(9_000)
    across(page, "en")
    page.evaluate("call.part('p-3')")
    page.wait_for_timeout(50)
    assert text(page, ".notice") == NOTES["failed"]


def test_while_she_types_to_svaram_the_field_has_the_room(page):
    page.evaluate("phone.answer = 'no'")
    tap(page, "ask_svaram")
    page.wait_for_selector(".talk textarea")
    across(page, "en")
    page.wait_for_timeout(50)
    assert not is_shown(page) and "just this too" in text(page, TOLD), "it is read out all the same"
    tap(page, "back_to_talk")
    page.wait_for_selector(CAPTION)
