"""The words of letters: what people of a club write to each other, and leaving a club. All languages have the same, each in its own letters, and no sentence
speaks of how it works."""

import re

import pytest

from tests.test_words_alone import BESIDE_ENGLISH, LANGUAGES, LATIN, in_letters_of_another, said, shape, words_of
from tests.test_words_evening import MORE
from tests.test_words_together import NEVER

NOT_OF_LETTERS = "message messages post posts chat thread translate translated translation original link price consent soon"
BRACES = {"name", "names", "night", "language", "a", "b", "c", "n", "x", "y", "step"}


@pytest.mark.parametrize("code", LANGUAGES)
def test_no_sentence_speaks_of_how_it_works(code):
    for sentence in [*said(words_of(code)["letters"]), *said(words_of(code)["leaving"])]:
        found = set(re.findall(r"[\w\u0900-\u097f\u0c80-\u0cff]+", sentence.casefold())) & set(f"{NEVER[code]} {MORE[code]} {NOT_OF_LETTERS}".split())
        assert not found, f"{found} in {sentence!r}"


@pytest.mark.parametrize("code", BESIDE_ENGLISH)
def test_every_language_has_the_same_words_and_only_its_own_letters(code):
    english, theirs = ({block: words_of(one)[block] for block in ("letters", "leaving")} for one in ("en", code))
    assert shape(english) == shape(theirs)
    assert not in_letters_of_another(english, "en") and not in_letters_of_another(theirs, code)
    assert not [one for one in said(theirs) if set(LATIN.findall(one)) - BRACES]


@pytest.mark.parametrize("code", LANGUAGES)
def test_how_many_others_is_said_in_words_up_to_ten_and_never_in_figures(code):
    so_many = words_of(code)["letters"]["so_many"]
    assert len(so_many) == 11 and so_many[0] == "" and len(set(so_many)) == 11 and not any(re.search(r"\d", one) for one in so_many)


def test_the_third_way_and_the_doors_new_words_stand_among_those_of_starting():
    english = words_of("en")["starting"]
    assert english["ways"]["letters"] == ["Apart, and we write", "No need to meet."]
    assert (english["this_is_me"], english["read_in"]) == ("This is me", "{night}, read to you in {minutes}.")
