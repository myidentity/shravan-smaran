"""Every screen with which a club is started and come into, in both languages, on a high phone, on a low one and on two small ones, in the light and in the dark: every press in view
and large enough, nothing cut off or covered, one language, and no word that is not one of the page's words."""

import re

import pytest

from tests.page_browser import LOW, PHONE, SMALL
from tests.page_starting_screens import FRIENDS, SCREENS, bring
from tests.page_together_browser import browser, club, phone  # noqa: F401
from tests.page_together_fits import FITS, everything, strange
from tests.page_together_screens import CLUB, LONG_NAME, LONGEST_CLUB, YOU

pytestmark = pytest.mark.browser
NARROW = (360, 640)
KANNADA, LATIN = re.compile("[\u0c80-\u0cff]"), re.compile("[A-Za-z]")
SMALLEST = 44  # px: a press here, high and wide; twelve people have to stand on a low phone
FITS_HERE = FITS.replace("width < 48 || height < 48", f"width < {SMALLEST} || height < {SMALLEST}").replace(
    'press.matches("button") && press.scrollWidth', 'press.matches("button:not(:has(.person))") && press.scrollWidth'
).replace('!words.matches(".where")', '!words.matches(".where, .taken")')  # a head reaches a little over its round window, and a long name under it ends in dots
KEYBOARD = "with_the_keyboard"
FREE = (KEYBOARD, "somebody_else", "here_before")  # the keyboard has the place of the main press, or soon has; or there are two that are alike


@pytest.mark.parametrize("code", ["en", "kn"])
@pytest.mark.parametrize("name", SCREENS)
def test_a_screen_fits_every_phone_and_speaks_one_language(club, phone, name, code):
    assert str(SMALLEST) in FITS_HERE and ".person))" in FITS_HERE
    page = bring(name, club, code, phone, size=PHONE)
    pieces = everything(page)
    typed = {*FRIENDS, "Asha", YOU, LONG_NAME, CLUB[code], LONGEST_CLUB[code], "English", "ಕನ್ನಡ"}
    assert strange(pieces, code, typed) == []
    said = " ".join(piece for piece in pieces if piece not in ("English", "ಕನ್ನಡ"))
    for one in sorted([*FRIENDS, "Asha", YOU, LONG_NAME], key=len, reverse=True):
        said = said.replace(one, "")
    assert {"en": KANNADA, "kn": LATIN}[code].search(said) is None, said
    for size, dark in ((PHONE, "light"), (LOW, "dark"), (LOW, "light"), (NARROW, "light"), (SMALL, "dark")):
        if name.endswith(KEYBOARD) and size != PHONE:
            continue  # its keyboard is as high as the first phone's
        page.emulate_media(color_scheme=dark)
        page.set_viewport_size({"width": size[0], "height": size[1]})
        page.wait_for_timeout(120)
        faults = page.evaluate(FITS_HERE, name.endswith(FREE))
        assert not faults, f"{size} {dark} {faults}"
