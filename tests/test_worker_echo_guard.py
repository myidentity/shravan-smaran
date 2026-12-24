"""The echo guard: Svaram's own words that come back through a loudspeaker are taken out, a person's are kept."""

import pytest

from worker.echo_guard import what_is_hers

ENGLISH = (
    "Shyam found a brass key under the old stone near the well. He hid it beneath the mat, and that night his mother "
    "saw that somebody had moved it, but she said nothing to him."
)
KANNADA = (
    "ಶ್ಯಾಮನಿಗೆ ಹಳೆಯ ಕಲ್ಲಿನ ಕೆಳಗೆ ಒಂದು ಹಿತ್ತಾಳೆಯ ಕೀಲಿ ಸಿಕ್ಕಿತು. ಅವನು ಅದನ್ನು ಚಾಪೆಯ ಕೆಳಗೆ ಬಚ್ಚಿಟ್ಟ. "
    "ಆ ರಾತ್ರಿ ಯಾರೋ ಅದನ್ನು ಸರಿಸಿದ್ದಾರೆ ಎಂದು ತಾಯಿ ನೋಡಿದಳು, ಆದರೆ ಅವಳು ಮಗನಿಗೆ ಏನೂ ಹೇಳಲಿಲ್ಲ, ಸುಮ್ಮನೆ ನಕ್ಕಳು."
)

# The last words of each answer as a restless microphone hands them back, one short stretch after another.
ENGLISH_PIECES = [
    "and that night", "his mother", "saw that", "somebody had moved it", "but", "but she said", "said nothing",
    "nothing", "to him.",
]
KANNADA_PIECES = [
    "ಆ ರಾತ್ರಿ ಯಾರೋ", "ಅದನ್ನು ಸರಿಸಿದ್ದಾರೆ", "ಎಂದು ತಾಯಿ", "ನೋಡಿದಳು", "ಆದರೆ ಅವಳು", "ಮಗನಿಗೆ", "ಏನೂ ಹೇಳಲಿಲ್ಲ", "ಸುಮ್ಮನೆ", "ನಕ್ಕಳು."
]


@pytest.mark.parametrize("said", [ENGLISH, KANNADA])
def test_a_whole_answer_that_comes_back_leaves_nothing(said):
    assert len(said.split()) >= 25
    assert what_is_hers(said, said) == ""
    assert what_is_hers(said.lower().replace(".", "").replace(",", ""), said) == ""


@pytest.mark.parametrize("piece", ENGLISH_PIECES)
def test_the_last_words_in_nine_pieces_leave_nothing(piece):
    assert what_is_hers(piece, ENGLISH) == ""


@pytest.mark.parametrize("piece", KANNADA_PIECES)
def test_the_last_kannada_words_in_nine_pieces_leave_nothing(piece):
    assert what_is_hers(piece, KANNADA) == ""


@pytest.mark.parametrize(
    "right, misheard",
    [("found", "round"), ("brass", "glass"), ("well", "bell"), ("mat", "map"), ("Shyam", "Sham"), ("him", "them")],
)
def test_the_answer_with_one_word_misheard_leaves_nothing(right, misheard):
    heard = ENGLISH.replace(right, misheard, 1)
    assert heard != ENGLISH
    assert what_is_hers(heard, ENGLISH) == ""


@pytest.mark.parametrize(
    "right, misheard", [("ಕೀಲಿ", "ಕಲಿ"), ("ಶ್ಯಾಮನಿಗೆ", "ಶಾಮನಿಗೆ"), ("ರಾತ್ರಿ", "ಖಾತ್ರಿ"), ("ನಕ್ಕಳು", "ಮಕ್ಕಳು")]
)
def test_the_kannada_answer_with_one_word_misheard_leaves_nothing(right, misheard):
    heard = KANNADA.replace(right, misheard, 1)
    assert heard != KANNADA
    assert what_is_hers(heard, KANNADA) == ""


def test_a_word_heard_as_two_or_two_as_one_leaves_nothing():
    assert what_is_hers("some body had moved it but she said nothing", ENGLISH) == ""
    assert what_is_hers("he hidit beneath the mat and that night", ENGLISH) == ""


@pytest.mark.parametrize(
    "hers, said",
    [
        ("Who was her father?", ENGLISH),
        ("Who was her father?", "Shyam's mother wept, because he was her father and she had not seen him for a year."),
        ("ಅವಳ ತಂದೆ ಯಾರು?", KANNADA),
        ("ಅವಳು ಯಾಕೆ ಏನೂ ಹೇಳಲಿಲ್ಲ?", KANNADA),
        ("Why?", ENGLISH),
        ("Wait.", ENGLISH),
        ("What did his mother say?", ENGLISH),
        ("Did he hide the key?", ENGLISH),
    ],
)
def test_what_a_person_says_over_the_answer_is_kept_whole(hers, said):
    assert what_is_hers(hers, said) == hers


def test_a_question_said_into_the_echo_is_left_without_the_echo():
    heard = "He hid it beneath the mat who was her father and that night his mother saw"
    assert what_is_hers(heard, ENGLISH) == "who was her father"
    assert what_is_hers("Why? He hid it beneath the mat, and that night", ENGLISH) == "Why?"


def test_a_kannada_question_said_into_the_echo_is_left_without_the_echo():
    heard = "ಅವನು ಅದನ್ನು ಚಾಪೆಯ ಕೆಳಗೆ ಬಚ್ಚಿಟ್ಟ ಅವಳ ತಂದೆ ಯಾರು"
    assert what_is_hers(heard, KANNADA) == "ಅವಳ ತಂದೆ ಯಾರು"


def test_the_same_words_in_another_order_are_hers():
    assert what_is_hers("the mat beneath it hid he", ENGLISH) == "the mat beneath it hid he"


def test_nothing_was_said_so_everything_is_hers():
    assert what_is_hers("Shyam found a brass key", "") == "Shyam found a brass key"
    assert what_is_hers("", ENGLISH) == ""


def test_known_weak_spot_words_that_svaram_is_just_saying_are_not_heard():
    """A person who says ONLY words of the running answer cannot be told from its echo. The buttons always work."""
    assert what_is_hers("the brass key?", "Shyam found the brass key.") == ""


def test_known_weak_spot_a_question_that_repeats_four_words_of_the_answer_loses_them():
    """Four of Svaram's words in a row are taken for its echo, also when a person repeats them in a question."""
    assert what_is_hers("Why did he hide it beneath the mat?", ENGLISH) == "Why did"
