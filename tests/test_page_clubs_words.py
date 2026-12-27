"""The words of the shelf of clubs: the same in both languages, each of them on some screen, and none that says who is there, sells, promises or speaks of how it works."""

import re

import pytest

from server.ours import OURS
from tests.page_server import PAGE
from tests.test_words_alone import KANNADA, LATIN, said, shape, words_of

NEVER = {
    "en": "public private member members stranger strangers moderator moderators report block library libraries search ai link links address soon night he she his her hers him price prices consent"
    " people persons readers results result recommend recommended",
    "kn": "ಸಾರ್ವಜನಿಕ ಖಾಸಗಿ ಸದಸ್ಯ ಸದಸ್ಯರು ಅಪರಿಚಿತ ಅಪರಿಚಿತರು ವರದಿ ಗ್ರಂಥಾಲಯ ಲೈಬ್ರರಿ ಲಿಂಕ್ ವಿಳಾಸ ಶೀಘ್ರ ಬೇಗ ಸದ್ಯದಲ್ಲೇ ರಾತ್ರಿ ಅವನು ಅವಳು ಅವನ ಅವಳ ಬೆಲೆ ಒಪ್ಪಿಗೆ ಎಐ ಜನ ಮಂದಿ ಓದುಗರು ಫಲಿತಾಂಶ ಶಿಫಾರಸು ಹುಡುಕಿ ಹುಡುಕು ಹುಡುಕಾಟ",
}
OF_THE_EVENING = ("They are not real people.", "ನಿಜವಾದ ಜನರಲ್ಲ.")  # it says of the three what they are not


def forbidden(sentence, code):
    if sentence.replace("\u00a0", " ") in OF_THE_EVENING:
        return set()
    return set(re.findall(r"[\w\u0c80-\u0cff]+", sentence.casefold())) & set(NEVER[code].split())


@pytest.mark.parametrize("code", ["en", "kn"])
def test_no_sentence_of_the_clubs_has_a_word_that_it_must_not_say(code):
    sentences = [*said(words_of(code)["clubs"]), *(own.asked[code] for own in OURS if own.asked)]
    assert len(sentences) > 15 and {one: forbidden(one, code) for one in sentences if forbidden(one, code)} == {}


def test_both_languages_have_the_same_words_and_only_their_own_letters():
    english, kannada = words_of("en")["clubs"], words_of("kn")["clubs"]
    assert shape(english) == shape(kannada)
    assert not [one for one in said(english) if KANNADA.search(one)]
    assert not [one for one in said(kannada) if LATIN.search(re.sub(r"\{\w+\}", "", one))]


def test_each_of_them_is_said_somewhere():
    code = "\n".join(path.read_text(encoding="utf-8") for path in (PAGE / "js/clubs").glob("*.js"))
    asked = set(re.findall(r'say\.clubs\(["`]([\w.]+)', code))
    words = words_of("en")["clubs"]
    keys = {f"label.{name}" for name in words["label"]} | set(words) - {"label", "in_it"} | {"in_it."}
    assert asked == keys and set(words["in_it"]) == {"together", "apart", "letters"}


def test_whoever_comes_along_is_told_that_anybody_may_read_what_is_written_there():
    assert words_of("en")["clubs"]["anybody_reads"] == "Anybody may find this club and read what is written in it."
