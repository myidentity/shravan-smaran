"""Every screen of somebody who reads alone, in both languages: one language, none of the words that are for others, everything on
the screen, every press large enough; and every word the page asks for is there."""

import re

import pytest

from tests.page_alone_browser import alone, browser, everything, opens  # noqa: F401
from tests.page_alone_screens import SCREENS, TYPED, bring
from tests.page_browser import LOW, PHONE
from tests.page_server import PAGE
from tests.phone import words_in

KANNADA, LATIN = re.compile("[\u0c80-\u0cff]"), re.compile("[A-Za-z]")
NOT_FOR_HER = r"lines?|rooms?|links?|pass|passed|clubs?|wait|waiting|tonight|hours?|invited?|prices?|rupees?|consent|agree"
NOT_FOR_HER_KN = "ಸಾಲು|ಕ್ಲಬ್|ಕಾಯ|ಲಿಂಕ್|ಗಂಟೆ|ರೂಪಾಯಿ|ಒಪ್ಪಿಗೆ|ಬೇರೆಯವರು|ಕರೆದಿದ್ದಾರೆ"

FITS = """() => {
  const faults = [], wide = innerWidth, high = innerHeight;
  if (document.documentElement.scrollWidth > wide) faults.push("wider than the phone");
  for (const press of document.querySelectorAll("button, textarea")) {
    if (press.closest(".page")) continue;
    const { left, right, top, bottom, width, height } = press.getBoundingClientRect(), name = press.dataset.press ?? "field";
    if (width < 48 || height < 48) faults.push(`${name} is small: ${width} x ${height}`);
    if (left < 6 || right > wide - 6 || top < 0 || bottom > high) faults.push(`${name} is cut off`);
    if (press.scrollWidth > press.clientWidth + 1) faults.push(`${name} is too narrow for its word`);
  }
  const wall = document.querySelector(".wall").getBoundingClientRect();
  if (wall.bottom > high + 1) faults.push("the wall hangs out");
  const edge = document.querySelector(".crown .edge").getBoundingClientRect().bottom;
  for (const p of document.querySelectorAll(".field p, .field h1, .field .book")) {
    const { top, bottom } = p.getBoundingClientRect();
    if (top < edge - 8 || bottom > wall.top) faults.push(`out of its field: ${p.innerText}`);
  }
  return faults;
}"""


def test_every_word_the_page_asks_for_is_there_in_both_languages():
    asked = set()
    for file in (PAGE / "js" / "alone").rglob("*.js"):
        text = file.read_text(encoding="utf-8")
        asked |= set(re.findall(r'(?:say|means|whole)\((?:say, )?"([\w.]+)"', text))
        asked |= set(re.findall(r'"((?:over|one|come|did|no|read|type|ask|not|searching)_[\w]+)"', text)) - {"read_far"}
    assert len(asked) > 40
    for language in ("en", "kn"):
        words = words_in(language)["alone"]
        missing = {key for key in asked if (words["label"].get(key[6:]) if key.startswith("label.") else words.get(key)) is None}
        assert missing == set(), language


@pytest.mark.browser
@pytest.mark.parametrize("name", SCREENS)
@pytest.mark.parametrize("code", ["en", "kn"])
def test_one_language_no_word_for_others_and_everything_on_the_screen(name, code, alone, opens):
    page = bring(name, alone, code, opens, size=PHONE)
    said = everything(page).replace(TYPED[code], "").replace("English", "").replace("ಕನ್ನಡ", "").replace("Allow", "")
    assert {"en": KANNADA, "kn": LATIN}[code].search(said) is None, said
    assert not re.search(rf"\b({NOT_FOR_HER})\b", said, re.IGNORECASE), said
    assert not re.search(NOT_FOR_HER_KN, said), said
    assert page.evaluate("document.documentElement.lang") == code
    assert page.evaluate(FITS) == []
    if name not in ("typing",):
        page.set_viewport_size({"width": LOW[0], "height": LOW[1]})
        page.wait_for_timeout(150)
        assert page.evaluate(FITS) == []
