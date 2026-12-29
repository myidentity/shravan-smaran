"""Letters in the store: what is kept of what was typed, in which language it is, the numbers of a day, and that one file alone touches them."""

import re
from pathlib import Path

import pytest

from server.alone import NotNow
from server.letters_kept import LettersKept, cleaned, language_of
from server.moves import Refused
from tests.made_night import LAST
from tests.test_starting_store import Made
from tests.test_worker_handover import names

READY = ("en", "kn", "hi", "te")
TABLES = ("letters", "letter_words", "letters_seen")
A_DAY = 86400
HEART, FAMILY, SCOTLAND = "\u2764\ufe0f", "👩\u200d👧", "\U0001f3f4\U000e0067\U000e0062\U000e0073\U000e0063\U000e0074\U000e007f"


# The one file


@pytest.mark.parametrize("table", TABLES)
def test_one_file_alone_reads_or_writes_them(table):
    found = {file for folder in ("server", "worker", "book") for file in names(table, folder)}
    assert found - {"server/bring_over.py"} == {"server/letters_kept.py"}


def test_that_file_and_the_one_that_tells_know_nothing_of_what_was_asked_or_said():
    for file in ("letters_kept.py", "letters.py"):
        code = (Path(__file__).parent.parent / "server" / file).read_text(encoding="utf-8")
        assert not re.search(r"\b(questions|asks|said|discussions)\b\s*(WHERE|SET|\()|(FROM|INTO|JOIN|UPDATE)\s+(questions|asks|said|discussions)\b", code)


# The cleaning


@pytest.mark.parametrize(
    "typed",
    ["My mother was just like this too.\nಹೀಗೆ " + HEART, "ನನ್ನ ಅಮ್ಮನೂ\n\nಹೀಗೆಯೇ.", FAMILY, SCOTLAND + " hello", "ಕ್\u200cಷ and ಕ್\u200dಷ", "two  spaces", "🫩 is newer than some Pythons", "👍🏽", "7️⃣"],
)
def test_what_can_be_seen_stays_as_it_was_typed(typed):
    assert cleaned(typed) == typed


@pytest.mark.parametrize(
    ("typed", "kept"),
    [
        ("  \n Hello \n ", "Hello"), ("one\r\ntwo\rthree\u2028four", "one\ntwo\nthree\nfour"), ("a\tb\u00a0c", "a b c"), ("a\u202eb\u2066c\u200fd", "abcd"),
        ("a\x00b\x07c\u00ad\ufeff\u2060d", "abcd"), ("a\ud83db", "ab"), ("a\u3164b\u2800\ufe0e", "ab"), ("hi\U000e0068\U000e0069\U000e007f", "hi"), ("a\ue000", "a"),
    ],
)  # fmt: skip
def test_what_is_unseen_or_turns_the_text_round_goes(typed, kept):
    assert cleaned(typed) == kept


@pytest.mark.parametrize("typed", ["", "  \n\t ", "\u200d\u200c", "\u202e\u2066", "\ufe0f", "\u3164\u2800", "\x00"])
def test_with_nothing_to_see_in_it_there_is_no_letter(typed):
    assert cleaned(typed) == ""


# Its language


@pytest.mark.parametrize(
    ("words", "hers", "language"),
    [
        ("My mother was like this.", "en", "en"), ("Nanna amma kuda heege", "kn", "kn"), ("ನನ್ನ ಅಮ್ಮ", "en", "kn"), ("ನನ್ನ ಅಮ್ಮ and me", "en", "kn"), ("मेरी माँ", "kn", "hi"),
        ("मेरी माँ ಅಮ್ಮ", "kn", "kn"), ("ಅ मेरी माँ", "en", "hi"), ("আমার মা", "kn", "kn"), ("❤️ 12", "kn", "kn"), ("Yes।", "kn", "kn"), ("१२", "kn", "kn"),
    ],
)  # fmt: skip
def test_it_is_her_pages_language_unless_only_letters_of_another_script_stand_there(words, hers, language):
    assert language_of(words, hers, READY) == language


@pytest.mark.parametrize(
    ("words", "hers", "language"),
    [
        ("मुझे भी शर्म आती थी।", "hi", "hi"), ("मुझे भी शर्म आती थी।", "en", "hi"), ("Mujhe bhi rona aa gaya", "hi", "hi"), ("Mujhe bhi rona aa gaya", "en", "en"), ("Shyam की माँ", "en", "hi"), ("ಅಮ್ಮ", "hi", "kn"),
        ("मला पण रडू आलं. माझी आई अशीच होती.", "en", "mr"), ("मला पण रडू आलं.", "hi", "mr"), ("हे पुस्तक छान आहे", "kn", "mr"), ("श्यामची आई", "hi", "hi"), ("माँ कहती थीं, मला सांग, और मैं हँसता था।", "hi", "hi"), ("ಹೌದು, छान आहे", "kn", "kn"),
    ],
)  # fmt: skip
def test_hindi_is_known_by_its_letters_and_from_marathi_that_has_the_same_by_its_words(words, hers, language):
    """In Latin letters people type every language: there the page decides. A letter in Marathi is put into nothing, so it stands there as it was written, and never as one in Hindi."""
    assert language_of(words, hers, ("en", "hi", "kn")) == language


def test_without_hindi_no_letter_is_in_hindi_or_marathi():
    assert {language_of(words, "en", ("en", "kn")) for words in ("मेरी माँ", "हे पुस्तक छान आहे")} == {"en"}


# The numbers


@pytest.fixture
def made(tmp_path, made_night):
    """Asha, who has started a club that writes and has finished the night."""
    made = Made(tmp_path / "club.db", made_night)
    made.club, made.asha, _ = made.starts(kind="letters")
    made.store.set_numbers(made.asha.id, LAST, LAST)
    made.kept = LettersKept(made.store, made_night, made.clock, 20)
    made.typed = 0
    return made


def sends(made, words="A letter.", typed=None):
    made.typed += 1
    return made.kept.send(made.asha.id, made.club.id, 1, made.typed if typed is None else typed, words)


def why(made, *what, **about):
    with pytest.raises(NotNow) as no:
        sends(made, *what, **about)
    return no.value.why


def test_500_letters_and_not_one_more_as_python_counts_them(made):
    for words in ("ಅ" * 500, "👍" * 500, " " + "a" * 500 + "\u202e\n"):
        assert len(sends(made, words)[0].words) == 500
    assert why(made, "ಅ" * 501) == "long" and why(made, "👍" * 501) == "long"
    assert why(made, "\u200d ") == "nothing"


def test_20_in_a_day_those_taken_back_too_and_from_five_in_the_morning_20_more(made):
    for sent in range(20):
        assert made.kept.left_today(made.asha.id) == 20 - sent
        letter, _ = sends(made)
        if sent % 2:
            made.kept.take_back(made.asha.id, made.club.id, letter.number)
    assert made.kept.left_today(made.asha.id) == 0 and why(made) == "day"
    made.clock.now += A_DAY
    assert made.kept.left_today(made.asha.id) == 20 and sends(made)[1]


def test_the_day_turns_at_five_in_india(made):
    five = 1_800_000_000 - 1_800_000_000 % A_DAY - 1800  # 23:30 UTC of the day before
    made.clock.now = five - 60
    sends(made)
    assert made.kept.left_today(made.asha.id) == 19
    made.clock.now = five
    assert made.kept.left_today(made.asha.id) == 20


def test_the_same_press_is_the_same_letter_also_when_the_day_is_used_up_or_it_was_taken_back(made):
    first, new = sends(made, typed=7)
    assert new and sends(made, typed=7) == (first, False)
    for _ in range(19):
        sends(made, typed=1000 + made.typed)
    assert sends(made, typed=7) == (first, False)
    made.kept.take_back(made.asha.id, made.club.id, first.number)
    again, new = sends(made, typed=7)
    assert not new and (again.id, again.words) == (first.id, "")
    assert made.store.one("SELECT count(*) AS n FROM letters").n == 20


def test_a_letter_is_text_and_a_number(made):
    for words, typed in ((None, 1), (["a"], 1), ("a", None), ("a", -1), ("a", "7"), ("a", True), ("a", 2**60)):
        with pytest.raises(Refused):
            made.kept.send(made.asha.id, made.club.id, 1, typed, words)
    for night in (0, 2, None, "1", True, 1.0):
        with pytest.raises(Refused):
            made.kept.send(made.asha.id, made.club.id, night, 5, "a")
    assert made.store.all("SELECT * FROM letters") == []


def test_taking_back_empties_it_in_one_change_or_not_at_all(made):
    letter, _ = sends(made)
    made.kept.begin_asking([letter], "kn")
    made.kept.came(letter.id, "kn", "ಪತ್ರ")
    made.store.write("CREATE TRIGGER full BEFORE DELETE ON letter_words BEGIN SELECT RAISE(ABORT, 'full'); END")
    with pytest.raises(Exception, match="full"):
        made.kept.take_back(made.asha.id, made.club.id, letter.number)
    assert made.kept.newest_of(made.club.id, 1, "kn")[0]["put"] == "ಪತ್ರ"
    made.store.write("DROP TRIGGER full")
    made.kept.take_back(made.asha.id, made.club.id, letter.number)
    row = made.store.one("SELECT * FROM letters")
    assert (row.words, row.back_at) == ("", made.clock()) and made.store.all("SELECT * FROM letter_words") == []
    made.kept.came(letter.id, "kn", "ಪತ್ರ")
    assert made.store.all("SELECT * FROM letter_words") == [], "a language that comes later finds nothing to be written to"


def test_the_newest_60_the_oldest_of_them_first(made):
    made.kept = LettersKept(made.store, made.night, made.clock, 100)
    for number in range(63):
        sends(made, f"Letter {number}")
    assert [letter["words"] for letter in made.kept.newest_of(made.club.id, 1, "en")] == [f"Letter {number}" for number in range(3, 63)]


# Trying a language again


def asks(made, letter):
    return len(made.kept.begin_asking([letter], "kn"))


def test_three_tries_a_day_none_within_ten_minutes_and_three_more_the_next_day(made):
    letter, _ = sends(made)
    for _ in range(3):
        assert asks(made, letter) == 1 and asks(made, letter) == 0
        made.kept.failed(letter.id, "kn")
        made.clock.now += 599
        assert asks(made, letter) == 0
        made.clock.now += 1
    assert asks(made, letter) == 0 and not made.kept.newest_of(made.club.id, 1, "kn")[0]["may_come"]
    made.clock.now += A_DAY
    assert made.kept.newest_of(made.club.id, 1, "kn")[0]["may_come"]
    for _ in range(3):
        assert asks(made, letter) == 1
        made.kept.failed(letter.id, "kn")
        made.clock.now += 600
    assert asks(made, letter) == 0


def test_an_asking_that_was_no_try_counts_none_and_still_waits_ten_minutes(made):
    letter, _ = sends(made)
    for _ in range(5):
        assert asks(made, letter) == 1
        made.clock.now += 599
        assert asks(made, letter) == 0
        made.clock.now += 1


def test_what_is_there_is_not_asked_for_again(made):
    letter, _ = sends(made)
    asks(made, letter)
    made.kept.came(letter.id, "kn", "ಪತ್ರ")
    made.clock.now += A_DAY
    assert asks(made, letter) == 0 and made.kept.begin_asking([letter], "en") == [], "nor for the one it was written in"
