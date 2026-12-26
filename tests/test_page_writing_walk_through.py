"""Every screen on which a letter is written, in both languages, on a high phone and on low ones, in the light and in the dark, with the keyboard and without: the field, the sentence
and "Send" are in view, nothing is cut off or covered, and it is one language, without a number and without a word of how it works."""

import re

import pytest

from tests.page_browser import LOW, PHONE, SMALL, browser, opener  # noqa: F401
from tests.page_together_fits import FITS, everything
from tests.page_together_screens import LONG_NAME
from tests.page_writing_browser import YOU, WritingServer, keyboard
from tests.page_writing_screens import NAMES, SCREENS, SHORT, bring
from tests.test_words_letters import NOT_OF_LETTERS
from tests.test_words_together import NEVER

pytestmark = pytest.mark.browser
KANNADA, LATIN = re.compile("[\u0c80-\u0cff]"), re.compile("[A-Za-z]")
FIELD = """() => {
  const field = document.getElementById("letter").getBoundingClientRect(), wall = document.querySelector(".wall").getBoundingClientRect(), leaf = document.querySelector(".letter").getBoundingClientRect();
  const crown = document.querySelector(".crown .row").getBoundingClientRect(), said = document.querySelector(".read-by"), faults = [];
  if (field.height < 50) faults.push(`the field is low: ${field.height}`);
  if (leaf.top < crown.bottom || leaf.bottom > wall.top) faults.push("the leaf is covered");
  if (wall.bottom > visualViewport.height + 1) faults.push("the wall lies under the keyboard");
  if (said.scrollWidth > said.clientWidth + 1) faults.push("the sentence is cut");
  return faults;
}"""


@pytest.mark.parametrize("code", ["en", "kn"])
@pytest.mark.parametrize("name", SCREENS)
def test_a_screen_fits_every_phone_and_speaks_one_language(browser, tmp_path, name, code):  # noqa: F811
    club, opened = WritingServer(tmp_path), []
    try:
        page = bring(name, club, code, opener(browser, club, opened), size=PHONE)
        _speaks(page, code)
        has_keys = page.evaluate("innerHeight > visualViewport.height")
        for size, look in ((PHONE, "light"), (LOW, "dark"), (LOW, "light"), (SMALL, "dark")):
            page.emulate_media(color_scheme=look)
            page.set_viewport_size({"width": size[0], "height": size[1]})
            if has_keys:
                keyboard(page, 300 if size == PHONE else 270)
            page.wait_for_timeout(120)
            faults = page.evaluate(FIELD) + page.evaluate(FITS, has_keys)
            assert not faults, f"{size} {look} {faults}"
        assert [problem for context in opened for one in context.pages for problem in one.problems] == []
    finally:
        for context in opened:
            context.close()
        club.stop()


def _speaks(page, code):
    said = " ".join(piece for piece in everything(page) if SHORT[code][:20] not in piece)
    for name in (LONG_NAME, LONG_NAME[::-1], YOU, *NAMES):
        said = said.replace(name, "")
    assert {"en": KANNADA, "kn": LATIN}[code].search(said) is None, said
    assert not re.search(r"\d", said.replace("ಮೈಲಿಗಲ್ಲು 1", "")), said
    assert not set(re.findall(r"[\w\u0c80-\u0cff]+", said.casefold())) & set(f"{NEVER[code]} {NOT_OF_LETTERS}".split()), said
