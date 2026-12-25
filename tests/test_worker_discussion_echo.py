"""Svaram speaks one language, and a microphone beside a loudspeaker listens in another: its own words are still nobody's remark."""

import pytest

from worker.discussion.echo import is_in_other_letters, what_is_theirs

EN = "The book has it as Shyam's mother was ill with malaria. Shyam's mother was too dizzy to walk around the tree."
KN = "ಪುಸ್ತಕದಲ್ಲಿ ಶ್ಯಾಮ್‌ನ ತಾಯಿಗೆ ಮಲೇರಿಯಾ ಜ್ವರವಿತ್ತು. ಶ್ಯಾಮ್‌ನ ತಾಯಿಗೆ ಸ್ವಲ್ಪ ನಡೆದರೂ ತಲೆತಿರುಗುತ್ತಿತ್ತು."


@pytest.mark.parametrize(
    "heard, said",
    [
        ("ದಿ ಬುಕ್ ಹ್ಯಾಸ್ ಇಟ್ ಆಸ್ ಶ್ಯಾಮ್ಸ್ ಮದರ್ ವಾಸ್ ಇಲ್ ವಿತ್ ಮಲೇರಿಯಾ", EN),
        ("ಟೂ ಡಿಜ್ಜಿ ಟು ವಾಕ್ ಅರೌಂಡ್ ದ ಟ್ರೀ", EN),
        ("Shyamna tayige malaria jwaravittu", KN),
        ("swalpa nadedaru tale tiruguttittu", KN),
        ("the book has it as Shyam's mother was ill", EN),  # in the same language, as ever
    ],
)
def test_svarams_words_in_other_letters_are_an_echo(heard, said):
    assert what_is_theirs(heard, said) == ""


@pytest.mark.parametrize(
    "heard, said",
    [
        ("ಅವಳಿಗೆ ಸಹಾಯ ಮಾಡೋಕೆ ಮಗಳು ಯಾರೂ ಇರಲಿಲ್ವಾ?", EN),
        ("ನನಗೇನೋ ಶ್ಯಾಮ ಸೋಮಾರಿ ಅನ್ಸುತ್ತೆ, ಸುಸ್ತಾಗಿರೋ ಹಾಗೆ ಕಾಣಲ್ಲ.", EN),
        ("ಹೌದು", EN),
        ("ಇಲ್ಲ, ಬೇಡ", EN),
        ("He is scared that the other children will make fun of him.", KN),
        ("No, wait.", KN),
        ("ದಿ ಬುಕ್ ಹ್ಯಾಸ್ ಇಟ್ ಆಸ್ ಶ್ಯಾಮ್ಸ್ ಮದರ್", ""),
        ("I liked the well.", EN),
    ],
)
def test_what_a_person_says_meanwhile_stays_theirs(heard, said):
    assert what_is_theirs(heard, said) == heard


@pytest.mark.parametrize(
    "english, kannada, only_its_letters",
    [
        ("The Savitri vow was about to begin.", "ಪುಸ್ತಕದಲ್ಲಿ ದಿ ಸವಿತ್ರಿ ವೌ ವಾಸ್ ಅಬೌಟ್ ಟು ಬಿಗಿನ್ ಎಂಬುದು ಇದೆ.", True),  # so a model has written
        ("Shyam's mother was ill with malaria at that time.", "ಆ ಸಮಯದಲ್ಲಿ ಶ್ಯಾಮ್‌ನ ತಾಯಿಗೆ ಮಲೇರಿಯಾ ಜ್ವರವಿತ್ತು.", False),
        ("Her in-laws had named her Yashoda.", "ಅವಳ ಅತ್ತೆಯವರು ಅವಳಿಗೆ ಯಶೋದೆ ಎಂದು ಹೆಸರಿಟ್ಟಿದ್ದರು.", False),
        ("Malaria.", "ಮಲೇರಿಯಾ.", False),
    ],
)
def test_english_in_kannada_letters_is_no_kannada(english, kannada, only_its_letters):
    assert is_in_other_letters(english, kannada) is only_its_letters
