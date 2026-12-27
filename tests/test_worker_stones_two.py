"""Svaram inside the second part of The Hungry Stones: by which words an answer takes the stranger's deeds there for its own, or for the listener's, and that a true answer about him is not caught by them."""

import pytest

from book.books import BOOKS
from book.night import lines_in
from worker.of_a_book import OF, as_told, takes_for_ours

BOOK = BOOKS["hungry_stones"]


@pytest.mark.parametrize(
    ("language", "text"),
    [
        ("en", "I drove home early."), ("en", "Your cook made a rich dinner."), ("en", "I called the cook."), ("en", "My report was not finished."), ("en", "You see your own hall there: I burst out laughing."), ("en", "My hat was on my head."),
        ("kn", "ನನ್ನ ಅಡುಗೆಯವನು ಊಟ ಮಾಡಿದ."), ("kn", "ನಿಮ್ಮ ವರದಿ ಮುಗಿದಿರಲಿಲ್ಲ."), ("kn", "ನಾನು ಜೋರಾಗಿ ನಕ್ಕಿದ್ದೆ."), ("kn", "ನನ್ನ ಗಾಡಿ ಹೊರಟಿತು."),
    ],
)  # fmt: skip
def test_an_answer_that_takes_his_deeds_for_its_own_is_caught(language, text):
    assert takes_for_ours(text, language, BOOK), text


@pytest.mark.parametrize(
    ("language", "text"),
    [
        ("en", "He heard many feet run down the steps, and he saw nobody."), ("en", "The stranger called his cook and ordered a Mughlai dinner."), ("en", "Something pulled him towards home before his report was done."), ("en", "I am not sure: the book does not say."),
        ("en", "Your question is about the great hall."), ("kn", "ಅಪರಿಚಿತ ತನ್ನ ಅಡುಗೆಯವನನ್ನು ಕರೆದು ಒಳ್ಳೆಯ ಊಟ ಮಾಡಲು ಹೇಳಿದ."), ("kn", "ಅವನ ವರದಿ ಮುಗಿದಿರಲಿಲ್ಲ."), ("kn", "ಅವನು ಸಭಾಂಗಣದಲ್ಲಿ ನಿಂತು ನಕ್ಕ."),
    ],
)  # fmt: skip
def test_a_true_answer_about_him_is_not(language, text):
    assert takes_for_ours(text, language, BOOK) is None, text


def test_most_lines_in_which_he_says_i_did_would_be_caught_if_svaram_said_them():
    """The lines themselves are in the first person: whoever copies one makes it Svaram's."""
    lines = lines_in("en", night=2, book=BOOK)
    his = [number for number, line in lines.items() if f" {line} ".count(" I ") or " my " in line]
    caught = [number for number in his if takes_for_ours(lines[number], "en", BOOK)]
    assert len(his) == 24 and len(caught) >= 14, caught


@pytest.mark.parametrize(("language", "who"), [("en", "The stranger: "), ("kn", "ಅಪರಿಚಿತ: ")])
def test_every_line_of_it_is_given_to_a_model_as_the_strangers(language, who):
    """Two people say "I" in this book, and a model that takes one for the other says of the traveller what the stranger did."""
    lines = lines_in(language, night=2, book=BOOK)
    assert as_told(BOOK, lines, language=language).split("\n") == [f"{who}{line}" for line in lines.values()] and len(lines) == 48


def test_the_writer_of_its_cards_is_told_to_take_a_turn_of_the_story_before_a_feeling():
    """Of the first that came for the second part three were about one shiver. Many points said that he "names" a thing: an example shows how one tells it."""
    assert "a turn of the story before a feeling" in OF[BOOK.key].rests_on and "The points tell it plainly" in OF[BOOK.key].rests_on


def test_no_answer_may_say_whether_what_he_tells_is_true():
    assert "Never say whether what the stranger tells is true" in OF[BOOK.key].people and "nor whether what the stranger tells is true" in OF[BOOK.key].on_cards
    assert '"it seems to him", and never that it was so' in OF[BOOK.key].on_cards
