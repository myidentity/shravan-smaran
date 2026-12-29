"""How a word or a name is looked for in Hindi (`book/hindi.py`): whole, and in every spelling that people and models write."""

import re

import pytest

from book.books import BOOKS, FIRST
from book.hindi import alone, finds, freely, one_spelling
from book.names import Name, load_names, names_file
from worker.into_language import _fault_of, names_in_it


@pytest.mark.parametrize(
    ("one", "others"),
    [("माँ", ["मां", "माँ"]), ("हिंदी", ["हिन्दी", "हिंदी"]), ("फ़िल्म", ["फिल्म", "फ़िल्म", "\u095eिल्म"]), ("काँटा", ["कांटा", "काँटा", "काण्टा"]), ("पाँच", ["पांच", "पाञ्च"]), ("पढ़ना", ["पढना", "प\u095dना"])],
)
def test_a_word_is_found_in_each_of_its_spellings(one, others):
    assert all(re.search(alone(one), f"यह {other} है।") and one_spelling(other.replace("\u095e", "फ").replace("\u095d", "ढ")) == one_spelling(one) for other in others)


def test_a_word_is_a_whole_one_and_not_a_part_of_another():
    assert not re.search(alone("रात"), "बारात आई।") and not re.search(alone("मांग"), "उसने पानी मांगा।") and re.search(freely("रात"), "बारात आई।")


def name(hindi, kind="person"):
    return Name({"hi": hindi, "en": "Somebody"}, kind=kind)


@pytest.mark.parametrize(
    ("spelled", "text", "is_it"),
    [
        ("राम", "राम ने पूछा।", True), ("राम", "उसे आराम मिला।", False), ("राम", "यह रामायण की कथा है।", False), ("राम", "रामजी आए।", True), ("मांग", "उसने पानी मांगा।", False), ("गोविंदा", "गोविन्दा बोला।", True), ("बिल्लव", "बिल्लवों के बैल।", True),
        ("करीम खाँ", "करीम खां ने मना किया।", True), ("वट सावित्री", "वटसावित्री का व्रत।", True), ("वटसावित्री", "वट-सावित्री का व्रत।", True), ("मांग", "माँ गई।", False), ("जूनागढ़", "वह जूनागढ से आया।", True),
    ],
)  # fmt: skip
def test_a_name_is_found_with_its_case_word_apart(spelled, text, is_it):
    assert bool(finds(name(spelled), "hi").search(text)) == is_it


def test_in_english_and_kannada_a_name_is_found_as_it_always_was():
    from book.names import spelling_pattern

    for one in load_names():
        assert all(finds(one, code) == spelling_pattern(one, code) for code in ("en", "kn"))


GIVEN = {"words": [["banyan", "बरगद", "बरगद|वट"], ["rowboat", "नाव", "नाव|नौका"]]}


@pytest.mark.parametrize(
    ("english", "hindi", "fault"),
    [
        ("Shyam cried.", "श्याम रोया।", None), ("Shyam cried.", "वह रोया।", "names"), ("She is at rest now.", "वह अब आराम कर रही है।", None), ("She asks him to walk round the banyan.", "वह उससे बरगद के चक्कर लगाने को कहती है।", None),
        ("She goes to the banyan.", "वह थकावट में जाती है।", "a word of the book"), ("They sat in the rowboat.", "वे तनाव में बैठे।", "a word of the book"), ("They sat in the rowboat.", "वे नाव में बैठे।", None),
        ("She asks him to walk round the banyan.", "वह उससे नीम के चक्कर लगाने को कहती है।", "a word of the book"), ("It is a duty of religion.", "यह धर्म का काम है।", None), ("Shyam cried.", "श्याम रोया, yes.", "letters"), ("Shyam cried.", "ಶ್ಯಾಮ ಅತ್ತ.", "letters"),
        ("Shyam's mother is ill.", "मेरी माँ बीमार है।", "whose they are"),
    ],
)  # fmt: skip
def test_what_code_sees_wrong_with_an_answer_in_hindi(english, hindi, fault):
    assert _fault_of(hindi, english, "hi", GIVEN, FIRST) == fault


def test_every_name_of_every_book_is_found_as_the_book_spells_it():
    for book in BOOKS.values():
        for one in load_names(names_file(book)):
            if "hi" in one.spelled:
                assert finds(one, "hi").search(f"“{one.spelled['hi']}” ने कहा।"), one


def test_a_longer_name_is_no_shorter_one():
    assert names_in_it("उसे आराम मिला। उसने पानी मांगा।", "hi") == []
    [found] = names_in_it("भाऊराव घर आए।", "hi")
    assert found.spelled["en"] == "Bhaurao"


def test_somebody_of_the_story_is_named_by_a_whole_word_in_hindi():
    from book.reading import Night

    night = Night()  # Ram listens to the story from the first line of Night Two on
    assert night.names_somebody("श्याम रोया।", "hi", 400) and night.names_somebody("राम ने पूछा।", "hi", 400)
    assert not night.names_somebody("यह रामायण की कथा है।", "hi", 400) and not night.names_somebody("उसे आराम मिला।", "hi", 400)
