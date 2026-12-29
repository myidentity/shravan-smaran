"""Who speaks each line of the third book's second milestone, and in which voice: the chief and the minister in those they have in the first one, and Koti, Chennaya and the minister's children in new ones."""

import hashlib
import json
from collections import Counter

import pytest

from book.books import BOOKS
from book.night import lines_in, numbers_of
from book.record import voices_of
from book.speaks import load_speaks, speaks_file
from book.voices import TELLER, load_voices, voices_file
from worker.open_evening.voices import VOICES as OF_THE_EVENING

BOOK = BOOKS["koti_chennaya"]
VOICES = load_voices(BOOK)
LANGUAGES = ("en", "kn", "hi")
TEXTS = {language: lines_in(language, night=2, book=BOOK) for language in LANGUAGES}
SPEAKS = load_speaks(speaks_file(1, BOOK.folder, 2), numbers_of(1, 2, BOOK), VOICES, TEXTS)
SPOKEN_BY = {
    "minister_children": [20102], "chennaya": [20102, 20128, 20129, 20130, 20131, 20132, 20133], "koti": [20107, 20108, 20109, 20124, 20125, 20144, 20145, 20146],
    "chief": [20114, 20115, 20116, 20117], "minister": [20127, 20134, 20135, 20136, 20137, 20138],
}  # fmt: skip
OF_THE_FIRST = {
    "teller": "aparna_en_companion", "chief": "varun_en_suspense", "deyi": "suman_hi_companion", "lady": "chaitra_kn_conversation", "minister": "chetan_kn_conversation", "first_visitor": "sarang_en_narration",
    "second_visitor": "girish_en_documentary", "third_visitor": "mahesh_hi_documentary",
}  # fmt: skip
THE_FIRST_EIGHT = "384952eba1d74585511713e9fbdf6beab675a710dd069dd109d06973ad971446"  # their rows of `voices.json`, as they were


def who_speaks(number, language):
    row = SPEAKS.get(number, TELLER)
    return {row} if isinstance(row, str) else {who for who, _ in row[language]}


@pytest.mark.parametrize("language", LANGUAGES)
def test_five_speak_beside_the_storyteller_in_25_of_the_64_lines_and_in_the_same_ones_in_every_language(language):
    found = {who: [number for number in SPEAKS if who in who_speaks(number, language)] for who in SPOKEN_BY}
    assert found == SPOKEN_BY and len(SPEAKS) == 25


def test_whoever_spoke_in_the_first_milestone_keeps_the_voice_and_nobody_has_anothers():
    assert {who: voice for who, voice in VOICES.items() if who in OF_THE_FIRST} == OF_THE_FIRST and list(VOICES)[:8] == list(OF_THE_FIRST)
    assert set(VOICES) - set(OF_THE_FIRST) == {"koti", "chennaya", "minister_children"} and len(set(VOICES.values())) == 11
    said = json.loads(voices_file(BOOK).read_text(encoding="utf-8"))
    before = json.dumps({who: said[who] for who in OF_THE_FIRST}, ensure_ascii=False)
    assert hashlib.sha256(before.encode("utf-8")).hexdigest() == THE_FIRST_EIGHT, "nor is a word of why"


@pytest.mark.parametrize("language", LANGUAGES)
def test_in_every_line_somebody_reads_every_letter_in_the_order_of_the_line(language):
    read = voices_of(BOOK, 2, 1, language, TEXTS[language])
    assert all("".join("".join(words for _, words in pieces).split()) == "".join(TEXTS[language][number].split()) for number, pieces in read.items())
    assert Counter(voice for pieces in read.values() for voice, _ in pieces).keys() == {VOICES[who] for who in (TELLER, *SPOKEN_BY)}


@pytest.mark.parametrize("language", LANGUAGES)
def test_a_speech_is_somebodys_and_what_stands_around_it_the_storytellers(language):
    """Every piece that begins or goes on between marks is a speaker's; "so he said" is not."""
    inside = False
    for number, pieces in voices_of(BOOK, 2, 1, language, TEXTS[language]).items():
        for voice, words in pieces:
            begins = words[0] in "“‘'"
            assert (voice != VOICES[TELLER]) == (begins or inside), (number, words)
            inside = (begins or inside) and words[-1] not in "”’'"
    assert not inside


def test_no_voice_of_it_is_one_of_the_other_books_or_of_the_open_evening():
    others = {voice for book in BOOKS.values() if book is not BOOK for who, voice in load_voices(book).items() if who != TELLER}
    assert not {voice for who, voice in VOICES.items() if who != TELLER} & (others | set(OF_THE_EVENING.values()))
