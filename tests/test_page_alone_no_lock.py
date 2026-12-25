"""Whoever reads alone has nobody to hide a question from: no padlock on any screen, nor in what is read out."""

import pytest

from tests.page_alone_browser import alone, browser, everything, opens  # noqa: F401
from tests.page_alone_screens import bring
from tests.phone import words_in

pytestmark = pytest.mark.browser


@pytest.mark.parametrize("code", ["en", "kn"])
@pytest.mark.parametrize("name", ["asking_aloud", "thinking", "answered_aloud", "typing", "asked_on_the_page", "no_microphone", "talking_is_over"])
def test_no_screen_of_a_question_has_a_padlock(name, code, alone, opens):
    page = bring(name, alone, code, opens)
    words = words_in(code)["alone"]
    assert page.locator(".lock").count() == 0
    said = everything(page)
    assert words["just_you"] not in said and words["label"]["only_you"] not in said
