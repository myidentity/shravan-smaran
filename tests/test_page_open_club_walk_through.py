"""Every screen of a club that anybody may find, and of taking somebody out, in every language, on a high phone, a low one and two small ones, in the light and in the dark: every press in view and
large enough, nothing cut off or covered, one language, no word that is not one of the page's, and none that the app never says."""

import re

import pytest

from tests.page_browser import LOW, PHONE, SMALL, browser, opener  # noqa: F401
from tests.page_hindi import LANGUAGES, OWN_NAMES, foreign
from tests.page_open_club_screens import ABOUT, LONGEST_ABOUT, OURS, SCREENS, bring, path_of, server_for
from tests.page_starting_browser import STARTED
from tests.page_starting_screens import FRIENDS
from tests.page_together_browser import NAMES
from tests.page_together_fits import everything, strange
from tests.page_together_screens import CLUB, LONG_NAME, LONGEST_CLUB, YOU
from tests.test_page_starting_walk_through import FITS_HERE, KEYBOARD, NARROW, NO_FACE

pytestmark = pytest.mark.browser
FREE = (KEYBOARD,)
# A board that was taken down leans on the wall, and its lower edge is behind it: its words are not.
STANDS = FITS_HERE.replace("if (box(p).bottom >", 'if (box(p.matches(".is-down .plank") ? p.querySelector("b") : p).bottom >')
NEVER = re.compile(
    r"\b(?:public|private|members?|strangers?|moderators?|reports?|block(?:ed)?|librar\w*|search\w*|AI|links?|address(?:es)?|soon|nights?|he|she|his|her|hers|him|price|consent)\b"
    r"|ಸಾರ್ವಜನಿಕ|ಖಾಸಗಿ|ಸದಸ್ಯ|ಅಪರಿಚಿತ|ಗ್ರಂಥಾಲಯ|ಲೈಬ್ರರಿ|ಲಿಂಕ್|ವಿಳಾಸ|ಶೀಘ್ರ|ಅವನ|ಅವಳ|ಇವನ|ಇವಳ"
    r"|सार्वजनिक|निजी|सदस्य|अजनबी|लाइब्रेरी|पुस्तकालय|लिंक|पता |जल्द|सहमति|क़ीमत", re.IGNORECASE)  # fmt: skip
HIDDEN = """() => {
  const wall = document.querySelector(".wall").getBoundingClientRect().top;
  return [...document.querySelectorAll("button.plank b, .hang-letters .its-name")].filter((one) => one.getBoundingClientRect().bottom > wall).map((one) => `behind the wall: ${one.innerText}`);
}"""
CUT = """() => [...document.querySelectorAll("textarea")].filter((one) => one.scrollHeight > one.clientHeight + 2).map((one) => `${one.id}: ${one.scrollHeight} in ${one.clientHeight}`)"""


@pytest.mark.parametrize("code", LANGUAGES)
@pytest.mark.parametrize("name", SCREENS)
def test_a_screen_fits_every_phone_and_speaks_one_language(browser, tmp_path, name, code):  # noqa: F811
    club, opened = server_for(name)(tmp_path), []
    try:
        _fits(name, club, code, opener(browser, club, opened, path=path_of(name)))
        assert [problem for context in opened for page in context.pages for problem in page.problems] == []
    finally:
        for context in opened:
            context.close()
        club.stop()


def test_the_ruler_was_told_of_the_board():
    assert STANDS != FITS_HERE


def _typed(club, code):
    return {*FRIENDS, *NAMES, "Asha", YOU, LONG_NAME, CLUB[code], LONGEST_CLUB[code], ABOUT[code], LONGEST_ABOUT[code], *OURS[code], *OWN_NAMES, club.address, f"/c/{STARTED}"}


def _fits(name, club, code, phone):
    page = bring(name, club, code, phone, size=PHONE)
    pieces, typed = everything(page), _typed(club, code)
    assert strange(pieces, code, typed) == []
    said = " ".join(piece for piece in pieces if piece not in typed)
    for one in sorted([*FRIENDS, *NAMES, "Asha", YOU, LONG_NAME, *LONG_NAME.split()], key=len, reverse=True):
        said = said.replace(one, "")
    assert foreign(said, code) == [], said
    assert NEVER.search(said) is None, said
    for size, dark in ((PHONE, "light"), (PHONE, "dark"), (LOW, "dark"), (LOW, "light"), (NARROW, "light"), (SMALL, "dark")):
        if name.endswith(KEYBOARD) and size != PHONE:
            continue  # its keyboard is as high as the first phone's
        page.emulate_media(color_scheme=dark)
        page.set_viewport_size({"width": size[0], "height": size[1]})
        page.wait_for_timeout(120)
        faults = page.evaluate(STANDS, name.endswith(FREE)) + page.evaluate(CUT) + page.evaluate(HIDDEN) + page.evaluate(NO_FACE)
        assert not faults, f"{size} {dark} {faults}"
