"""The words of somebody who reads alone: about a person and a book, never about how the app works or about anybody else."""

import json
import re

import pytest

from book.reading import WORDS

NEVER = {
    "en": "line lines room link pass club wait waiting tonight hour invite invited price rupee rupees consent others members",
    "kn": "ಸಾಲು ಸಾಲಿನ ಕೋಣೆ ಲಿಂಕ್ ಪಾಸ್ ಕ್ಲಬ್ ಕಾಯಿರಿ ಕಾಯುತ್ತಿದ್ದಾರೆ ಗಂಟೆ ಗಂಟೆಗೆ ಕರೆದಿದ್ದಾರೆ ಬೆಲೆ ರೂಪಾಯಿ ಒಪ್ಪಿಗೆ ಬೇರೆಯವರು",
}
LATIN = re.compile(r"[A-Za-z]+")
KANNADA = re.compile(r"[\u0c80-\u0cff]")


def said(words):
    """Every sentence in it, whatever it is nested in."""
    if isinstance(words, str):
        yield words
    else:
        for one in words.values() if isinstance(words, dict) else words:
            yield from said(one)


def words_of(code):
    return json.loads((WORDS / f"{code}.json").read_text(encoding="utf-8"))


def shape(words):
    return {key: shape(value) if isinstance(value, dict) else type(value) for key, value in words.items()}


@pytest.mark.parametrize("code", ["en", "kn"])
def test_no_sentence_of_hers_speaks_of_how_it_works_or_of_others(code):
    words = words_of(code)
    fixed = {**words["svaram"], "not_heard": ""}  # she is told `only_you` in its place
    own = [fixed[key] for key in ("not_told", "held", "no_check", "only_you", "not_heard")]
    for sentence in [*said(words["alone"]), *own]:
        found = set(re.findall(r"[\w\u0c80-\u0cff]+", sentence.casefold())) & set(NEVER[code].split())
        assert not found, f"{found} in {sentence!r}"


def test_both_languages_have_the_same_words_and_only_their_own_letters():
    english, kannada = words_of("en")["alone"], words_of("kn")["alone"]
    assert shape(english) == shape(kannada)
    assert not [one for one in said(english) if KANNADA.search(one)]
    assert not [one for one in said(kannada) if set(LATIN.findall(one)) - {"n", "night", "book", "writer", "Allow"}]
