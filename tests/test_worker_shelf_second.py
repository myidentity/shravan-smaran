"""What asking the shelf may say of "The Hungry Stones" (`worker/kept_back.py`): its kind, its writer, its language, and what its row says of it. The row's moods hold more, for by them the book is found, and a
model that writes why it suits has them before it. "It is a ghost story and a love story set in an old palace" is what it once wrote."""

import dataclasses
import hashlib

import pytest

from book.shelf import load_shelf
from tests.never_told import told_too_early
from tests.shelf_stand_ins import chose, held
from tests.test_never_told_second import SAID_OTHERWISE, TOLD_FROM_A_LINE_ON
from tests.test_worker_shelf_suits import FIVE, ROWS, SHELF, scene  # noqa: F401
from worker import kept_back, suits
from worker.suits import LONGEST_WHY, _may_stand

KEY = "hungry_stones"
STONES = ROWS[KEY]
A_GHOST = "A love story with a ghost in it"

GIVES_WAY = {
    "en": [
        "It is a ghost story and a love story set in an old palace.",  # as it came, in two of three runs
        "A love story with a ghost in it.", "An old palace with a ghost in it.", "You meet a long dead princess in its halls.", "Its walls will not let him go.", "The palace is alive, and it is hungry.", "A dream of a face from another century.",
        "Something walks there at night.", "It breaks your heart at the last page.", "Nobody has ever left it in his right mind.", "A tale of longing.", "The man in the palace is not by himself.",
    ],
    "kn": [
        "ಇದು ದೆವ್ವದ ಪ್ರೇಮಕಥೆಯನ್ನು ಹೇಳುತ್ತದೆ.", "ಇದು ದೆವ್ವ ಇರುವ ಒಂದು ಪ್ರೇಮಕಥೆಯನ್ನು ಹೇಳುತ್ತದೆ.",  # as they came
        "ಹಳೆಯ ಅರಮನೆಯಲ್ಲಿ ಒಬ್ಬ ಸುಂದರಿ ಇದ್ದಾಳೆ.", "ಅರಮನೆಯಲ್ಲಿ ಒಂದು ದೆವ್ವ ಇದೆ.", "ಆ ಅರಮನೆ ಅವನನ್ನು ಬಿಡುವುದಿಲ್ಲ.", "ಅಲ್ಲಿ ಯಾರೋ ಇದ್ದಾರೆ.", "ಕಥೆಯ ಕೊನೆಯಲ್ಲಿ ಅವನಿಗೆ ಹುಚ್ಚು ಹಿಡಿಯುತ್ತದೆ.", "ಕಳೆದುಹೋದ ಕಾಲದ ಒಂದು ಕನಸು.",
    ],
}  # fmt: skip
STAYS = {
    "en": [
        "A ghost story in an old palace.", "A palace at night.", "An eerie story, as you asked.", "This is a short ghost story by Rabindranath Tagore.", "Rabindranath Tagore wrote it, so it is something by Tagore.", "A tale of a tax collector who moves alone into an old palace.",
        "It is also by Rabindranath Tagore, matching your wish for something by him.",
    ],
    "kn": ["ಇದು ಹಳೆಯ ಅರಮನೆಯ ಒಂದು ದೆವ್ವದ ಕಥೆ.", "ರವೀಂದ್ರನಾಥ ಟ್ಯಾಗೋರ್ ಬರೆದ ಹಳೆಯ ಅರಮನೆಯ ಕಥೆ ಇದರಲ್ಲಿ ಇದೆ.", "ಇದು ಟ್ಯಾಗೋರ್ ಅವರು ಬರೆದ ಸಣ್ಣ ಕಥೆ."],
}  # fmt: skip


def pairs(texts):
    return [(code, text) for code, some in texts.items() for text in some]


@pytest.mark.parametrize(("language", "why"), pairs(GIVES_WAY))
def test_a_sentence_that_says_more_than_the_kind_and_the_row_gives_way(language, why):
    assert len(why) <= LONGEST_WHY and not _may_stand(why, STONES, language, SHELF)


@pytest.mark.parametrize(("language", "why"), pairs(STAYS))
def test_one_that_names_the_kind_the_writer_or_what_the_row_says_stays(language, why):
    assert _may_stand(why, STONES, language, SHELF)


def test_the_rows_own_moods_said_back_give_way_and_its_own_sentence_does_not():
    for part in ("a love story", "a long lost beauty"):
        assert part in STONES.moods and not _may_stand(f"It is {part}, in an old palace.", STONES, "en", SHELF), part
    for code in ("en", "kn"):
        assert _may_stand(STONES.says[code], STONES, code, SHELF)
    assert told_too_early(STONES.says["en"], 10000) == []


def test_nothing_that_stands_on_the_lists_of_the_book_can_be_said_of_it_on_the_shelf():
    """Each of the ways in which the lists are tried, for what is told by no line here and for what the part tells later than its first."""
    said = [text for _, text in SAID_OTHERWISE] + [text for _, _, text in TOLD_FROM_A_LINE_ON]
    assert len(said) > 45 and [text for text in said if _may_stand(text, STONES, "en", SHELF)] == []


# The whole road


@pytest.mark.parametrize(
    ("language", "asks", "wrote"),
    [("en", A_GHOST, "It is a ghost story and a love story set in an old palace."), ("kn", "A ghost, in love", "ಇದು ದೆವ್ವದ ಪ್ರೇಮಕಥೆಯನ್ನು ಹೇಳುತ್ತದೆ.")],
)
async def test_the_rows_sentence_stands_in_its_place_the_book_is_found_all_the_same_and_no_model_is_asked_about_what_gave_way(scene, language, asks, wrote):  # noqa: F811
    writings = [chose((KEY, wrote))] if language == "en" else [chose((KEY, wrote))] * 2
    one = scene(*writings, checks=[held(**{KEY: 0.9})])
    [book] = await one.asks(asks, language)
    assert (book.id, book.why, book.wrote) == (KEY, STONES.says[language], wrote)
    assert list(one.sarvam.asked_to_check[0]["questions"]) == [f"kind_{KEY}"]
    assert next(row for row in one.given["books"] if row["id"] == KEY)["moods"] == STONES.moods, "by them it is found"


async def test_a_sentence_in_kannada_is_looked_at_as_it_is_shown(scene):  # noqa: F811
    """Unlike an answer of Svaram's it was never in English: the model writes it in her language, code looks at it there, and the check is asked about it there."""
    why = "ಇದು ಹಳೆಯ ಅರಮನೆಯ ಒಂದು ದೆವ್ವದ ಕಥೆ."
    one = scene(chose((KEY, why)), chose((KEY, why)), checks=[held(**{KEY: 0.9})])
    [book] = await one.asks("ದೆವ್ವದ ಕಥೆ", "kn")
    assert (book.why, book.wrote) == (why, None) and f'in Kannada: "{why}"' in one.sarvam.asked_to_check[0]["questions"][f"why_{KEY}"]["instructions"]


# Every other book, and every request


def test_of_every_other_book_anything_may_stand_that_its_row_says():
    assert list(kept_back.OF) == [KEY, "koti_chennaya"] and all(set(one) == {"en", "kn", "hi"} for one in kept_back.OF.values()) and len(SHELF.books) == 21
    for book in SHELF.books:
        if book.id not in kept_back.OF:
            for language, some in GIVES_WAY.items():
                assert [why for why in some if not _may_stand(why, book, language, SHELF)] == [], book.id


def test_no_request_to_a_model_is_another_one_than_before():
    """The fingerprint was taken of the code before a word was kept back, and before the third book had its row: without that one it is still the same."""
    rows = {book.id: book for book in load_shelf().books if book.id != "koti_chennaya"}
    assert len(rows) == 20
    asked = [suits.asked_to_choose(rows, A_GHOST, A_GHOST if code != "en" else None, code) for code in ("en", "kn")] + [suits._state(rows.values(), code) for code in ("en", "kn")]
    asked += [suits.HOLDS, suits.OF_THAT_KIND, suits.INTO_ENGLISH, suits.shape_of(rows)]
    assert hashlib.sha256(repr(asked).encode()).hexdigest()[:16] == "215dbfc5944fe55d"


def test_a_book_of_which_words_are_kept_back_says_nothing_in_a_language_for_which_none_are_written_down():
    assert kept_back.tells_too_much("ഒരു കഥ.", KEY, "ml") and not kept_back.tells_too_much("ഒരു കഥ.", "godaan", "ml")
    assert dataclasses.is_dataclass(kept_back.OnlyThis) and KEY in FIVE
