"""The words of the club's page and of the talk of those who read apart: for people, never about how the app works."""

import re

import pytest

from tests.test_words_alone import KANNADA, LATIN, said, shape, words_of
from tests.test_words_together import NEVER

MORE = {"en": "bot demo simulation host soon", "kn": "ಡೆಮೊ ಬಾಟ್ ಶೀಘ್ರದಲ್ಲೇ"}


@pytest.mark.parametrize("code", ["en", "kn"])
def test_no_sentence_speaks_of_how_it_works(code):
    for sentence in said(words_of(code)["club_page"]):
        found = set(re.findall(r"[\w\u0c80-\u0cff]+", sentence.casefold())) & set(f"{NEVER[code]} {MORE[code]}".split())
        assert not found, f"{found} in {sentence!r}"


def test_both_languages_have_the_same_words_and_only_their_own_letters():
    english, kannada = words_of("en")["club_page"], words_of("kn")["club_page"]
    assert shape(english) == shape(kannada)
    assert not [one for one in said(english) if KANNADA.search(one)]
    assert not [one for one in said(kannada) if set(LATIN.findall(one)) - {"name", "night", "when"}]


@pytest.mark.parametrize("code", ["en", "kn"])
def test_there_is_a_word_for_every_answer_of_the_servers(code):
    words = words_of(code)["club_page"]
    assert set(words["far"]) == {"finished", "not_begun", "ahead", "behind", "beside"} and set(words["mine"]) == {"finished", "not_begun"}
    assert set(words["we"]) == set(words["next"]) == {"together", "apart"}


@pytest.mark.parametrize("code", ["en", "kn"])
def test_none_of_them_stands_among_the_clubs_other_words_too(code):
    """The page looks there first."""
    words = words_of(code)
    assert not set(words["club_page"]) & set(words["together"]) - {"label"} and not set(words["club_page"]["label"]) & set(words["together"]["label"])
