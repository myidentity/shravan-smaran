"""The ends of a milestone and the first screen after it, with everything on them that can be, on every size of phone and in every language: nothing is cut off, covered or runs out, every press is large enough."""

import pytest

from tests.page_alone_browser import alone, browser, opens  # noqa: F401
from tests.page_alone_paper import ON_PAPER
from tests.page_goes_on_screens import BY, HOMES, bring
from tests.test_page_alone_walk_through import KEYBOARD
from tests.test_page_back_fits import RULER, SIZES

pytestmark = pytest.mark.browser
CODES = pytest.mark.parametrize("code", ["en", "kn", "hi"])
SENTENCE = """() => { const one = document.querySelector(".of-the-rest, .answer[data-key=here]"); if (!one) return [];
  const { top, bottom, left, right } = one.getBoundingClientRect(), wall = document.querySelector(".wall").getBoundingClientRect(), seen = document.elementFromPoint((left + right) / 2, (top + bottom) / 2);
  const faults = one.closest(".wall") ? (top < wall.top || bottom > innerHeight ? ["the sentence is out of the wall"] : []) : bottom > wall.top ? ["the sentence is behind the wall"] : [];
  return one.contains(seen) || seen?.contains(one) ? faults : [...faults, "something lies over the sentence"]; }"""


def _faults(page, ruler):
    found = {}
    for wide, high in SIZES:
        page.set_viewport_size({"width": wide, "height": high})
        page.evaluate(KEYBOARD)
        page.wait_for_timeout(200)
        found[wide, high] = [*page.evaluate(ruler), *page.evaluate(SENTENCE)]
    return {size: faults for size, faults in found.items() if faults}


@CODES
@pytest.mark.parametrize("name", [*BY["ear"], *BY["eye"]])
def test_an_end_fits_every_phone(alone, opens, name, code):  # noqa: F811
    page = bring(name, alone, code, opens)
    assert _faults(page, ON_PAPER) == {}


@CODES
@pytest.mark.parametrize("name", HOMES)
def test_the_first_screen_fits_every_phone(alone, opens, name, code):  # noqa: F811
    page = bring(name, alone, code, opens)
    assert _faults(page, RULER) == {}
