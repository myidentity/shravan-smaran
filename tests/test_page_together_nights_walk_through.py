"""Every screen of a club that has come to Night Two, in every language, on a high phone, a low one and two small ones: nothing is cut off or covered, one language, no word that is
not one of the page's, and none that belongs on no screen."""

import re

import pytest

from tests.made_night import CALLED
from tests.page_browser import LOW, PHONE, SMALL
from tests.page_hindi import LANGUAGES, foreign
from tests.page_ink import cut_signs
from tests.page_server import PLAIN_IN_TWO
from tests.page_together_browser import NAMES, browser, club, phone  # noqa: F401
from tests.page_together_fits import FITS, everything, strange
from tests.page_together_night_screens import SCREENS
from tests.page_together_paper import SIZES, on_paper
from tests.page_together_screens import YOU, bring
from tests.test_page_together_walk_through import NARROW, typed_in

pytestmark = pytest.mark.browser
CODES = pytest.mark.parametrize("code", LANGUAGES)
NIGHTS = {"en": ("Milestone One", "Milestone Two"), "kn": ("ಮೈಲಿಗಲ್ಲು 1", "ಮೈಲಿಗಲ್ಲು 2"), "hi": ("पड़ाव एक", "पड़ाव दो")}
NEVER = {"en": r"\b(?:chapter|part|episode|level|unlock\w*|locked|progress|streak|consent|Milestone Three)\b", "kn": "ಅಧ್ಯಾಯ|ಭಾಗ|ಹಂತ|ಒಪ್ಪಿಗೆ|ಮೈಲಿಗಲ್ಲು 3", "hi": "अध्याय|भाग|हिस्सा|कड़ी|सहमति|पड़ाव तीन"}
GROUPS = {
    "the_room_in_two": ("next_two", "next_alone", "next_four", "next_eight", "next_twelve", "next_twelve_talked_enough"),
    "the_room_in_two_later": ("next_in_the_middle", "next_no_connection"),
    "the_room_in_one_for_somebody": ("waits_two", "waits_four", "waits_eight", "waits_nine", "waits_twelve", "waits_two_and_who_is_new"),
    "and_something_beside_it": ("waits_four_after_a_talk", "waits_twelve_after_a_talk", "waits_twelve_talked_enough", "waits_twelve_does_not_work"),
    "the_count": ("next_counting_two", "next_counting_twelve", "waits_counting_two", "waits_counting_twelve"),
}
AS = {  # a screen of the book, and the one of `page_together_presses.py` whose presses and sign it has
    "book_in_two": "book_four", "book_in_two_alone": "book_alone", "stopped_in_two": "stopped_with_friends", "book_in_two_with_an_invitation": "book_with_an_invitation",
    "book_in_one_beside_two": "book_four", "the_end_of_two": "the_end_with_friends_and_cards", "the_end_of_two_alone": "the_end_alone",
}  # fmt: skip


def test_every_screen_is_looked_at():
    assert sorted([*AS, *(name for names in GROUPS.values() for name in names)]) == sorted(SCREENS)


def is_in_one_language(page, code):
    pieces = everything(page)
    one, two = NIGHTS[code]
    typed = typed_in(code) | {PLAIN_IN_TWO[code], CALLED[code], f"{two} · {CALLED[code]}", one, two}
    assert strange(pieces, code, typed) == []
    said = " ".join(pieces)
    assert foreign(said, code, *sorted([*NAMES, YOU], key=len, reverse=True)) == [], said
    assert re.findall(NEVER[code], said, re.IGNORECASE) == []


def look(name, code, club, phone):  # noqa: F811
    page = bring(name, club, code, phone, SCREENS, size=PHONE)
    is_in_one_language(page, code)
    for size, dark in ((PHONE, "light"), (LOW, "dark"), (LOW, "light"), (NARROW, "light"), (SMALL, "dark")):
        page.emulate_media(color_scheme=dark)
        page.set_viewport_size({"width": size[0], "height": size[1]})
        page.wait_for_timeout(120)
        assert page.evaluate(FITS, False) == [], (size, dark)
        assert code != "hi" or cut_signs(page) == [], size


@CODES
@pytest.mark.parametrize("name", [*GROUPS["the_room_in_two"], *GROUPS["the_room_in_two_later"]])
def test_the_room_in_night_two(name, code, club, phone):  # noqa: F811
    look(name, code, club, phone)


@CODES
@pytest.mark.parametrize("name", [*GROUPS["the_room_in_one_for_somebody"], *GROUPS["and_something_beside_it"]])
def test_the_room_in_night_one_for_somebodys_sake(name, code, club, phone):  # noqa: F811
    look(name, code, club, phone)


@CODES
@pytest.mark.parametrize("name", GROUPS["the_count"])
def test_the_count(name, code, club, phone):  # noqa: F811
    look(name, code, club, phone)


@CODES
@pytest.mark.parametrize("name", AS)
def test_the_book_and_its_end(name, code, club, phone):  # noqa: F811
    page = bring(name, club, code, phone, SCREENS)
    is_in_one_language(page, code)
    for size in SIZES:
        page.set_viewport_size({"width": size[0], "height": size[1]})
        page.wait_for_timeout(120)
        assert on_paper(page, AS[name], code) == [], size
        assert code != "hi" or cut_signs(page) == [], size
