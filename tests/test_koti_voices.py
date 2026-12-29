"""Who speaks each line of the third book's first milestone, and in which voice: the chief, Deyi, three visitors, the lady of the house and the minister. Of the second: `test_koti_two_voices.py`."""

import json
from collections import Counter

import pytest

from book.books import BOOKS
from book.night import lines_in, numbers_of
from book.record import voices_of
from book.sarvam import Plain
from book.speaks import load_speaks, speaks_file
from book.voices import TELLER, load_voices
from worker.open_evening.voices import VOICES as OF_THE_EVENING

BOOK = BOOKS["koti_chennaya"]
VOICES = load_voices(BOOK)
LANGUAGES = ("en", "kn", "hi")
TEXTS = {language: lines_in(language, book=BOOK) for language in LANGUAGES}
SPEAKS = load_speaks(speaks_file(1, BOOK.folder), numbers_of(1, book=BOOK), VOICES, TEXTS)
LINES_OF = {"chief": 19, "deyi": 12, "second_visitor": 4, "minister": 4, "first_visitor": 3, "lady": 2, "third_visitor": 1}


def who_speaks(number):
    row = SPEAKS[number]
    return {row} if isinstance(row, str) else {who for pieces in row.values() for who, _ in pieces} - {TELLER}


def test_seven_speak_beside_the_storyteller_in_45_of_the_88_lines():
    assert Counter(who for number in SPEAKS for who in who_speaks(number)) == LINES_OF and len(SPEAKS) == 45
    assert list(VOICES)[:8] == [TELLER, "chief", "deyi", "lady", "minister", "first_visitor", "second_visitor", "third_visitor"] and set(LINES_OF) == set(list(VOICES)[1:8])


@pytest.mark.parametrize("language", LANGUAGES)
def test_in_every_line_somebody_reads_every_letter_in_the_order_of_the_line(language):
    read = voices_of(BOOK, 1, 1, language, TEXTS[language])
    assert all("".join("".join(words for _, words in pieces).split()) == "".join(TEXTS[language][number].split()) for number, pieces in read.items())
    assert set(voice for pieces in read.values() for voice, _ in pieces) == {VOICES[who] for who in (TELLER, *LINES_OF)}, "nobody of the second milestone reads here"


@pytest.mark.parametrize("language", LANGUAGES)
def test_a_line_that_is_cut_has_its_pieces_in_every_language(language):
    """Without them the storyteller reads the whole line, the chief's words too, and nothing says so."""
    cut = [number for number, row in SPEAKS.items() if not isinstance(row, str)]
    assert len(cut) == 25 and [number for number in cut if language not in SPEAKS[number]] == []
    assert [number for number in cut if [who for who, _ in SPEAKS[number][language] if who != TELLER] != [who for who, _ in SPEAKS[number]["kn"] if who != TELLER]] == []


def test_the_minister_shouts_four_lines_and_deyi_answers_him():
    assert [number for number in SPEAKS if "minister" in who_speaks(number)] == [20076, 20077, 20078, 20079]
    assert who_speaks(20081) == who_speaks(20082) == {"deyi"} and 20080 not in SPEAKS


def test_what_nobody_is_named_for_stays_the_storytellers():
    """The sentence about Deyi that reaches the chief's ear, and the blessings over the children."""
    assert SPEAKS[20029]["kn"][0] == [TELLER, "“ದೇಯಿ ಬೈದಿತಿ ಮದ್ದು ಬಲ್ಲಳ” ಎಂಬೀ ವಾಕ್ಯವು ಬಲ್ಲಾಳನ ಕಿವಿಯ ಮೇಲೆ ಬೀಳುವಷ್ಟರಲ್ಲಿ ಅವನು"] and 20087 not in SPEAKS and 20088 not in SPEAKS


def test_no_voice_of_it_is_one_of_the_other_books_or_of_the_open_evening():
    others = {voice for book in BOOKS.values() if book is not BOOK for who, voice in load_voices(book).items() if who != TELLER}
    assert not {voice for who, voice in VOICES.items() if who != TELLER} & (others | set(OF_THE_EVENING.values()))


def test_a_line_may_be_cut_right_after_a_dash_and_nowhere_else_without_a_space(tmp_path):
    """The printing sets a speech close behind its dash: "Deyi—“Ah!"."""
    path, lines = tmp_path / "speaks.json", {"en": {1: "She said—“Ah!"}}

    def table(*pieces):
        path.write_text(json.dumps({"1": {"en": [["teller", pieces[0]], ["deyi", pieces[1]]]}}), encoding="utf-8")
        return load_speaks(path, [1], VOICES, lines)

    assert table("She said—", "“Ah!")
    for wrong in (("She sa", "id—“Ah!"), ("She said", "—“Ah!"), ("She said— ", "“Ah!"), ("She said—", "“Ah")):
        with pytest.raises(Plain, match="letter for letter"):
            table(*wrong)
