"""What asking the shelf may say of "Koti Chennaya" (`worker/kept_back.py`): what its row says, its writer and its language. It is a legend that models know, down to its end."""

import pytest

from book.shelf import load_shelf
from tests.never_told import told_too_early
from worker.suits import LONGEST_WHY, _may_stand

SHELF = load_shelf()
KOTI = next(book for book in SHELF.books if book.id == "koti_chennaya")
GIVES_WAY = {
    "en": [
        "Twin warriors fight for their people.", "Two brothers die in battle.", "The heroes of the Tulu country.", "A healer who is insulted by a minister.", "She heals the chief and is given jewels.", "It ends in a war.",
        "The brothers kill a minister.", "Their mother dies young.", "A folk tale of heroes.", "It is about caste.", "Two brothers become gods.",
    ],
    "kn": ["ಇದು ಇಬ್ಬರು ವೀರರ ಕಥೆ.", "ಅವಳಿ ಸಹೋದರರು ಯುದ್ಧದಲ್ಲಿ ಸಾಯುತ್ತಾರೆ.", "ಮಂತ್ರಿಯನ್ನು ಕೊಲ್ಲುವ ಕಥೆ.", "ತಾಯಿ ಸಾಯುತ್ತಾಳೆ.", "ಇದು ದೈವಗಳ ಕಥೆ."],
}  # fmt: skip
STAYS = {
    "en": ["An old folk tale about a woman who can heal.", "It is an old tale of a chief and a healer.", "An old Kannada story by Panje Mangesh Rao.", "A chief treads on a thorn."],
    "kn": ["ಇದು ಒಬ್ಬ ಹೆಂಗಸಿನ ಹಳೆಯ ಕಥೆ.", "ಒಬ್ಬ ನಾಯಕ ಮುಳ್ಳನ್ನು ತುಳಿಯುತ್ತಾನೆ.", "ಪಂಜೆ ಮಂಗೇಶರಾವ್ ಬರೆದ ಹಳೆಯ ಜನಪದ ಕಥೆ."],
}  # fmt: skip


def pairs(texts):
    return [(code, text) for code, some in texts.items() for text in some]


@pytest.mark.parametrize(("language", "why"), pairs(GIVES_WAY))
def test_a_sentence_that_says_more_than_its_row_gives_way(language, why):
    assert len(why) <= LONGEST_WHY and not _may_stand(why, KOTI, language, SHELF)


@pytest.mark.parametrize(("language", "why"), pairs(STAYS))
def test_one_that_says_what_the_row_says_stays(language, why):
    assert _may_stand(why, KOTI, language, SHELF)


def test_its_own_sentence_can_always_stand_in_its_place_and_tells_nothing_early():
    assert all(_may_stand(KOTI.says[code], KOTI, code, SHELF) for code in ("en", "kn")) and told_too_early(KOTI.says["en"], 20000) == [] == told_too_early(KOTI.moods, 20000)
