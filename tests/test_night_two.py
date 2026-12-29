"""Night Two as it is made: its texts, its sound, and each check of the book on a batch of its own lines that is known to be bad."""

import hashlib
import json

import pytest

from book import text
from book.cards import cards_file, load_cards
from book.checks import fault_in
from book.ledger import Ledger
from book.made import made_file, what_is_made
from book.names import load_names, names_for
from book.night import NIGHTS, lines_in, numbers_of, part_in, second_read_file, times_file
from book.rows import as_rows, batches, judge
from tests.stand_in import StandIn, written

NUMBERS = numbers_of(1, night=2)
MARATHI = lines_in("mr", night=2)
MADE_IN = ("en", "kn", "hi")
MEASURED = {"en": 531, "kn": 603, "hi": 542}  # seconds of the part, since each who speaks in it has a voice: 8 minutes 51, 10 minutes 3, and 9 minutes 2


@pytest.mark.parametrize("language", MADE_IN)
def test_every_line_has_its_text_and_each_its_own(language):
    lines = part_in(language, 1, night=2)
    assert list(lines) == list(range(355, 464)) and lines == lines_in(language, night=2)
    long = [line for line in lines.values() if len(line) > 25]
    assert len(set(long)) == len(long), "two lines say the same"


@pytest.mark.parametrize("language", MADE_IN)
def test_every_line_starts_after_the_one_before_it(language):
    times = json.loads(times_file(language, 1, night=2).read_text(encoding="utf-8"))
    starts = list(times["starts"].values())
    assert list(times["starts"]) == [str(number) for number in range(355, 464)] and starts[0] == 0
    assert all(one < other for one, other in zip(starts, [*starts[1:], times["seconds"]]))


@pytest.mark.parametrize("language", MADE_IN)
def test_it_lasts_between_eight_and_eleven_minutes(language):
    seconds = json.loads(times_file(language, 1, night=2).read_text(encoding="utf-8"))["seconds"]
    assert 8 * 60 <= seconds <= 11 * 60 and int(seconds) == MEASURED[language]


def test_the_small_file_says_what_is_there():
    said = json.loads(made_file(2).read_text(encoding="utf-8"))
    assert said == what_is_made(night=2) and said["parts"] == {"1": {"lines": [355, 463]}}
    assert [code for code, one in said["languages"].items() if one["parts"]["1"]["sound"]] == list(MADE_IN)
    assert [code for code, one in said["languages"].items() if one["parts"]["1"]["text"]] == ["mr", *MADE_IN]


def put_right(language):
    """The rows of the second-read file: [the line's number, as it was, as it is, and by whom where it was not Sarvam's model]."""
    rows = [row.split("\t") for row in second_read_file(language, night=2).read_text(encoding="utf-8").splitlines()[1:]]
    return [[int(number), *more] for number, *more in rows]


@pytest.mark.parametrize("language", MADE_IN)
def test_what_the_second_read_changed_stands_in_the_text(language):
    rows, lines = put_right(language), lines_in(language, night=2)
    last = {number: now for number, _, now, *_ in rows}  # a line that was put right twice has two rows
    assert rows and [number for number, was, now, *_ in rows if was == now] == [] and all(lines[number] == now for number, now in last.items())


BY_HAND = {  # the lines that no paid pass put right
    "kn": [379, 400, 406, 415, 452, 460],
    "hi": [355, 357, 359, 367, 371, 372, 375, 379, 383, 384, 390, 391, 392, 393, 394, 397, 398, 400, 406, 407, 408, 411, 413, 414, 416, 417, 418, 422, 424, 428, 430]
    + [438, 440, 443, 445, 449, 455, 456, 458, 460, 463],
}
AS_SARVAM_LEFT_IT = {  # the whole text after the last paid pass
    "kn": "d2fd6e82314e658047179c1cd3ca629ace5e6764fafe43b89fc75dfb557bbe40",
    "hi": "e115f54eabf879046e155d86a86f1824361fa755ce9ffd24da9340d622c9658d",
}


@pytest.mark.parametrize("language", BY_HAND)
def test_these_lines_and_no_other_were_put_right_by_hand(language):
    """Taken back, they give the text to the letter as Sarvam's model left it."""
    by_hand = {number: (was, now) for number, was, now, *by in put_right(language) if by and by[0].startswith("hand")}
    lines = lines_in(language, night=2)
    before = "".join(f"{number}\t{by_hand[number][0] if number in by_hand else line}\n" for number, line in lines.items())
    assert sorted(by_hand) == BY_HAND[language] and all(lines[number] == now != was for number, (was, now) in by_hand.items())
    assert hashlib.sha256(before.encode("utf-8")).hexdigest() == AS_SARVAM_LEFT_IT[language]
    assert not [row for row in put_right("en") if len(row) > 3], "in English none was"


@pytest.mark.parametrize("language", BY_HAND)
def test_a_line_put_right_by_hand_passes_every_check_of_the_book(language):
    lines = lines_in(language, night=2)
    assert [fault_in(number, lines[number], language, MARATHI, names_for(language)) for number in BY_HAND[language]] == [None] * len(BY_HAND[language])


def test_who_is_who_names_only_whom_the_part_names():
    folder = second_read_file("en", night=2).parent
    people = (folder / "night-02.people.txt").read_text(encoding="utf-8").split()
    english = " ".join(lines_in("en", night=2).values())
    assert people == ["Shyam", "Ram", "Namdev"] and all(name in english for name in people)
    who = (folder / "night-02.who.txt").read_text(encoding="utf-8")
    assert all(name in who for name in [*people, "Akka", "Mother", "Aunt"])


# The checks, each on lines of Night Two that are known to be bad.


def slipped(lines, numbers):
    """Every number is there and every line is a good one, but each carries the line before."""
    return {number: lines[max(number - 1, numbers[0])] for number in numbers}


@pytest.mark.parametrize("language", MADE_IN)
def test_a_batch_that_slipped_by_one_is_made_again_whole(tmp_path, language):
    numbers = batches(NUMBERS)[1]
    english, right = lines_in("en", night=2), lines_in(language, night=2)
    bad = slipped(right, numbers)
    # some of the slipped lines carry the wrong name, which the checks of a single line see; without names only the second read's count is left
    put_right = {number: right[number] for number in numbers if bad[number] != right[number]}
    client = StandIn([written(as_rows(bad)), written(as_rows(put_right)), written(as_rows(right, numbers)), written("OK")])
    maker = text.Maker(client, Ledger(tmp_path / "ledger.jsonl", 5), MARATHI, {} if language == "en" else english, [], tmp_path / "work", lambda s: None)
    batch = maker.batch(language, numbers)
    assert batch["slipped"] == 1 and batch["changed"] == {} and len(client.calls) == 4
    assert batch["lines"] == {number: right[number] for number in numbers}


def fault(number, line, language):
    return fault_in(number, line, language, MARATHI, names_for(language))


def test_a_name_of_night_two_that_is_missing_or_spelled_otherwise_is_refused():
    assert "Harnai" in fault(381, "Harne has a lighthouse.", "en") and "Harnai" in fault(381, "There is a lighthouse.", "en")
    assert "ಹರ್ಣೆ" in fault(381, "ಹರ್ನಾಯಿಯಲ್ಲಿ ದೀಪಸ್ತಂಭವಿದೆ.", "kn")
    assert fault(381, "Harnai has a lighthouse.", "en") is None and fault(381, "ಹರ್ಣೆಯಲ್ಲಿ ದೀಪಸ್ತಂಭವಿದೆ.", "kn") is None


def test_kannada_has_one_word_for_the_aunt_the_rowing_boat_and_the_steamer():
    """"Aunt" came as four words, three of them for a mother's sister or for nobody; the steamer and the boat that goes out to it were one word."""
    assert "ಅತ್ತೆ" in fault(454, "ತಾಯಿ ಪ್ರೀತಿಯಿಂದ ಚಿಕ್ಕಮ್ಮನ ಮಗುವನ್ನು ಎತ್ತಿಕೊಂಡು ಹಾಲುಣಿಸಿದಳು.", "kn")
    assert fault(454, "ತಾಯಿ ಪ್ರೀತಿಯಿಂದ ಅತ್ತೆಯ ಮಗುವನ್ನು ಎತ್ತಿಕೊಂಡು ಹಾಲುಣಿಸಿದಳು.", "kn") is None
    assert "ಹಡಗು" in fault(427, "ದೋಣಿ ದೂರದಲ್ಲಿ ಕಾಣಿಸತೊಡಗಿತು.", "kn") and fault(427, "ಹಡಗು ದೂರದಲ್ಲಿ ಕಾಣಿಸತೊಡಗಿತು.", "kn") is None
    assert "ದೋಣಿ" in fault(435, "ಪಡುವೆಯಲ್ಲಿಯೂ ಜನಜಂಗುಳಿ ಇತ್ತು.", "kn")
    assert fault(407, "ಯಾರಿಗೋ ವಾಕರಿಕೆ ಬರುತ್ತದೆ.", "kn") is None, "in line 407 the same letters mean that somebody is seasick"


def test_these_words_are_no_names_and_english_has_none():
    assert {name.spelled["en"] for name in names_for("en")} == {name.spelled["en"] for name in load_names()}
    assert not {"ಅತ್ತೆ", "ದೋಣಿ", "ಹಡಗು", "ಓವಿ", "ಅತ್ತಿಗೆ"} & {name.spelled["kn"] for name in load_names()}


def test_its_marathi_only_spelled_in_kannada_letters_is_refused():
    assert "Marathi" in fault(410, "ವಲ್ಹವಣಾರೆ ವಲ್ಹೀ ಮಾರೂ ಲಾಗಲೆ.", "kn")


def test_a_line_that_is_empty_or_in_another_script_is_refused():
    assert "empty" in fault(410, " ", "kn") and "script" in fault(410, "ದೋಣಿ boat ಹೊರಟಿತು.", "kn") and "script" in fault(410, "The पडाव began.", "en")


def test_a_number_that_is_missing_extra_or_of_night_one_is_seen():
    numbers = batches(NUMBERS)[0]
    lines = {number: f"Line {number}." for number in numbers}
    assert judge(as_rows(lines), numbers, lambda number, line: None) == (lines, {})
    good, faults = judge(as_rows(lines, numbers[1:]), numbers, lambda number, line: None)
    assert list(faults) == [355] and list(good) == numbers[1:]
    assert judge(f"{as_rows(lines)}\n354\tOne line too many.", numbers, lambda number, line: None)[0] == {}


def test_night_one_is_not_longer_than_it_was():
    assert NIGHTS[1].lines[-1] + 1 == NUMBERS[0] == 355 and max(lines_in("en")) == 354


# Its cards


def cards_of(number, part):
    return load_cards(cards_file(part, night=number))


def test_three_cards_are_given_from_number_eleven_on_each_on_a_line_of_the_part_and_with_a_drawing_of_its_own():
    made = cards_of(2, 1)
    given = [card for card in made if not card.dropped]
    assert [card.number for card in given] == [11, 18, 17] and all(355 <= card.line <= 463 for card in made)
    assert min(card.number for card in made) == 11 and len({card.drawing for card in given}) == 3
    assert not {card.line for card in given} & set(BY_HAND["kn"]), "no card rests on a line that was put right by hand"


def test_no_number_of_a_card_is_in_two_nights():
    """`my_cards` holds nothing but the number: with a second one somebody would be shown the wrong card."""
    numbers = [card.number for night, part in ((1, 2), (2, 1)) for card in cards_of(night, part)]
    assert len(set(numbers)) == len(numbers) and max(card.number for card in cards_of(1, 2)) == 10
