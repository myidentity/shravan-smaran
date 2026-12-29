"""The words of the cards: about what stays with a person and what came back, never about how it works, and never a count of what somebody missed."""

import re

import pytest

from book.cards import GIVEN
from server.smaran.days import A_DAY, FORGOTTEN, LADDER
from tests.test_words_alone import BESIDE_ENGLISH, LANGUAGES, LATIN, in_letters_of_another, said, shape, words_of

NEVER = {
    "en": "line lines number price rupee rupees consent streak streaks deck review reviews spaced score test due missed forgotten wait waiting overdue",
    "kn": "ಸಾಲು ಸಾಲಿನ ಸಂಖ್ಯೆ ಬೆಲೆ ರೂಪಾಯಿ ಒಪ್ಪಿಗೆ ಪರೀಕ್ಷೆ ಅಂಕ ಅಂಕಗಳು ಪುನರಾವರ್ತನೆ ಬಾಕಿ ಮರೆತವು",
    "hi": "पंक्ति लाइन संख्या नंबर दाम क़ीमत रुपया रुपये सहमति परीक्षा अंक दोहराव दोहराना छूटे भूले बकाया इंतज़ार",
}


@pytest.mark.parametrize("code", LANGUAGES)
def test_no_sentence_speaks_of_how_it_works_or_counts_what_was_missed(code):
    for sentence in said(words_of(code)["cards"]):
        found = set(re.findall(r"[\w\u0900-\u097f\u0c80-\u0cff]+", sentence.casefold())) & set(NEVER[code].split())
        assert not found, f"{found} in {sentence!r}"


@pytest.mark.parametrize("code", BESIDE_ENGLISH)
def test_every_language_has_the_same_words_and_only_its_own_letters(code):
    english, theirs = words_of("en")["cards"], words_of(code)["cards"]
    assert shape(english) == shape(theirs)
    assert [len(english[key]) for key in english] and all(
        len(english[key]) == len(theirs[key]) for key in english if isinstance(english[key], list)
    )
    assert not in_letters_of_another(english, "en") and not in_letters_of_another(theirs, code)
    assert not [one for one in said(theirs) if set(LATIN.findall(one)) - {"n", "night", "book"}]


@pytest.mark.parametrize("code", LANGUAGES)
def test_there_is_a_sentence_for_every_day_and_every_number_the_server_can_send(code):
    words = words_of(code)["cards"]
    assert set(words["back_in"]) == {str(days) for days in (FORGOTTEN, *LADDER)}
    assert len(set(words["came_back"])) == A_DAY
    assert len(set(words["so_that_it_stays"])) == GIVEN
    assert len(set(words["asked"]["on"])) == 7  # Monday first, as the server counts them
    assert "{n}" in words["asked"]["weeks_ago"] and "{n}" in words["next_in"]
