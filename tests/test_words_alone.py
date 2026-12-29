"""The words of somebody who reads alone: about a person and a book, never about how the app works or about anybody else."""

import json
import re

import pytest

from book.reading import WORDS

NEVER = {
    "en": "line lines room link pass club wait waiting tonight hour invite invited price rupee rupees consent others members",
    "kn": "ಸಾಲು ಸಾಲಿನ ಕೋಣೆ ಲಿಂಕ್ ಪಾಸ್ ಕ್ಲಬ್ ಕಾಯಿರಿ ಕಾಯುತ್ತಿದ್ದಾರೆ ಗಂಟೆ ಗಂಟೆಗೆ ಕರೆದಿದ್ದಾರೆ ಬೆಲೆ ರೂಪಾಯಿ ಒಪ್ಪಿಗೆ ಬೇರೆಯವರು",
    "hi": "पंक्ति पंक्तियाँ लाइन कमरा लिंक पासवर्ड क्लब इंतज़ार ठहरिए घंटा घंटे बुलाया न्योता दाम क़ीमत रुपया रुपये सहमति अनुमति सदस्य औरों दूसरों",
}
LANGUAGES = ("en", "kn", "hi")
BESIDE_ENGLISH = LANGUAGES[1:]
LATIN = re.compile(r"[A-Za-z]+")
KANNADA = re.compile(r"[\u0c80-\u0cff]")
DEVANAGARI = re.compile(r"[\u0900-\u0963\u0966-\u097f]")  # the danda between them ends a sentence in every Indian script
NOT_ITS_OWN = {"en": (KANNADA, DEVANAGARI), "kn": (DEVANAGARI,), "hi": (KANNADA,)}


def said(words):
    """Every sentence in it, whatever it is nested in."""
    if isinstance(words, str):
        yield words
    else:
        for one in words.values() if isinstance(words, dict) else words:
            yield from said(one)


def words_of(code):
    return json.loads((WORDS / f"{code}.json").read_text(encoding="utf-8"))


def in_letters_of_another(words, code):
    """What stands in this language's file in the letters of another: nothing may. Latin ones are looked at by each file of tests for itself."""
    return [one for one in said(words) if any(letters.search(one) for letters in NOT_ITS_OWN[code])]


def shape(words):
    return {key: shape(value) if isinstance(value, dict) else type(value) for key, value in words.items()}


@pytest.mark.parametrize("code", LANGUAGES)
def test_no_sentence_of_hers_speaks_of_how_it_works_or_of_others(code):
    words = words_of(code)
    fixed = {**words["svaram"], "not_heard": ""}  # she is told `only_you` in its place
    own = [fixed[key] for key in ("not_told", "held", "no_check", "only_you", "not_heard")]
    for sentence in [*said(words["alone"]), *own]:
        found = set(re.findall(r"[\w\u0900-\u097f\u0c80-\u0cff]+", sentence.casefold())) & set(NEVER[code].split())
        assert not found, f"{found} in {sentence!r}"


@pytest.mark.parametrize("code", BESIDE_ENGLISH)
def test_every_language_has_the_same_words_and_only_its_own_letters(code):
    english, theirs = words_of("en")["alone"], words_of(code)["alone"]
    assert shape(english) == shape(theirs)
    assert not in_letters_of_another(english, "en") and not in_letters_of_another(theirs, code)
    assert not [one for one in said(theirs) if set(LATIN.findall(one)) - {"n", "night", "book", "writer", "Allow"}]
