"""The words of coming back (how far she has come, when the book suits her) and of what she kept from it. Nothing in them nags, counts days or speaks of how it works; all
languages have the same."""

import re

import pytest

from tests.page_server import PAGE
from tests.test_words_alone import BESIDE_ENGLISH, LANGUAGES, LATIN, in_letters_of_another, said, shape, words_of
from tests.test_words_evening import MORE
from tests.test_words_together import NEVER

BLOCKS = ("back", "kept")
NAGS = "streak streaks goal goals progress recap reminder remind reminds habit habits today tomorrow yesterday missed days image download downloads link links file share sharing price consent soon"
MAY = {"back.share": "Share what you kept"}  # what she does, not a thing
BRACES = {"book", "night", "part", "press", "titles", "what", "minutes"}
ITS_FIVE_DAYS = "In the hackathon’s five days and budget we made two milestones of each book."  # those in which this was built: not hers, and nobody counts them


@pytest.mark.parametrize("code", LANGUAGES)
def test_nothing_nags_and_nothing_speaks_of_how_it_works(code):
    words = words_of(code)
    assert words["back"]["share"] == MAY["back.share"] or code != "en"
    sentences = [one for block in BLOCKS for one in said(words[block]) if one != MAY["back.share"]]
    assert len(sentences) > 35
    for sentence in sentences:
        found = set(re.findall(r"[\w\u0900-\u097f\u0c80-\u0cff]+", sentence.replace(ITS_FIVE_DAYS, "").casefold())) & set(f"{NEVER[code]} {MORE[code]} {NAGS}".split())
        assert not found, f"{found} in {sentence!r}"
        assert not re.search(r"\d", sentence.replace("ಮೈಲಿಗಲ್ಲು 1", "").replace("ಮೈಲಿಗಲ್ಲು 2", "")), f"a number in {sentence!r}"


@pytest.mark.parametrize("code", BESIDE_ENGLISH)
def test_every_language_has_the_same_words_and_only_its_own_letters(code):
    english, theirs = ({block: words_of(one)[block] for block in BLOCKS} for one in ("en", code))
    assert shape(english) == shape(theirs)
    assert not in_letters_of_another(english, "en") and not in_letters_of_another(theirs, code)
    assert not [one for one in said(theirs) if set(LATIN.findall(one)) - BRACES]


@pytest.mark.parametrize("code", LANGUAGES)
def test_each_of_the_four_hours_has_its_own_sentence_for_a_later_day(code):
    back = words_of(code)["back"]
    assert list(back["hours"]) == list(back["greets"]) == ["way", "dinner", "sleep", "any"]
    assert len(set(back["hours"].values())) == len(set(back["greets"].values())) == 4


def test_what_goes_with_the_picture_names_the_book_and_the_night_as_the_page_does():
    english = words_of("en")
    filled = english["kept"]["sentence"].format(night=english["alone"]["nights"][0], book=english["alone"]["book"])
    assert filled == "I reached Milestone One of “Shyam’s Mother”. This is what I kept from it."
    for code in BESIDE_ENGLISH:
        assert {"{night}", "{book}"} <= set(re.findall(r"\{\w+\}", words_of(code)["kept"]["sentence"])), code


@pytest.mark.parametrize("block", BLOCKS)
def test_every_word_of_theirs_that_a_screen_asks_for_is_there(block):
    asked = {key for file in (PAGE / "js").rglob("*.js") for key in re.findall(rf'say\.{block}\(\s*"([\w.]+)"', file.read_text(encoding="utf-8"))}
    for code in LANGUAGES:
        words = words_of(code)[block]
        assert not [key for key in asked if _find(words, key) is None], code
    assert block != "back" or {"finished", "share", "not_you"} <= asked


def _find(words, key):
    for name in key.split("."):
        words = words.get(name) if isinstance(words, dict) else None
    return words
