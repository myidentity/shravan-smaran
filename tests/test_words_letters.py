"""The words of letters: what people of a club write to each other, and leaving a club. Both languages have the same, each in its own letters, and no sentence
speaks of how it works."""

import re

import pytest

from tests.test_words_alone import KANNADA, LATIN, said, shape, words_of
from tests.test_words_evening import MORE
from tests.test_words_together import NEVER

NOT_OF_LETTERS = "message messages post posts chat thread translate translated translation original link price consent soon"
BRACES = {"name", "night", "language", "who", "a", "b", "others", "in", "ina", "inb"}


@pytest.mark.parametrize("code", ["en", "kn"])
def test_no_sentence_speaks_of_how_it_works(code):
    for sentence in said(words_of(code)["letters"]):
        found = set(re.findall(r"[\w\u0c80-\u0cff]+", sentence.casefold())) & set(f"{NEVER[code]} {MORE[code]} {NOT_OF_LETTERS}".split())
        assert not found, f"{found} in {sentence!r}"


def test_both_languages_have_the_same_words_and_only_their_own_letters():
    english, kannada = words_of("en")["letters"], words_of("kn")["letters"]
    assert shape(english) == shape(kannada)
    assert not [one for one in said(english) if KANNADA.search(one)]
    assert not [one for one in said(kannada) if set(LATIN.findall(one)) - BRACES]


@pytest.mark.parametrize("code", ["en", "kn"])
def test_the_others_are_counted_in_words_up_to_ten_and_never_in_figures(code):
    others = words_of(code)["letters"]["others"]
    assert len(others) == 11 and others[0] == "" and len(set(others)) == 11 and not any(re.search(r"\d", one) for one in others)


def test_the_third_way_and_the_doors_new_words_stand_among_those_of_starting():
    english = words_of("en")["starting"]
    assert english["ways"]["letters"] == ["Apart, and we write", "No need to meet."]
    assert (english["this_is_me"], english["read_in"]) == ("This is me", "{night}, read to you in {minutes}.")
