"""A letter that somebody of a club wrote to the others, on its way into another language: what the model is asked. It is her own words, so "I" stays "I"; the names
of the book go as the book spells them, a friend's first name as it was typed."""

import re

import pytest

from book.languages import LANGUAGES
from worker.letter import EXAMPLES, PAIRS, asked_to_put_a_letter, is_put

WORDS = [["banyan", "ಆಲದ ಮರ", "ಆಲದ|ವಟ"], ["vow", "ವ್ರತ", "ವ್ರತ"]]
KANNADA, LATIN = re.compile(r"[\u0c80-\u0cff]"), re.compile(r"[A-Za-z]")


def task(text, source, target, friends=()):
    return asked_to_put_a_letter(text, source, target, WORDS, friends)[0]["content"]


@pytest.mark.parametrize(("source", "target", "text"), [("en", "kn", "I liked it."), ("kn", "en", "ನನಗೆ ಇಷ್ಟವಾಯಿತು.")])
def test_the_letter_goes_last_and_alone_after_examples_that_go_the_same_way(source, target, text):
    system, *examples, letter = asked_to_put_a_letter(text, source, target, WORDS)
    assert system["role"] == "system" and letter == {"role": "user", "content": text}
    assert examples and [one["role"] for one in examples] == ["user", "assistant"] * (len(examples) // 2)
    theirs, ours = (KANNADA, LATIN) if target == "kn" else (LATIN, KANNADA)
    assert all(theirs.search(one["content"]) and not ours.search(one["content"]) for one in examples[1::2]), "each example ends in the language asked for"
    assert ("Kannada" in system["content"]) and ("English" in system["content"])


@pytest.mark.parametrize(("source", "target"), [("en", "kn"), ("kn", "en")])
def test_it_is_her_own_words_and_not_a_report_of_them(source, target):
    said = task("x", source, target)
    assert '"I" stays "I"' in said and "nothing put right" in said and "emoji" in said
    assert "said" not in said.replace("nothing more is said", ""), "nothing in it speaks of what somebody said: that made a report of a letter"


def test_a_name_of_the_book_goes_as_the_book_spells_it_both_ways():
    assert "Shyam = ಶ್ಯಾಮ್" in task("Shyam was shy.", "en", "kn")
    assert "ಶ್ಯಾಮ್ = Shyam" in task("ಶ್ಯಾಮನ ತಾಯಿ ತಾಳ್ಮೆಯವಳು.", "kn", "en")


def test_a_word_of_the_book_goes_as_the_book_has_it_both_ways():
    assert "banyan = ಆಲದ ಮರ" in task("A banyan stood there.", "en", "kn") and "vow" not in task("A banyan stood there.", "en", "kn")
    assert "ಆಲದ ಮರ = banyan" in task("ಅಲ್ಲಿ ಒಂದು ಆಲದ ಮರ ಇತ್ತು.", "kn", "en")


def test_a_friends_first_name_stays_as_it_was_typed_and_only_one_that_stands_in_the_letter_is_named():
    said = task("Meera, you were right.", "en", "kn", friends=("Meera", "Nikhil", "ನಿಖಿಲ್"))
    assert "letter for letter" in said and "Meera" in said and "Nikhil" not in said and "ನಿಖಿಲ್" not in said and "Meera =" not in said
    assert "ನಿಖಿಲ್" in task("ನಿಖಿಲ್, ನೀನು ಹೇಳಿದ್ದು ಸರಿ.", "kn", "en", friends=("Meera", "Nikhil", "ನಿಖಿಲ್"))


def test_with_nothing_to_hand_over_nothing_is_said_of_names():
    said = task("Same!", "en", "kn", friends=("Meera",))
    assert "=" not in said and "letter for letter" not in said


def test_a_language_that_is_not_one_of_the_two_is_refused():
    with pytest.raises(KeyError):
        asked_to_put_a_letter("x", "en", "xx", WORDS)
    with pytest.raises(ValueError):
        asked_to_put_a_letter("x", "en", "en", WORDS)


def test_a_letter_is_made_for_a_pair_on_the_list_alone_and_each_of_those_has_examples_of_its_own():
    assert set(PAIRS) <= set(EXAMPLES) and all(is_put(*pair) for pair in PAIRS)
    assert not is_put("mr", "en") and not is_put("en", "en")
    for pair in [(source, target) for source in LANGUAGES for target in LANGUAGES if source != target and (source, target) not in EXAMPLES]:
        with pytest.raises(KeyError):
            asked_to_put_a_letter("x", *pair, WORDS)
