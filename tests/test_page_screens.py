"""Every screen in both languages on a phone: one language, and the main button on its pixel."""

import re

import pytest

from tests.page_browser import PHONE, browser, club, phone, words  # noqa: F401
from tests.page_screens import SCREENS, bring

pytestmark = pytest.mark.browser

TYPED = ("Rajesh", "Amma", "Nikhil", "Meera", "Ravi", "Our family book club", "Allow")
KANNADA, LATIN = re.compile("[\u0c80-\u0cff]"), re.compile("[A-Za-z]")
ALL = [(name, code) for name in SCREENS for code in ("en", "kn")]

MAIN = {"which_language": None, "club_is_full": None, "talked_enough": None, "phone_asks": None, "held_back": 698}
ON_THE_BOOK = ("reading", "paused", "asks", "nothing", "thinking", "no_answer", "answer", "asking")

def main_button(name):
    return MAIN.get(name, 750 if name.startswith(ON_THE_BOOK) or name.startswith("she_") else 748)


@pytest.mark.parametrize(("name", "code"), ALL)
def test_one_language_and_the_main_button_on_its_pixel(name, code, club, phone):
    page = bring(name, club, code, phone, size=PHONE)
    said = words(page)
    for typed in TYPED:
        said = said.replace(typed, "")
    said = re.sub(r"\b[RANM]\b", "", said)  # the first letter of a typed name, in its circle
    if name == "which_language":
        said = said.replace("ಕನ್ನಡ", "").replace("English", "")
    foreign = {"en": KANNADA, "kn": LATIN}[code].search(said)
    assert foreign is None, said
    assert page.evaluate("document.documentElement.lang") == code
    top = page.evaluate("document.querySelector('button.go')?.getBoundingClientRect().top ?? null")
    assert top == main_button(name)
