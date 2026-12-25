"""Who is in the talk: who speaks, whom Svaram hears, who is still with the book; two people and twelve."""

import pytest

from tests.page_browser import until
from tests.page_talk_browser import browser, club, into_the_talk, opens, svaram, text  # noqa: F401
from tests.page_talk_screens import a_fact
from tests.page_talk_server import ME, a_club

pytestmark = pytest.mark.browser


def labels(page, where=".bench li, .faces li"):
    return page.evaluate("where => [...document.querySelectorAll(where)].map((one) => one.getAttribute('aria-label'))", where)


def test_who_has_a_microphone_open_and_who_speaks_is_read_from_the_call(club, opens):  # noqa: F811
    page = into_the_talk(club, opens, many=3)
    assert labels(page) == ["Your microphone is off", "Rajesh, microphone off", "Meera, microphone off"]
    page.evaluate("call.join('p-3', true)")
    assert labels(page)[2] == "Meera, microphone on"
    page.evaluate("call.speak('p-3')")
    assert labels(page)[2] == "Meera is speaking"
    assert page.locator(".speaking").count() == 1 and text(page, ".speaking") == "Meera"


def test_whom_svaram_hears_has_a_lamp_over_them(club, opens):  # noqa: F811
    page = into_the_talk(club, opens, many=3)
    page.evaluate("call.join('p-3', true)")
    svaram(page, "hears", people=[3])
    assert labels(page, ".hears") == ["Svaram hears Meera"]
    svaram(page, "hears", people=[])
    page.wait_for_selector(".hears", state="detached")


def test_who_is_still_with_the_book_is_seen_and_who_has_only_stopped_it_is_not_said_to_listen(club, opens):  # noqa: F811
    page = into_the_talk(club, opens, many=4, away=2)
    club.people = [*club.people[:-1], {**club.people[-1], "place": "paused"}]
    club.tell_state()
    until(page, "document.querySelectorAll('.away').length === 2 && document.querySelectorAll('.away > span').length === 1")
    assert labels(page)[2:] == ["Meera, still listening", "Nikhil"]


def test_somebody_in_the_call_whom_nobody_has_named_is_seen_as_a_guest(club, opens):  # noqa: F811
    page = into_the_talk(club, opens)
    page.evaluate("call.join('p-9')")
    page.wait_for_selector(".bench li:nth-child(3)")
    assert labels(page)[2] == "Guest, microphone off"


@pytest.mark.parametrize(("away", "named"), [(0, 12), (1, 12), (5, 12), (9, 3)])
def test_all_twelve_are_there(club, opens, away, named):  # noqa: F811
    page = into_the_talk(club, opens, many=12, away=away)
    assert len(set(labels(page))) == 12
    assert page.locator(".its-name").count() == named


def test_while_a_board_hangs_the_front_row_is_you_who_asks_and_who_spoke_last(club, opens):  # noqa: F811
    page = into_the_talk(club, opens, many=12, away=5)
    page.evaluate("[1, 4, 5].forEach((id) => call.join(`p-${id}`, true)); call.speak('p-1'); call.speak('p-4'); call.speak('p-5')")
    a_fact(page, "en")
    svaram(page, "asked", person=6)
    page.wait_for_selector("text=Ramesh asks Svaram")
    assert page.locator(".bench .its-name").all_inner_texts() == ["You", "Nikhil", "Kavya", "Ramesh"]
    assert len(labels(page, ".faces li")) == 8


def test_a_name_that_looks_like_a_tag_stands_there_as_letters(club, opens):  # noqa: F811
    club.people = a_club(2)
    page = into_the_talk(club, opens)
    club.tell_state(people=[{**club.people[0], "name": "<b id=x>Bo</b>"}], name="<i id=y>Club</i>")
    page.wait_for_selector("text=<b id=x>Bo</b>")
    assert page.locator("#x, #y").count() == 0


def test_your_own_seat_shows_your_own_figure_and_you_are_never_there_twice(club, opens):  # noqa: F811
    page = into_the_talk(club, opens, many=3)
    page.evaluate("id => call.join(`p-${id}`)", ME)  # this reader's older page is still in the call
    page.wait_for_timeout(100)
    assert len(labels(page)) == 3
