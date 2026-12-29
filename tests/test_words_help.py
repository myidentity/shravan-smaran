"""The words of the way to the help: one short word, and what is read out for it, in each language's own letters."""

import pytest

from tests.test_words_alone import LANGUAGES, LATIN, in_letters_of_another, shape, words_of


@pytest.mark.parametrize("code", LANGUAGES)
def test_every_language_has_them_in_its_own_letters(code):
    theirs = words_of(code)["help"]
    assert shape(theirs) == shape(words_of("en")["help"]) == {"word": str, "label": str} and not in_letters_of_another(theirs, code)
    assert code == "en" or not LATIN.search(" ".join(theirs.values()))
    assert theirs["label"].startswith(theirs["word"]), "what is seen is what is read out first"
    assert len(theirs["word"].split()) == 1 and len(theirs["word"]) <= 8, "it has the room of one place at the foot"
