"""The longest card of the night on phones of other heights, and the longest question on its front."""

import pytest

from tests.page_alone_browser import alone, browser, opens  # noqa: F401
from tests.page_alone_screens import bring
from tests.page_browser import LOW
from tests.page_cards_screens import SCREENS
from tests.test_page_cards_long import CODES, SAMPLES, SHAPES, WHOLE, as_long_as_it_goes, faults_of

pytestmark = pytest.mark.browser


@CODES
@pytest.mark.parametrize("high", [700, 741, 800, 801, 844, 915])
def test_it_stands_whole_on_every_higher_phone_too_and_its_picture_can_be_seen(high, code, alone, opens):
    page = bring("the_longest_of_the_night_turned", alone, code, opens, SCREENS, size=(390, high))
    assert faults_of(page, alone, code, (90, 45, 45), step=5) == {}
    assert page.evaluate("document.querySelector('.scene').getBoundingClientRect().height") >= 80


@CODES
def test_its_question_stands_whole_too(code, alone, opens):
    page = bring("the_longest_of_the_night", alone, code, opens, SCREENS, size=LOW)
    for k in range(SAMPLES):
        card = alone.held[0]["card"] = as_long_as_it_goes(code, k, SHAPES[0])
        alone.tell_state()
        page.wait_for_function("text => document.querySelector('.keep h1').textContent === text", arg=card["question"][code])
        assert page.evaluate(WHOLE) == [], k
        assert page.evaluate("document.querySelector('.scene').getBoundingClientRect().height") > 90
