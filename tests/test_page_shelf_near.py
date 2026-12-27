"""What was asked for is on the shelf and not here yet: the nearest that can be read stands before it, under a sentence that says so. Only what the server names, and only a book that can be read."""

import pytest

from tests.page_alone_browser import alone, browser, opens, tap  # noqa: F401
from tests.page_shelf_screens import NOT_HERE, books, says, to_the_shelf
from tests.test_page_shelf_asking import shown

pytestmark = pytest.mark.browser
SAYS = {"en": ["What you ask for is not here yet.", "The nearest that you can read now:"], "kn": ["ನೀವು ಕೇಳಿದ್ದು ಇನ್ನೂ ಬಂದಿಲ್ಲ.", "ಈಗ ಓದಬಹುದಾದದ್ದರಲ್ಲಿ ಇದು ಹತ್ತಿರದ್ದು:"]}
OWN = {
    "en": "A tax collector moves alone into an old white palace that everybody else avoids.",
    "kn": "ಎಲ್ಲರೂ ದೂರವಿಡುವ ಹಳೆಯ ಬಿಳಿ ಅರಮನೆಗೆ ಒಬ್ಬ ತೆರಿಗೆ ಅಧಿಕಾರಿ ಒಂಟಿಯಾಗಿ ಬರುತ್ತಾನೆ.",
}


def asks(alone, opens, code, *names, **near):  # noqa: F811
    alone.brings = books(code, *names, reasons=NOT_HERE, **near)
    page = opens(locale=f"{code}-IN")
    to_the_shelf(page)
    says(page, "a detective")
    page.wait_for_selector(".three-found")
    return page


@pytest.mark.parametrize("code", ["en", "kn"])
def test_the_nearest_that_can_be_read_stands_first_under_its_own_sentence_and_leads_into_the_book(alone, opens, code):  # noqa: F811
    page = asks(alone, opens, code, "sherlock_holmes", "gitanjali", near="hungry_stones")
    assert page.locator(".told-you").inner_text().split("\n") == SAYS[code]
    assert shown(page) == ["hungry_stones", "sherlock_holmes", "gitanjali"]
    assert page.locator(".reason").all_inner_texts() == [OWN[code], *(NOT_HERE[code][name] for name in ("sherlock_holmes", "gitanjali"))]
    assert page.evaluate("[...document.querySelectorAll('.three-found [data-press=read_book]')].map((one) => one.dataset.value)") == ["hungry_stones"]
    page.wait_for_timeout(1300)
    page.locator(".three-found [data-press=read_book]").click()
    page.wait_for_selector(".of-another")


@pytest.mark.parametrize("near", [{}, {"near": None}, {"near": "panchatantra"}, {"near": "no_such_book"}], ids=["an older server", "none", "one that is not here", "one that is not on the shelf"])
def test_else_what_came_stands_there_as_it_did(alone, opens, near):  # noqa: F811
    page = asks(alone, opens, "en", "sherlock_holmes", **near)
    assert shown(page) == ["sherlock_holmes"] and page.locator(".told-you").count() == 0


def test_it_is_gone_with_the_next_answer(alone, opens):  # noqa: F811
    page = asks(alone, opens, "en", "sherlock_holmes", near="hungry_stones")
    page.wait_for_timeout(1300)
    alone.brings = books("en", "gitanjali", reasons=NOT_HERE)
    says(page, "songs")
    page.wait_for_function("document.querySelectorAll('.three-found li').length === 1")
    assert shown(page) == ["gitanjali"] and page.locator(".told-you").count() == 0
