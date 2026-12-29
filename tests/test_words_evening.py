"""The words of the open evening: for people, and never that somebody is there who is not."""

import re

import pytest

from book.evening import PLAYED
from tests.test_words_alone import BESIDE_ENGLISH, LANGUAGES, LATIN, in_letters_of_another, said, shape, words_of
from tests.test_words_together import NEVER

MORE = {"en": "bot demo simulation host members", "kn": "ಡೆಮೊ ಬಾಟ್", "hi": "डेमो बॉट मेज़बान सदस्य"}
SAYS_SO = {"en": re.compile(r"plays|played|not real"), "kn": re.compile("ಗೊಂಬೆ|ನಿಜವಾದ ಜನರಲ್ಲ"), "hi": re.compile("कठपुतल|असली लोग नहीं")}


@pytest.mark.parametrize("code", LANGUAGES)
def test_no_sentence_speaks_of_how_it_works(code):
    for sentence in said(words_of(code)["evening"]):
        found = set(re.findall(r"[\w\u0900-\u097f\u0c80-\u0cff]+", sentence.casefold())) & set(f"{NEVER[code]} {MORE[code]}".split())
        assert not found, f"{found} in {sentence!r}"


@pytest.mark.parametrize("code", BESIDE_ENGLISH)
def test_every_language_has_the_same_words_and_only_its_own_letters(code):
    english, theirs = words_of("en")["evening"], words_of(code)["evening"]
    assert shape(english) == shape(theirs)
    assert not in_letters_of_another(english, "en") and not in_letters_of_another(theirs, code)
    assert not [one for one in said(theirs) if set(LATIN.findall(one)) - {"name", "night"}]
    assert english["names"] == list(PLAYED)


@pytest.mark.parametrize("code", LANGUAGES)
def test_whatever_names_one_of_the_three_says_that_the_app_plays_them(code):
    words = words_of(code)["evening"]
    for sentence in (words["played"], words["cannot_hear"], *words["not_real"], *words["label"].values()):
        assert SAYS_SO[code].search(sentence), sentence
    assert all(name in words["played"] for name in words["names"])


@pytest.mark.parametrize("code", LANGUAGES)
@pytest.mark.parametrize("key", ["now_you", "cannot_hear", "over_today", "that_was"])
def test_what_the_page_sets_large_and_small_has_two_sentences(code, key):
    """The first stands as the headline, what follows under it (`halves` in `page/js/open_evening/screens/parts.js`)."""
    assert re.fullmatch(r"[^.!?।]+[.!?।] .+", words_of(code)["evening"][key])
