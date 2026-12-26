"""Every screen of the club's page and of the talk of those who read apart, in both languages, on a high phone, a low one and two small ones, in the light and in the
dark: nothing is cut off or covered, one language, and no word that is not one of the page's words."""

import pytest

from tests.page_club_screens import SCREENS
from tests.page_together_browser import browser, club, phone  # noqa: F401
from tests.test_page_together_walk_through import CODES, group, look

pytestmark = pytest.mark.browser

GROUPS = {
    "the_page": ("together", "together_and_cards", "no_day", "meeting_now", "finished", "no_connection", "long_names", "with_twelve"),
    "of_who_started_it": ("who_started_it", "no_day_who_started_it", "with_twelve_who_started_it", "alone_in_it", "apart_who_started_it", "apart_not_begun_who_started_it"),
    "behind_it": ("meera_cannot_get_in", "next_hour", "letter", "letter_not_copied"),
    "apart": ("apart", "apart_not_begun", "apart_finished", "apart_alone", "apart_alone_after_a_talk", "apart_alone_again", "apart_alone_not_begun"),
    "apart_together": ("apart_before_anybody_has_begun", "apart_after_a_talk", "apart_after_a_talk_not_begun", "apart_talked_enough"),
    "the_talk": ("apart_talk", "apart_talk_of_two", "apart_talk_of_twelve", "apart_talk_no_connection"),
    "the_talk_and_svaram": ("apart_talk_not_that_far", "apart_talk_fact", "apart_talk_asking", "apart_talk_no_svaram"),
}


def test_every_screen_is_in_a_group():
    assert sorted(name for names in GROUPS.values() for name in names) == sorted(SCREENS)


@CODES
@group(*GROUPS["the_page"])
def test_the_page(name, code, club, phone):  # noqa: F811
    look(name, code, club, phone, SCREENS)


@CODES
@group(*GROUPS["of_who_started_it"])
def test_of_who_started_it(name, code, club, phone):  # noqa: F811
    look(name, code, club, phone, SCREENS)


@CODES
@group(*GROUPS["behind_it"])
def test_behind_it(name, code, club, phone):  # noqa: F811
    look(name, code, club, phone, SCREENS)


@CODES
@group(*GROUPS["apart"])
def test_apart(name, code, club, phone):  # noqa: F811
    look(name, code, club, phone, SCREENS)


@CODES
@group(*GROUPS["apart_together"])
def test_apart_together(name, code, club, phone):  # noqa: F811
    look(name, code, club, phone, SCREENS)


@CODES
@group(*GROUPS["the_talk"])
def test_the_talk(name, code, club, phone):  # noqa: F811
    look(name, code, club, phone, SCREENS)


@CODES
@group(*GROUPS["the_talk_and_svaram"])
def test_the_talk_and_svaram(name, code, club, phone):  # noqa: F811
    look(name, code, club, phone, SCREENS)
