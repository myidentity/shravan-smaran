"""What the models write in a discussion comes in several forms, and names come misheard: how both are read."""

import pytest

from worker.discussion.names import put_names_right, story_names
from worker.discussion.rows import answer_in, sentences_in, without_opening

BOTH = ("en", "kn")
MAT, MAT_KN = "He hid it under the mat.", "ಅದನ್ನು ಚಾಪೆಯ ಕೆಳಗೆ ಬಚ್ಚಿಟ್ಟ."
KEY, KEY_KN = "Shyam found a key.", "ಶ್ಯಾಮನಿಗೆ ಕೀಲಿ ಸಿಕ್ಕಿತು."


@pytest.mark.parametrize(
    "written",
    [
        f"en\t{MAT}\nkn\t{MAT_KN}",
        f"{MAT}\nen\t{MAT}\nkn\t{MAT_KN}",
        f"{MAT} en\t{MAT} kn\t{MAT_KN}",
        f"{MAT}\t{MAT_KN}",
        f"{MAT}\n{MAT_KN}",
        f"kn\t{MAT_KN}\nen\t{MAT}",
        f"en: {MAT}\nkn: {MAT_KN}",
    ],
)
def test_an_answer_is_read_in_every_form_that_was_seen(written):
    assert answer_in(written, BOTH) == {"en": MAT, "kn": MAT_KN}


@pytest.mark.parametrize(
    "written, there",
    [
        (f"en\t{MAT}", {"en"}),
        ("", set()),
        (f"en\t{MAT}\nkn\t{MAT}", {"en"}),
        (f"en\t{MAT}\nkn\tಅದನ್ನು mat ಕೆಳಗೆ ಬಚ್ಚಿಟ್ಟ.", {"en"}),  # Latin letters in the Kannada
        (f"en\t{MAT}\nkn\tಅದನ್ನು ಚಾpeಯ ಕೆಳಗೆ.", {"en"}),
        (f"en\t{MAT_KN}\nkn\t{MAT_KN}", {"kn"}),
    ],
)
def test_a_row_that_is_missing_or_not_in_its_script_is_not_there(written, there):
    assert set(answer_in(written, BOTH)) == there


def test_only_the_languages_that_were_asked_for_are_read():
    assert answer_in(f"en\t{MAT}\nkn\t{MAT_KN}", ("en",)) == {"en": MAT}
    assert answer_in(MAT, ("en",)) == {"en": MAT}


def test_an_answer_of_a_fixed_word_is_given_back_as_that_word():
    assert answer_in("en\tNOT_TOLD\nkn\tNOT_TOLD", BOTH) == {"en": "NOT_TOLD", "kn": "NOT_TOLD"}
    assert answer_in("NOT_TOLD", BOTH) == {"en": "NOT_TOLD", "kn": "NOT_TOLD"}
    assert answer_in(f"en\tPRIVATE\nkn\t{MAT_KN}", BOTH) == {"en": "PRIVATE", "kn": "PRIVATE"}


def test_a_fixed_word_hung_on_an_answer_is_taken_off():
    assert answer_in(f"en\t{MAT} NOT_TOLD\nkn\t{MAT_KN} NOT_TOLD", BOTH) == {"en": MAT, "kn": MAT_KN}


@pytest.mark.parametrize(
    "written",
    [
        f"1\ten\t{MAT}\n1\tkn\t{MAT_KN}\n2\ten\t{KEY}\n2\tkn\t{KEY_KN}",
        f"1\t{MAT}\t{MAT_KN}\n2\t{KEY}\t{KEY_KN}",
        f"1.\t{MAT}\t{MAT_KN}\n2.\t{KEY}\t{KEY_KN}",
        f"1\ten\t{MAT}\tkn\t{MAT_KN}\n2\ten\t{KEY}\tkn\t{KEY_KN}",
        f"1\nen\t{MAT}\nkn\t{MAT_KN}\n2\nen\t{KEY}\nkn\t{KEY_KN}",
        f"Here it is.\n1\ten\t{MAT}\n1\tkn\t{MAT_KN}\n\n2\ten\t{KEY}\n2\tkn\t{KEY_KN}",
        f"1\ten\t{MAT}\n2\ten\t{KEY}\n1\tkn\t{MAT_KN}\n2\tkn\t{KEY_KN}",
        f"1\tEN\t{MAT}\n1\tKN\t{MAT_KN}\n2\tEN\t{KEY}\n2\tKN\t{KEY_KN}",
        f"1\t1\ten\t{MAT}\n1\t2\tkn\t{MAT_KN}\n2\t3\ten\t{KEY}\n2\t4\tkn\t{KEY_KN}",
    ],
)
def test_the_sentences_of_a_fact_are_read_in_every_form_that_was_seen(written):
    assert sentences_in(written, BOTH) == {1: {"en": MAT, "kn": MAT_KN}, 2: {"en": KEY, "kn": KEY_KN}}


def test_a_number_inside_a_sentence_begins_no_new_one():
    written = "1\ten\tThe book has it as 108 rounds.\n2\ten\t3 days pass."
    assert sentences_in(written, ("en",)) == {1: {"en": "The book has it as 108 rounds."}, 2: {"en": "3 days pass."}}


@pytest.mark.parametrize(
    "sentence, rest",
    [
        ("The book has it as malaria.", "Malaria."),
        ("The book has it as 'let them laugh'.", "'Let them laugh'."),
        ("The book has it as: 108 rounds.", "108 rounds."),
        ("In the book it is malaria.", "In the book it is malaria."),
        ("The book has it as.", ""),
        ("The book has it as", ""),
    ],
)
def test_a_first_sentence_without_the_words_it_begins_with(sentence, rest):
    assert without_opening(sentence, "The book has it as") == rest


NAMES = story_names()
EVERYDAY = frozenset({"ran", "sit", "same", "sham"})


@pytest.mark.parametrize(
    "heard, right",
    [
        ("Sham was eight.", "Shyam was eight."),
        ("I think siam cried.", "I think Shyam cried."),
        ("Shyama's mother was ill.", "Shyam's mother was ill."),
        ("Bhawrao came home.", "Bhaurao came home."),
        ("Shiam hid the key.", "Shyam hid the key."),
        ("Then Yashodha laughed.", "Then Yashoda laughed."),
        ("They lived in Palgadh.", "They lived in Palgad."),
        ("I like Bhao.", "I like Bhau."),
        ("He read of Rama.", "He read of Ram."),
    ],
)
def test_a_misheard_name_is_put_right(heard, right):
    assert put_names_right(heard, NAMES, EVERYDAY) == right


@pytest.mark.parametrize(
    "said",
    [
        "Shyam called Bhau, and Bhaurao came.",
        "Ran to his mother, he did.",
        "Jam was all he ate.",
        "We sit and talk of the same thing.",
        "My uncle Sam had malaria.",
        "It was a sham.",
        "His mother was ill with malaria.",
    ],
)
def test_other_words_stay_as_they_are(said):
    assert put_names_right(said, NAMES, EVERYDAY) == said


def test_a_member_whose_name_is_like_one_of_the_story_keeps_it():
    assert put_names_right("Savitra said so, and Rama too.", NAMES, EVERYDAY, leave=("Savitra", "Rama K")) == "Savitra said so, and Rama too."


def test_the_names_are_the_people_and_places_of_the_book():
    assert {"Shyam", "Bhaurao", "Palgad", "Shrikrishna"} <= set(NAMES) and "Jyeshtha" not in NAMES
