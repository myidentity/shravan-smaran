"""The words of the open evening: for people, and never that somebody is there who is not."""

import re

import pytest

from book.evening import PLAYED
from tests.test_words_alone import KANNADA, LATIN, said, shape, words_of
from tests.test_words_together import NEVER

MORE = {"en": "bot demo simulation host members", "kn": "ಡೆಮೊ ಬಾಟ್"}
SAYS_SO = {"en": re.compile(r"plays|played|not real"), "kn": re.compile("ಗೊಂಬೆ|ನಿಜವಾದ ಜನರಲ್ಲ")}


@pytest.mark.parametrize("code", ["en", "kn"])
def test_no_sentence_speaks_of_how_it_works(code):
    for sentence in said(words_of(code)["evening"]):
        found = set(re.findall(r"[\w\u0c80-\u0cff]+", sentence.casefold())) & set(f"{NEVER[code]} {MORE[code]}".split())
        assert not found, f"{found} in {sentence!r}"


def test_both_languages_have_the_same_words_and_only_their_own_letters():
    english, kannada = words_of("en")["evening"], words_of("kn")["evening"]
    assert shape(english) == shape(kannada)
    assert not [one for one in said(english) if KANNADA.search(one)]
    assert not [one for one in said(kannada) if set(LATIN.findall(one)) - {"name"}]
    assert english["names"] == list(PLAYED)


@pytest.mark.parametrize("code", ["en", "kn"])
def test_whatever_names_one_of_the_three_says_that_the_app_plays_them(code):
    words = words_of(code)["evening"]
    for sentence in (words["played"], words["cannot_hear"], *words["not_real"], *words["label"].values()):
        assert SAYS_SO[code].search(sentence), sentence
    assert all(name in words["played"] for name in words["names"])


@pytest.mark.parametrize("code", ["en", "kn"])
@pytest.mark.parametrize("key", ["near_the_end", "now_you", "cannot_hear", "over_today", "that_was"])
def test_what_the_page_sets_large_and_small_has_two_sentences(code, key):
    """The first stands as the headline, what follows under it (`halves` in `page/js/open_evening/screens/parts.js`)."""
    assert re.fullmatch(r"[^.!?]+[.!?] .+", words_of(code)["evening"][key])
