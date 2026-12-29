"""Every file of words is whole: what one language has, each has, with the same braces, in one way of writing the letters, and with nobody told whether they are a man or a woman."""

import re
import unicodedata

import pytest

from book.languages import LANGUAGES, foreign_letter
from tests.test_words_alone import BESIDE_ENGLISH, words_of

BRACES = re.compile(r"\{\w+\}")
OF_THE_MODELS = "svaram.from_english"  # tables for the models, in English and the reader's language; English has none
# "You came", "you want", "I forgot" as only a man would say or be told it.
OF_A_MAN = re.compile(r"\bआप (?!जो\b)[^।?“]*(?:ते|गए|आए|पहुँचे|चुके|सकते|रहे|थे|[ेो]ंगे)(?: हैं| थे)?[।?]?$|\bमैं [^।?]*(?:ता|गया|था|ऊँगा|ूँगा)(?: हूँ| था)?[।?]?$")


def flat(words, at=""):
    """Each text of the file with its place: ("alone.promise.0", "No time to read?")."""
    if isinstance(words, str):
        yield at, words
        return
    for key, value in words.items() if isinstance(words, dict) else enumerate(words):
        yield from flat(value, f"{at}.{key}" if at else str(key))


def texts(code):
    return {at: text for at, text in flat(words_of(code)) if not at.startswith(OF_THE_MODELS)}


@pytest.mark.parametrize("code", BESIDE_ENGLISH)
def test_no_text_of_the_english_file_is_missing_or_empty(code):
    english, theirs = texts("en"), texts(code)
    assert list(theirs) == list(english)
    assert not [at for at in english if bool(english[at]) != bool(theirs[at])]
    assert words_of(code)["code"] == code


@pytest.mark.parametrize("code", BESIDE_ENGLISH)
def test_the_tables_for_the_models_have_what_every_other_languages_have(code):
    one, other = words_of("kn")["svaram"]["from_english"], words_of(code)["svaram"]["from_english"]
    assert set(one) == set(other) and set(one["of_other_books"]) == set(other["of_other_books"])
    for table in (other, *other["of_other_books"].values()):
        for english, said, found in [*table["words"], *table["of_the_book"], *table.get("on_cards", [])]:
            assert re.search(found, said), f"{english}: {said!r} is not found by its own pattern"


def test_a_text_in_hindi_has_the_braces_of_the_english_or_of_the_kannada():
    english, kannada = texts("en"), texts("kn")
    for at, text in texts("hi").items():
        assert sorted(BRACES.findall(text)) in (sorted(BRACES.findall(english[at])), sorted(BRACES.findall(kannada[at]))), f"{at}: {text!r}"


def test_no_text_in_hindi_has_a_letter_of_another_language_and_each_is_written_in_one_way():
    kannada = texts("kn")
    for at, text in texts("hi").items():
        if at in ("code", "svaram.language"):
            continue
        assert foreign_letter(text, LANGUAGES["hi"]) is None, f"{at}: {text!r}"
        latin = set(re.findall(r"[A-Za-z]+", BRACES.sub("", text)))
        assert latin <= set(re.findall(r"[A-Za-z]+", BRACES.sub("", kannada[at]))), f"{at}: {text!r}"
        assert text == unicodedata.normalize("NFC", text), f"{at}: {text!r}"
        assert not re.search(r"\s[।?!,:]|\.$", text), f"{at}: {text!r}"


def test_no_text_in_hindi_takes_the_reader_for_a_man_or_a_woman():
    assert OF_A_MAN.search("आप यहाँ तक पहुँच गए।") and OF_A_MAN.search("मैं भूल गया") and OF_A_MAN.search("आप इसे छोड़ सकते हैं।")
    assert not [f"{at}: {text}" for at, text in texts("hi").items() if OF_A_MAN.search(text)]
