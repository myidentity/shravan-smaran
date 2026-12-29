"""The words of a club's evening and of its talk: for people who read together, never about how the app works."""

import re

import pytest

from tests.test_words_alone import BESIDE_ENGLISH, LANGUAGES, LATIN, in_letters_of_another, said, shape, words_of

NEVER = {
    "en": "line lines room link pass session price rupee rupees consent stranger strangers member members discussion",
    "kn": "ಸಾಲು ಸಾಲಿನ ಕೋಣೆ ಲಿಂಕ್ ಪಾಸ್ ಬೆಲೆ ರೂಪಾಯಿ ಒಪ್ಪಿಗೆ ಅಪರಿಚಿತರು ಸದಸ್ಯರು ಚರ್ಚೆ",
    "hi": "पंक्ति लाइन कमरा लिंक पासवर्ड दाम क़ीमत रुपया रुपये सहमति अजनबी सदस्य चर्चा सत्र",
}
PEOPLE = 12  # a club holds so many


@pytest.mark.parametrize("code", LANGUAGES)
def test_no_sentence_speaks_of_how_it_works(code):
    for sentence in said(words_of(code)["together"]):
        found = set(re.findall(r"[\w\u0900-\u097f\u0c80-\u0cff]+", sentence.casefold())) & set(NEVER[code].split())
        assert not found, f"{found} in {sentence!r}"


@pytest.mark.parametrize("code", BESIDE_ENGLISH)
def test_every_language_has_the_same_words_and_only_its_own_letters(code):
    english, theirs = words_of("en")["together"], words_of(code)["together"]
    assert shape(english) == shape(theirs)
    assert not in_letters_of_another(english, "en") and not in_letters_of_another(theirs, code)
    assert not [one for one in said(theirs) if set(LATIN.findall(one)) - {"n", "name", "where", "clock", "number", "part", "night", "language"}]


@pytest.mark.parametrize("code", LANGUAGES)
def test_there_is_a_sentence_for_every_number_of_people(code):
    words = words_of(code)["together"]
    assert len(words["all_here"]) == len(words["some_here"]) == PEOPLE == len(set(words["all_here"]))


@pytest.mark.parametrize("code", LANGUAGES)
def test_every_reason_for_which_a_talk_ends_has_a_sentence(code):
    """The reasons of `server/schema.sql`, table `discussions`."""
    assert set(words_of(code)["together"]["over"]) == {"one_left", "nobody_came", "quiet", "too_long"}


@pytest.mark.parametrize(("code", "nights"), [("en", ["Milestone One", "Milestone Two", "Milestone Three"]), ("kn", ["ಮೈಲಿಗಲ್ಲು 1", "ಮೈಲಿಗಲ್ಲು 2", "ಮೈಲಿಗಲ್ಲು 3"]), ("hi", ["पड़ाव एक", "पड़ाव दो", "पड़ाव तीन"])])
def test_no_sentence_has_a_night_of_its_own_and_the_one_about_somebody_who_is_not_so_far_takes_it(code, nights):
    """It is put in where the sentence is said: a club reads more than one."""
    words = words_of(code)
    assert words["alone"]["nights"] == nights
    assert not [one for one in said(words["together"]) if [night for night in nights if night in one]]
    assert words["together"]["not_everybody"].count("{night}") == 1
