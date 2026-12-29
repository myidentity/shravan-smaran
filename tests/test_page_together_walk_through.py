"""Every screen of a club's evening, with one, two, four and twelve people, long names and guests, in every language, on a high phone, on a low one and on
two small ones, in the light and in the dark: nothing is cut off or covered, one language, and no word that is not one of the page's words. Where the book
is read, the screen is its sheet of paper, and has a ruler of its own."""

import re

import pytest

from tests.page_alone_screens import AHEAD, ALOUD, ALOUD_ANSWER, HELD, TEXTS
from tests.page_browser import LOW, PHONE, SMALL
from tests.page_hindi import LANGUAGES, OWN_NAMES, foreign
from tests.page_ink import cut_signs
from tests.page_server import PLAIN
from tests.page_texts import LONG_LINE
from tests.page_together_browser import NAMES, browser, club, phone  # noqa: F401
from tests.page_together_fits import FITS, everything, strange
from tests.page_together_paper import SIZES, is_paper, on_paper, with_a_press_changed
from tests.page_together_presses import OF_A_QUESTION, ON_THE_PANEL, presses_of, words_on
from tests.page_together_screens import CLUB, LONG_NAME, LONGEST_CLUB, SCREENS, YOU, bring

pytestmark = pytest.mark.browser
NARROW = (360, 640)
KANNADA, LATIN = re.compile("[\u0c80-\u0cff]"), re.compile("[A-Za-z]")
CODES = pytest.mark.parametrize("code", LANGUAGES)
FREE = ("door_typing",)  # the keyboard has the place of the main press


def typed_in(code):
    """What people typed, and the book's and Svaram's own sentences."""
    said = [ALOUD[code], ALOUD_ANSWER[code], AHEAD[code], HELD[code], *TEXTS[code], LONG_LINE[code]]
    return {*NAMES, YOU, LONG_NAME, CLUB[code], LONGEST_CLUB[code], *OWN_NAMES, PLAIN[code], *said, *(f"“{one}”" for one in said)}


def look(name, code, club, phone, screens=SCREENS):
    page = bring(name, club, code, phone, screens, size=PHONE)
    address = page.locator(".to-copy i").all_inner_texts()  # of the club, in the invitation
    pieces, typed = [piece for piece in everything(page) if piece not in address], typed_in(code)
    assert strange(pieces, code, typed) == []
    names = sorted([*NAMES, YOU, LONG_NAME, *LONG_NAME.split(), "Allow"], key=len, reverse=True)
    assert foreign(" ".join(pieces), code, *names) == [], pieces
    assert page.evaluate("document.documentElement.lang") == code
    if is_paper(page, name):
        return on_every_phone(page, name, code)
    for size, dark in ((PHONE, "light"), (PHONE, "dark"), (LOW, "dark"), (LOW, "light"), (NARROW, "light"), (SMALL, "dark")):
        if name == "door_typing" and size != PHONE:
            continue  # its keyboard is as high as the first phone's
        page.emulate_media(color_scheme=dark)
        page.set_viewport_size({"width": size[0], "height": size[1]})
        page.wait_for_timeout(120)
        assert page.evaluate(FITS, name in FREE) == [], (size, dark)
        assert code != "hi" or cut_signs(page) == [], size


def on_every_phone(page, name, code):
    """A screen of the book, on its sheet."""
    pieces = everything(page)
    assert [one for one in words_on(name, code) if one not in pieces] == []
    assert name.startswith(("asking", *OF_A_QUESTION)) or {CLUB[code], LONGEST_CLUB[code]} & set(pieces), "the club's name"
    for size in SIZES:
        page.set_viewport_size({"width": size[0], "height": size[1]})
        page.wait_for_timeout(120)
        assert on_paper(page, name, code) == [], size
        assert code != "hi" or cut_signs(page) == [], size


def group(*names):
    return pytest.mark.parametrize("name", names)


# Each group is a test of its own, so that none takes long.
GROUPS = {
    "the_way_in": ("door", "door_nobody_here", "door_with_a_name", "door_typing", "door_long_names", "door_of_guests"),
    "the_way_in_again": ("door_of_the_inviter", "door_that_does_not_open", "club_is_full", "no_such_club"),
    "who_is_here": ("here_alone", "here_two", "here_three", "here_four", "here_five", "here_eight", "here_twelve"),
    "who_speaks": ("here_four_who_talk", "here_twelve_who_talk", "here_long_names_and_guests", "here_when_asked", "here_phone_asks", "here_no_microphone"),
    "who_is_here_later": ("here_in_the_middle_of_the_book", "here_after_a_talk", "here_talked_enough", "here_no_connection"),
    "the_count": ("counting_alone", "counting_two", "counting_four", "counting_twelve"),
    "the_book": ("book_alone", "book_two", "book_four", "book_five", "book_twelve", "book_long_names_and_guests"),
    "the_book_and_what_happens": ("book_at_a_long_line", "book_nobody_to_talk_with", "book_talked_enough", "book_held_back", "book_no_connection"),
    "the_book_and_an_invitation": ("book_with_an_invitation", "book_at_a_long_line_with_an_invitation", "stopped_with_an_invitation"),
    "stopped": ("stopped_alone", "stopped_with_friends", "stopped_with_eleven", "stopped_at_a_long_line", "stopped_talked_enough"),
    "a_question": ("asking", "asking_not_heard", "asking_does_not_work", "asking_phone_asks", "asking_no_microphone"),
    "an_answer": ("thinking", "answered", "not_yet"),
    "the_nights_end": ("the_end_alone", "the_end_with_one", "the_end_with_friends", "the_end_talked_enough"),
    "the_nights_end_and_cards": ("the_end_alone_and_cards", "the_end_with_friends_and_cards", "the_end_talked_enough_and_cards"),
}


def test_every_screen_is_in_a_group():
    assert sorted(name for names in GROUPS.values() for name in names) == sorted(SCREENS)


def test_every_screen_of_the_book_has_its_presses_on_the_list():
    of_the_book = ("book_", "stopped_", "asking", "thinking", "answered", "not_yet", "the_end")
    assert sorted(ON_THE_PANEL) == sorted(name for name in SCREENS if name.startswith(of_the_book))


RULED = ("book_four", "book_nobody_to_talk_with", "book_held_back", "book_with_an_invitation", "stopped_with_friends", "asking_does_not_work",
         "asking_no_microphone", "the_end_with_friends_and_cards")  # fmt: skip


@group(*RULED)
def test_the_ruler_sees_every_press_that_is_gone_and_every_one_of_43_px(name, club, phone):
    page = bring(name, club, "en", phone)
    assert on_paper(page, name, "en") == []
    for press, _ in presses_of(name, "en"):
        assert any("the presses are" in fault for fault in with_a_press_changed(page, name, "en", press, "display: none")), press
        for how in ("height: 43px; min-height: 0", "width: 43px; min-width: 0; flex: none; padding: 0"):
            assert any(fault.startswith(f"{press} is small") for fault in with_a_press_changed(page, name, "en", press, how)), (press, how)


@CODES
@group(*GROUPS["the_way_in"])
def test_the_way_in(name, code, club, phone):
    look(name, code, club, phone)


@CODES
@group(*GROUPS["the_way_in_again"])
def test_the_way_in_again(name, code, club, phone):
    look(name, code, club, phone)


@CODES
@group(*GROUPS["who_is_here"])
def test_who_is_here(name, code, club, phone):
    look(name, code, club, phone)


@CODES
@group(*GROUPS["who_speaks"])
def test_who_speaks(name, code, club, phone):
    look(name, code, club, phone)


@CODES
@group(*GROUPS["who_is_here_later"])
def test_who_is_here_later(name, code, club, phone):
    look(name, code, club, phone)


@CODES
@group(*GROUPS["the_count"])
def test_the_count(name, code, club, phone):
    look(name, code, club, phone)


@CODES
@group(*GROUPS["the_book"])
def test_the_book(name, code, club, phone):
    look(name, code, club, phone)


@CODES
@group(*GROUPS["the_book_and_what_happens"])
def test_the_book_and_what_happens(name, code, club, phone):
    look(name, code, club, phone)


@CODES
@group(*GROUPS["the_book_and_an_invitation"])
def test_the_book_and_an_invitation(name, code, club, phone):
    look(name, code, club, phone)


@CODES
@group(*GROUPS["stopped"])
def test_stopped(name, code, club, phone):
    look(name, code, club, phone)


@CODES
@group(*GROUPS["a_question"])
def test_a_question(name, code, club, phone):
    look(name, code, club, phone)


@CODES
@group(*GROUPS["an_answer"])
def test_an_answer(name, code, club, phone):
    look(name, code, club, phone)


@CODES
@group(*GROUPS["the_nights_end"])
def test_the_nights_end(name, code, club, phone):
    look(name, code, club, phone)


@CODES
@group(*GROUPS["the_nights_end_and_cards"])
def test_the_nights_end_and_cards(name, code, club, phone):
    look(name, code, club, phone)
