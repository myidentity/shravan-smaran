"""What code sees wrong with a letter that came back in another language, and what it must let pass. The Kannada is read by no reader."""

import pytest

from worker.letter import LETTER
from worker.letters import fault_of

SENT = "Shyam was shy at first."
CAME = "ಶ್ಯಾಮ್ ಮೊದಲು ನಾಚಿಕೊಂಡಿದ್ದ."


def into_kannada(came, sent=SENT, names=()):
    return fault_of(came, sent, "en", "kn", names)


def into_english(came, sent=CAME, names=()):
    return fault_of(came, sent, "kn", "en", names)


@pytest.mark.parametrize(
    ("sent", "came"),
    [
        (SENT, CAME),
        ("My mother was just like this too.", "ನನ್ನ ಅಮ್ಮನೂ ಹೀಗೆಯೇ ಇದ್ದರು."),
        ("My mother was just like this too.\nJust so ❤️", "ನನ್ನ ಅಮ್ಮನೂ ಹೀಗೆಯೇ ಇದ್ದರು.\nಹೀಗೆ ❤️"),
        ("Meera, you were right.", "ಮೀರಾ, ನೀನು ಹೇಳಿದ್ದು ಸರಿ."),
        ("Meera, you were right.", "Meera, ನೀನು ಹೇಳಿದ್ದು ಸರಿ."),
        ("Note: Shyam's mother was right.", "ಗಮನಿಸಿ: ಶ್ಯಾಮ್‌ನ ಅಮ್ಮ ಸರಿ."),
        ("Same!", "ನನಗೂ ಕೂಡ!"),
        ("I ate a mango with Ramesh.", "ನಾನು ರಮೇಶ್ ಜೊತೆ ಮಾವಿನ ಹಣ್ಣು ತಿಂದೆ."),
        ("It was a comfort 🇮🇳 👩‍👧", "ಆರಾಮ ಅನ್ನಿಸಿತು 🇮🇳 👩‍👧"),
        ("The king was kind.", "ಮಹಾರಾಜ ದಯಾಳು."),
        ("My grandmother told us the Ramayana.", "ನನ್ನ ಅಜ್ಜಿ ನಮಗೆ ರಾಮಾಯಣ ಹೇಳಿದರು."),
    ],
)
def test_a_letter_that_came_right_passes(sent, came):
    assert into_kannada(came, sent, ("Meera", "Ramesh")) is None


@pytest.mark.parametrize(
    ("sent", "came"),
    [
        (CAME, SENT),
        ("ನಿಖಿಲ್, ನೀನು ಹೇಳಿದ್ದು ಸರಿ.", "ನಿಖಿಲ್, you were right."),
        ("ನಿಖಿಲ್, ನೀನು ಹೇಳಿದ್ದು ಸರಿ.", "Nikhil, you were right."),
        ("Shyam ತುಂಬಾ ಒಳ್ಳೆಯವನು", "Shyam is very good"),
        ("ಮನಸ್ಸಿಗೆ ಆರಾಮವಾಯಿತು.", "My heart felt light."),
    ],
)
def test_and_so_does_one_into_english(sent, came):
    assert into_english(came, sent, ("ನಿಖಿಲ್",)) is None


@pytest.mark.parametrize("came", [None, "", " \n "])
def test_nothing_or_one_that_was_cut_off(came):
    assert into_kannada(came) == "nothing whole"


@pytest.mark.parametrize("came", [SENT, f" {SENT}\n", SENT.replace(" ", "  ")])
def test_the_same_text_given_back(came):
    assert into_kannada(came) == "not put into it"


def test_so_it_is_when_she_wrote_in_both_scripts():
    mixed = "Story ತುಂಬಾ touching ಆಗಿತ್ತು."
    assert into_english(mixed, mixed) == into_kannada(mixed, mixed) == "not put into it"


def test_no_letter_of_the_readers_script():
    assert into_kannada("Shyam modalu nachikondidda.") == "not put into it"
    assert into_english("ಶ್ಯಾಮ್ ನಾಚಿಕೊಂಡಿದ್ದ.") == "not put into it"


@pytest.mark.parametrize("letter", ["❤️", "108!", "Meera ❤️", "Shyam 108 😢", "Meera, Nikhil!"])
def test_a_letter_of_names_numbers_or_emoji_alone_may_come_back_as_it_was(letter):
    assert into_kannada(letter, letter, ("Meera", "Nikhil")) is None


def test_a_letter_with_a_word_beside_the_name_may_not():
    assert into_kannada("Meera, yes", "Meera, yes", ("Meera",)) == "not put into it"


@pytest.mark.parametrize("came", ["ಶ್ಯಾಮ್ నాచిಕೊಂಡಿದ್ದ.", "ಶ್ಯಾಮ್ ನಾಚಿಕೊಂಡಿದ್ದ, 很好."])
def test_letters_of_a_script_that_is_neither_hers_nor_the_readers(came):
    assert into_kannada(came) == "another script"


def test_letters_of_a_third_script_that_she_wrote_herself_may_stay():
    assert into_kannada("ಶ್ಯಾಮ್ नमस्ते ಎಂದ.", "Shyam said नमस्ते.") is None


@pytest.mark.parametrize(
    "came",
    [
        "ಅವನು ಮೊದಲು ನಾಚಿಕೊಂಡಿದ್ದ.",  # gone
        "ರಾಮ ಮೊದಲು ನಾಚಿಕೊಂಡಿದ್ದ.",  # another in its place
        "ಶ್ಯಾಮ್ ಮತ್ತು ಸಾವಿತ್ರಿ ನಾಚಿಕೊಂಡಿದ್ದರು.",  # one too many
        "ಶ್ಯಾಮ್ ಮತ್ತು Savitri ನಾಚಿಕೊಂಡಿದ್ದರು.",  # the same in the other spelling
    ],
)
def test_a_name_of_the_story_that_is_gone_or_one_too_many(came):
    assert into_kannada(came) == "names"


def test_a_name_counts_in_either_spelling():
    assert into_kannada("Shyam ಮೊದಲು ನಾಚಿಕೊಂಡಿದ್ದ.") is None and into_english("ಶ್ಯಾಮ್ was shy at first.") is None
    assert into_english("He was shy at first.") == "names" and into_english("Shyam and Ram were shy at first.") == "names"


def test_more_than_twice_as_long_as_hers_and_forty_letters_more():
    sent, most = "It was good, I liked it.", 2 * 24 + 40
    assert len(sent) == 24
    assert into_kannada("ಅ" * most, sent) is None and into_kannada("ಅ" * (most + 1), sent) == "too long"


def test_the_task_given_back_is_no_letter_however_long_hers_is():
    task = LETTER.format(source="Kannada", target="English", names="")
    long_one = "ತುಂಬಾ ಚೆನ್ನಾಗಿತ್ತು. " * 25
    assert len(task) < 2 * len(long_one) + 40, "its length alone does not tell"
    assert into_english(task, long_one) == "the task"
    assert into_english(" ".join(task.split()), long_one) == "the task"
