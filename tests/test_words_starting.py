"""The words with which a club is started, sent for and come into: for people, never about how the app works."""

import re

import pytest

from tests.test_words_alone import BESIDE_ENGLISH, LANGUAGES, LATIN, in_letters_of_another, said, shape, words_of
from tests.test_words_evening import MORE
from tests.test_words_together import NEVER


@pytest.mark.parametrize("code", LANGUAGES)
def test_no_sentence_speaks_of_how_it_works(code):
    for sentence in said(words_of(code)["starting"]):
        found = set(re.findall(r"[\w\u0900-\u097f\u0c80-\u0cff]+", sentence.casefold())) & set(f"{NEVER[code]} {MORE[code]} soon".split())
        assert not found, f"{found} in {sentence!r}"


@pytest.mark.parametrize("code", BESIDE_ENGLISH)
def test_every_language_has_the_same_words_and_only_its_own_letters(code):
    english, theirs = words_of("en")["starting"], words_of(code)["starting"]
    assert shape(english) == shape(theirs)
    assert not in_letters_of_another(english, "en") and not in_letters_of_another(theirs, code)
    assert not [one for one in said(theirs) if set(LATIN.findall(one)) - {"name", "names", "club", "minutes", "day", "clock", "night", "n"}]


@pytest.mark.parametrize("code", LANGUAGES)
def test_the_days_begin_with_monday_as_the_server_counts_them(code):
    words = words_of(code)
    assert [f"{day} {{clock}}" in sentence.replace(" at ", " ") for day, sentence in zip(words["starting"]["days"], words["together"]["hour"]["on"], strict=True)] == [True] * 7
    assert all(day.startswith(short) for day, short in zip(words["starting"]["days"], words["starting"]["short_days"], strict=True))
