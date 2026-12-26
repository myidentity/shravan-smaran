"""Every word that the cards ask for is there, in both languages, and they ask for none that does not stand in the block `cards` or in the pages' own."""

import re

import pytest

from tests.page_alone_browser import alone, browser, opens  # noqa: F401
from tests.page_server import PAGE
from tests.phone import words_in

CARDS = PAGE / "js" / "cards"
CALLS = r"say\.cards\(((?:[^()]|\([^()]*\))*)\)"  # with what is put into the sentence


def there(words, key):
    for part in key.split("."):
        words = words.get(part) if isinstance(words, dict) else None
    return words is not None


def asked(pattern):
    return {key for file in PAGE.rglob("*.js") for either in re.findall(pattern, file.read_text(encoding="utf-8")) for key in re.findall(r'"([\w.]+)"', either)}


@pytest.mark.parametrize("code", ["en", "kn"])
def test_every_word_of_the_cards_is_there(code):
    keys = asked(CALLS) | set(re.findall(r'"((?:read|no|aloud)_\w+)"', (CARDS / "screens.js").read_text(encoding="utf-8")))
    assert len(keys) > 25
    assert {key for key in keys if not there(words_in(code)["cards"], key)} == set()


@pytest.mark.parametrize("code", ["en", "kn"])
def test_what_they_share_with_the_pages_is_there(code):
    keys = {key for file in CARDS.glob("*.js") for key in re.findall(r'\bsay\("([\w.]+)"', file.read_text(encoding="utf-8"))}
    assert keys >= {"label.back", "from_the_book"}
    assert {key for key in keys if not there(words_in(code)["alone"], key)} == set()


def test_no_sentence_stands_in_the_block_that_no_screen_shows():
    keys = asked(CALLS) | {"read_it", "read_both", "read_them", "aloud_over", "no_sound"}
    words = words_in("en")["cards"]
    whole = {key for key in words if key not in ("asked", "label")} | {f"asked.{key}" for key in words["asked"]} | {f"label.{key}" for key in words["label"]}
    assert whole - keys == set()


@pytest.mark.browser
def test_a_word_that_is_not_there_is_no_silent_gap(alone, opens):
    page = opens()
    said = page.evaluate("import('/page/js/words.js').then(({ speaker }) => { try { return speaker('en')('cards.nothing'); } catch (problem) { return problem.message; } })")
    assert said == "en has no words for cards.nothing"
