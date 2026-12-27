"""Nobody and nothing of the second milestone is Svaram's own or the listener's: by which words an answer shows it, and what a card is made of."""

import re

import pytest

from book.books import BOOKS
from book.night import lines_of_the_book
from tests.never_told import told_too_early
from tests.test_words_alone import words_of
from worker.of_a_book import from_english, of, takes_for_ours

BOOK = BOOKS["koti_chennaya"]


@pytest.mark.parametrize(
    ("language", "text"),
    [
        ("en", "The minister snatched your ball."), ("en", "Our oxen went down into his field."), ("en", "My uncle brought them up."), ("en", "He broke your coconut on a stone."), ("en", "We ploughed on the same day."), ("en", "We won the game."),
        ("en", "He came to your house."), ("en", "I sent four oxen."), ("kn", "ಅವನು ನಿಮ್ಮ ಚೆಂಡನ್ನು ಕಸಿದುಕೊಂಡನು."), ("kn", "ನಮ್ಮ ಎತ್ತುಗಳು ಅವನ ಗದ್ದೆಗೆ ಇಳಿದವು."), ("kn", "ನಿಮ್ಮ ತೆಂಗಿನಕಾಯಿಯನ್ನು ಅವನು ಒಡೆದನು."), ("kn", "ನಮ್ಮ ಮಾವ ಅವರನ್ನು ಸಾಕಿದನು."),
        ("kn", "ಅವನು ನಮ್ಮ ಕಂಬುಳಕ್ಕೆ ಬಂದನು."),
    ],
)  # fmt: skip
def test_an_answer_that_makes_something_of_the_story_ours_is_seen(language, text):
    assert takes_for_ours(text, language, BOOK)


@pytest.mark.parametrize(
    ("language", "text"),
    [
        ("en", "The minister snatched the brothers' ball."), ("en", "Koti said, “Sir! Ask for a lucky day for our Kambula too.”"), ("en", "Their oxen went down into his field."), ("en", "You asked about the field: it is at Anilaje."),
        ("kn", "ಮಂತ್ರಿಯು ಅವರ ಚೆಂಡನ್ನು ಕಸಿದುಕೊಂಡನು."), ("kn", "ಕೋಟಿಯು “ನಮ್ಮ ಕಂಬುಳಕ್ಕೂ ಮುಹೂರ್ತ ಕೇಳಿಬಿಡಿ” ಎಂದನು."), ("kn", "ಅವರ ಎತ್ತುಗಳು ಅವನ ಗದ್ದೆಗೆ ಇಳಿದವು."), ("kn", "ಚೆನ್ನಯನು ಮನೆ ಮನೆಗೆ ಹೋದನು."),
    ],
)  # fmt: skip
def test_one_that_names_them_or_says_their_own_words_is_not(language, text):
    assert takes_for_ours(text, language, BOOK) is None


def test_whoever_wrote_it_so_is_told_the_names_of_both_milestones():
    said = of(BOOK).once_more.format(said="your field", language="English")
    assert all(name in said for name in ("Deyi", "the Ballala", "the minister", "Koti", "Chennaya", "Sayina Baidya")) and told_too_early(said, 20088) == []


def test_what_is_put_into_kannada_is_given_the_words_of_the_fields():
    """Without them "plough" came as a word that is none, and the machine read a hanging out of it."""
    given = from_english(words_of("kn")["svaram"], BOOK)["words"]
    words = {english: (theirs, found) for english, theirs, found in given}
    kannada = " ".join(lines_of_the_book("kn", book=BOOK).values())
    assert {"plough", "sow", "ox", "bank", "astrologer", "uncle"} <= set(words) and all(re.search(words[one][1], kannada) for one in ("plough", "sow", "ox", "bank", "astrologer", "uncle"))
    for text in ("He ploughs his field.", "They sowed on one day.", "He beats the oxen."):
        assert [english for english, *_ in given if re.search(rf"\b{english}", text)] in (["plough"], ["sow"], ["ox"])
    assert not [english for english, *_ in given if re.search(rf"\b{english}", "The Ballala of Padumale was well again.", re.IGNORECASE)]


def test_a_kambula_that_is_finished_is_one_that_was_ploughed():
    """Refused twice for want of the word: "saw the Billavas' Kambula finished ploughing"."""
    [found] = [found for english, _, found in from_english(words_of("kn")["svaram"], BOOK)["words"] if english == "plough"]
    assert re.search(found, "ಬಿಲ್ಲವರ ಕಂಬುಳ ಮುಗಿದಿರುವುದನ್ನು ನೋಡಿದನು.") and re.search(found, "ಅವನು ಉಳುಮೆ ಮಾಡಿದನು.") and not re.search(found, "ಅವನು ನೇಡುವ ದಿನ ಕಂಬುಳ.")


@pytest.mark.parametrize("key", [key for key in BOOKS if key != "koti_chennaya"])
def test_no_other_books_answers_are_given_them(key):
    given = from_english(words_of("kn")["svaram"], BOOKS[key])
    assert not {"plough", "sow", "ox", "bank", "astrologer", "uncle"} & {row[0] for rows in given.values() if isinstance(rows, list) for row in rows}


def test_whoever_writes_the_cards_is_shown_what_a_plain_point_is():
    assert '"The bearers carried the palanquin."' in of(BOOK).on_cards and 'never "the lines" or "the story"' in of(BOOK).on_cards


def test_whoever_writes_them_is_told_what_let_most_of_the_first_ones_fall():
    """Of 24 cards five fell for a "why" that no line answers, five for a title without room, and most had five or six points."""
    told = of(BOOK).rests_on
    assert "ask why only where a line gives the reason" in told and "Two points, or three, and no more" in told and "at most 28 letters" in told and "{lines}" in told
    assert 'Say "the brothers", "the minister", "the chief" there' in told and "at most 80 letters" in told, "with the two names a title has no room left"


def test_no_card_is_made_of_an_insult_a_spell_or_a_death():
    told = of(BOOK).on_cards
    assert "Make no card of what the minister shouts at Deyi, nor of who she is by birth" in told and "nor of anybody's death, nor of a spell" in told and told_too_early(told, 20088) == []


def test_in_the_storytellers_own_lines_nobody_says_i():
    """So a word of ours in an answer never comes from there."""
    english, speech = lines_of_the_book("en", book=BOOK), False
    for number, line in english.items():
        opened = speech
        for character in line:
            speech = character == "“" or speech and character != "”"
        if not opened and "“" not in line:
            assert takes_for_ours(line, "en", BOOK) is None, number
