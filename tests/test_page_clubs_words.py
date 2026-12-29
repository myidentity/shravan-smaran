"""The words of the shelf of clubs: the same in every language, each of them on some screen, and none that says who is there, sells, promises or speaks of how it works."""

import re

import pytest

from server.ours import OURS
from tests.page_hindi import LANGUAGES, foreign
from tests.page_server import PAGE
from tests.test_words_alone import KANNADA, LATIN, said, shape, words_of

NEVER = {
    "en": "public private member members stranger strangers moderator moderators report block library libraries search ai link links address soon night he she his her hers him price prices consent"
    " people persons readers results result recommend recommended",
    "kn": "ಸಾರ್ವಜನಿಕ ಖಾಸಗಿ ಸದಸ್ಯ ಸದಸ್ಯರು ಅಪರಿಚಿತ ಅಪರಿಚಿತರು ವರದಿ ಗ್ರಂಥಾಲಯ ಲೈಬ್ರರಿ ಲಿಂಕ್ ವಿಳಾಸ ಶೀಘ್ರ ಬೇಗ ಸದ್ಯದಲ್ಲೇ ರಾತ್ರಿ ಅವನು ಅವಳು ಅವನ ಅವಳ ಬೆಲೆ ಒಪ್ಪಿಗೆ ಎಐ ಜನ ಮಂದಿ ಓದುಗರು ಫಲಿತಾಂಶ ಶಿಫಾರಸು ಹುಡುಕಿ ಹುಡುಕು ಹುಡುಕಾಟ",
    "hi": "सार्वजनिक निजी सदस्य सदस्यों अजनबी अजनबियों शिकायत पुस्तकालय लाइब्रेरी लिंक पता जल्द रात क़ीमत दाम सहमति एआई लोग लोगों पाठक पाठकों नतीजा नतीजे सिफ़ारिश खोज खोजिए",
}
IN_A_NAME = {"readers", "ಓದುಗರು", "पाठक"}  # of a club, "Slow readers", they are its name; in a sentence they would be people whom somebody has counted
OF_THE_EVENING = ("They are not real people.", "ನಿಜವಾದ ಜನರಲ್ಲ.", "ये असली लोग नहीं हैं।")  # it says of the three what they are not


def forbidden(sentence, code):
    if sentence.replace("\u00a0", " ") in OF_THE_EVENING:
        return set()
    return set(re.findall(r"[\w\u0900-\u097f\u0c80-\u0cff]+", sentence.casefold())) & set(NEVER[code].split())


@pytest.mark.parametrize("code", LANGUAGES)
def test_no_sentence_of_the_clubs_has_a_word_that_it_must_not_say(code):
    names = {own["name"] for own in words_of(code)["clubs"]["ours"].values()}
    assert {word for name in names for word in forbidden(name, code)} <= IN_A_NAME
    sentences = [*(one for one in said(words_of(code)["clubs"]) if one not in names), *(own.asked[code] for own in OURS if own.asked)]
    assert len(sentences) > 15 and {one: forbidden(one, code) for one in sentences if forbidden(one, code)} == {}


def test_all_languages_have_the_same_words_and_only_their_own_letters():
    english, kannada, hindi = (words_of(code)["clubs"] for code in LANGUAGES)
    assert shape(english) == shape(kannada) == shape(hindi)
    assert not [one for one in said(hindi) if foreign(re.sub(r"\{\w+\}", "", one), "hi")]
    assert not [one for one in said(english) if KANNADA.search(one)]
    assert not [one for one in said(kannada) if LATIN.search(re.sub(r"\{\w+\}", "", one))]


def test_each_of_them_is_said_somewhere():
    code = "\n".join(path.read_text(encoding="utf-8") for path in (PAGE / "js/clubs").glob("*.js"))
    asked = set(re.findall(r'say\.clubs\(["`]([\w.]+)', code))
    words = words_of("en")["clubs"]
    keys = {f"label.{name}" for name in words["label"]} | set(words) - {"label", "in_it", "ours"} | {"in_it."}
    assert "say(`ours.${club.ours}.name`)" in code and "say(`ours.${club.ours}.about`)" in code
    assert asked == keys and set(words["in_it"]) == {"together", "apart", "letters"}


def test_whoever_comes_along_is_told_that_anybody_may_read_what_is_written_there():
    assert words_of("en")["clubs"]["anybody_reads"] == "Anybody may find this club and read what is written in it."
