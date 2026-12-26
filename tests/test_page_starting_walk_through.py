"""Every screen with which a club is started and come into, in both languages, on a high phone, on a low one and on two small ones, in the light and in the dark: every press in view
and large enough, nothing cut off or covered, one language, and no word that is not one of the page's words."""

import re

import pytest

from tests.page_browser import LOW, PHONE, SMALL, browser, opener  # noqa: F401
from tests.page_starting_browser import STARTED
from tests.page_starting_screens import FRIENDS, SCREENS, bring, path_of, server_for
from tests.page_together_fits import FITS, everything, strange
from tests.page_together_screens import CLUB, LONG_NAME, LONGEST_CLUB, YOU

pytestmark = pytest.mark.browser
NARROW = (360, 640)
KANNADA, LATIN = re.compile("[\u0c80-\u0cff]"), re.compile("[A-Za-z]")
SMALLEST = 44  # px: a press here, high and wide; twelve people have to stand on a low phone
FITS_HERE = FITS.replace("width < 48 || height < 48", f"width < {SMALLEST} || height < {SMALLEST}").replace(
    'press.matches("button") && press.innerText', 'press.matches("button:not(:has(.person))") && press.innerText'
).replace('!words.matches(".where")', '!words.matches(".where, .taken")')  # a head reaches a little over its round window, and a long name under it ends in dots
NO_FACE = """() => [...document.querySelectorAll(".face, button.its-figure")].filter((one) => !one.closest("[hidden]")).filter((one) => {
  const { width, height } = one.querySelector(".person").getBoundingClientRect();
  return one.getBoundingClientRect().width < 30 || width < 30 || height < 30;
}).map((one) => one.outerHTML.slice(0, 80))"""
KEYBOARD = "with_the_keyboard"
FREE = (KEYBOARD, "somebody_else", "here_before")  # the keyboard has the place of the main press, or soon has; or there are two that are alike


@pytest.mark.parametrize("code", ["en", "kn"])
@pytest.mark.parametrize("name", SCREENS)
def test_a_screen_fits_every_phone_and_speaks_one_language(browser, tmp_path, name, code):  # noqa: F811
    club, opened = server_for(name)(tmp_path), []
    try:
        fits(name, club, code, opener(browser, club, opened, path=path_of(name)))
        assert [problem for context in opened for page in context.pages for problem in page.problems] == []
    finally:
        for context in opened:
            context.close()
        club.stop()


def fits(name, club, code, phone):
    assert str(SMALLEST) in FITS_HERE and ".person))" in FITS_HERE
    page = bring(name, club, code, phone, size=PHONE)
    pieces = everything(page)
    typed = {*FRIENDS, "Asha", YOU, LONG_NAME, CLUB[code], LONGEST_CLUB[code], "English", "ಕನ್ನಡ", club.address, f"/c/{STARTED}"}
    assert strange(pieces, code, typed) == []
    said = " ".join(piece for piece in pieces if piece not in ("English", "ಕನ್ನಡ"))
    for one in sorted([*FRIENDS, "Asha", YOU, LONG_NAME, club.address, f"/c/{STARTED}"], key=len, reverse=True):
        said = said.replace(one, "")
    assert {"en": KANNADA, "kn": LATIN}[code].search(said) is None, said
    for size, dark in ((PHONE, "light"), (LOW, "dark"), (LOW, "light"), (NARROW, "light"), (SMALL, "dark")):
        if name.endswith(KEYBOARD) and size != PHONE:
            continue  # its keyboard is as high as the first phone's
        page.emulate_media(color_scheme=dark)
        page.set_viewport_size({"width": size[0], "height": size[1]})
        page.wait_for_timeout(120)
        assert page.evaluate(NO_FACE) == [], "a figure is to be seen in every round window, and on every press for another one"
        faults = page.evaluate(FITS_HERE, name.endswith(FREE))
        assert not faults, f"{size} {dark} {faults}"
