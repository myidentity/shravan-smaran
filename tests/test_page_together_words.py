"""Every word that the evening's pages ask for is there, in every language; and what is used up is said in the same words to somebody alone and to a club."""

import re

import pytest

from tests.page_hindi import LANGUAGES
from tests.page_server import FIRST, PAGE
from tests.page_together_browser import browser, club, friends, live, phone, press, until, wait_for, words  # noqa: F401
from tests.phone import words_in

pytestmark = pytest.mark.browser
ENOUGH = {"en": "That is all the talking for today.", "kn": "ಇವತ್ತಿನ ಮಾತಿನ ಸಮಯ ಮುಗಿಯಿತು.", "hi": "आज की बातचीत का समय पूरा हुआ।"}


def test_every_word_the_pages_ask_for_is_there_in_every_language():
    asked, of_starting = set(), set()
    for file in (PAGE / "js" / "together").rglob("*.js"):
        text = file.read_text(encoding="utf-8")
        asked |= set(re.findall(r'\bsay\("([\w.]+)"', text))
        of_starting |= set(re.findall(r'\bsay\.starting\("([\w.]+)"', text))
        for either in re.findall(r"\bsay\(([^()]*\?[^()]*)\)", text):  # say(on ? "this" : "that")
            asked |= set(re.findall(r'"([\w.]{4,})"', either))
    assert len(asked) > 50
    for language in LANGUAGES:
        both = words_in(language)

        def there(key, block):
            found = block
            for part in key.split("."):
                found = found.get(part) if isinstance(found, dict) else None
            return found is not None

        assert {key for key in asked if not any(there(key, both[block]) for block in ("together", "club_page", "alone"))} == set(), language
        assert of_starting and {key for key in of_starting if not there(key, both["starting"])} == set(), language


def test_the_used_up_day_is_said_in_the_same_words_alone_and_in_a_club():
    """In Hindi each is told of what they did: somebody alone that the time for asking aloud is over, a club that the time of its talk is."""
    for code, sentence in ENOUGH.items():
        alone = "आज बोलकर पूछने का समय पूरा हुआ।" if code == "hi" else sentence
        assert words_in(code)["alone"]["over_talk"][0] == alone and words_in(code)["together"]["enough"].startswith(sentence)


@pytest.mark.parametrize("code", LANGUAGES)
@pytest.mark.parametrize("place", ["room", "paused", "reading", "ended"])
def test_the_used_up_day_is_said_on_every_screen_and_none_offers_a_microphone(club, phone, code, place):
    club.speaks(code)
    club.be(code, "paused" if place == "reading" else place, "Amma", line=FIRST + 2).people = friends(3)
    club.enough = True
    page = phone(locale=f"{code}-IN")
    if place == "reading":
        press(page, "go_on")
        page.wait_for_selector("button[data-press=pause]")
    page.wait_for_selector(f"text={ENOUGH[code]}")
    assert page.locator("[data-press=talk], [data-press=ask], [data-press=discuss], [data-press=come_in]").count() == 0
    assert page.locator("button.main").count() == 1
    assert page.evaluate("phone.asked.length") == 0 and club.said("pass") == []
