"""Where a third language is offered the app's name keeps its two rows beside the three presses, on every width of a phone and on a wide screen; and with it, in English, what each of its words means, where there is room."""

import pytest

from tests.page_alone_browser import alone, browser, opens  # noqa: F401
from tests.page_alone_screens import bring
from tests.page_hindi import LANGUAGES
from tests.test_page_three_languages import FAULTS

pytestmark = pytest.mark.browser
WIDTHS = {320: False, 360: False, 375: False, 390: True, 393: True, 412: True, 430: True, 460: True, 1280: True}  # whether what the words mean is seen there
ROWS = "() => { const name = document.querySelector('.crown .name'); return name.getBoundingClientRect().height / parseFloat(getComputedStyle(name).lineHeight); }"


@pytest.mark.parametrize("code", LANGUAGES)
def test_the_name_has_two_rows_and_the_three_presses_are_whole(alone, opens, code):  # noqa: F811
    alone.speaks("hi")
    page = bring("first_screen", alone, code, opens)
    for wide, means in WIDTHS.items():
        page.set_viewport_size({"width": wide, "height": 844})
        page.wait_for_timeout(120)
        assert page.evaluate(ROWS) < 2.5 and page.evaluate(FAULTS) == [], wide
        assert [one.is_visible() for one in page.locator(".name i").all()] == ([means, means] if code == "en" else []), wide


def test_with_two_languages_the_presses_are_as_they_were(alone, opens):  # noqa: F811
    page = bring("first_screen", alone, "en", opens)
    assert page.locator(".name i").count() == 2
    said = "() => [...document.querySelectorAll('[data-press=language]')].map((one) => [getComputedStyle(one).paddingLeft, getComputedStyle(one).fontSize])"
    for wide in WIDTHS:
        page.set_viewport_size({"width": wide, "height": 844})
        page.wait_for_timeout(60)
        assert page.evaluate(said) == [["16px", "17px"]] * 2 and page.locator(".name i").first.is_visible(), wide
