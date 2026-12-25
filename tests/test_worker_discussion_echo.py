"""Svaram speaks one language, and a microphone beside a loudspeaker listens in another: its own words are still nobody's remark."""

import pytest

from worker.discussion.echo import what_is_theirs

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
