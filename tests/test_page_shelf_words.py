"""The words of the shelf: the same in both languages, each of them on some screen, and none that promises, sells or speaks of how it works."""

import re

import pytest

from book.shelf import load_shelf
from tests.page_server import PAGE
from tests.test_words_alone import KANNADA, LATIN, said, shape, words_of

NEVER = {
    "en": "library libraries royalty copyright coming soon locked price ai search recommend recommended recommends recommendation results result vote votes notify date number",
    "kn": "ಗ್ರಂಥಾಲಯ ಲೈಬ್ರರಿ ಶೀಘ್ರದಲ್ಲೇ ಶೀಘ್ರ ಬೇಗ ಸದ್ಯದಲ್ಲೇ ಬೆಲೆ ಹುಡುಕಿ ಹುಡುಕು ಹುಡುಕಾಟ ಶಿಫಾರಸು ಫಲಿತಾಂಶ ಫಲಿತಾಂಶಗಳು ಮತ ದಿನಾಂಕ ಹಕ್ಕುಸ್ವಾಮ್ಯ ಎಐ",
}


def forbidden(sentence, code):
    return set(re.findall(r"[\w\u0c80-\u0cff]+", sentence.casefold())) & set(NEVER[code].split())


@pytest.mark.parametrize("code", ["en", "kn"])
def test_no_sentence_of_the_shelf_has_a_word_that_it_must_not_say(code):
    sentences = [*said(words_of(code)["shelf"]), *load_shelf().told(code, {})["examples"]]
    assert len(sentences) > 15 and {one: forbidden(one, code) for one in sentences if forbidden(one, code)} == {}


def test_both_languages_have_the_same_words_and_only_their_own_letters():
    english, kannada = words_of("en")["shelf"], words_of("kn")["shelf"]
    assert shape(english) == shape(kannada)
    assert not [one for one in said(english) if KANNADA.search(one)]
    assert not [one for one in said(kannada) if LATIN.search(re.sub(r"\{\w+\}", "", one))]


def test_each_of_them_is_said_somewhere():
    code = "\n".join(path.read_text(encoding="utf-8") for path in [*(PAGE / "js/shelf").glob("*.js"), PAGE / "js/cards/foot.js"])
    asked = set(re.findall(r'say\.shelf\("([\w.]+)"', code))
    keys = {f"label.{name}" for name in words_of("en")["shelf"].get("label", {})} | set(words_of("en")["shelf"]) - {"label"}
    assert asked == keys
