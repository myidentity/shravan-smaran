"""The Hindi of the third book, both milestones: every line is there in Hindi letters, a speech opens and closes where the Kannada line has it, whoever put a line right is named beside it, and
every line has its place in the sound."""

import hashlib
import json
import re

import pytest

from book.books import BOOKS
from book.checks import fault_in
from book.marks import marks_of, with_marks
from book.names import load_names, names_file
from book.night import lines_in, second_read_file, times_file

BOOK = BOOKS["koti_chennaya"]
KANNADA = {night: lines_in("kn", night=night, book=BOOK) for night in BOOK.nights}
HINDI = {night: lines_in("hi", night=night, book=BOOK) for night in BOOK.nights}
NAMES = load_names(names_file(BOOK))
BOTH = pytest.mark.parametrize("night", list(BOOK.nights))
# The text as Sarvam's model left it, before lines were put right by hand and the marks were set; and how many were put right by hand. Eleven
# lines of the first, 20067 to 20077, never came through the checks, and have no line of the model's.
AS_SARVAM_LEFT_IT = {1: ("3633c039a638d1acde10e1c7d45ef767b7bbfb14d29aa2b5ae983089f39ce970", 54), 2: ("421e4e591c91d945fd9e41c2c6f653d8f35efbd9487f30ff2360ddd19078c58d", 28)}


def rows(night):
    """[(line, as it was, as it is, by whom)] of the second-read file, in its order: a line can have a row of the model's, one of the hand's and one of the marks'."""
    table = second_read_file("hi", BOOK.folder, night).read_text(encoding="utf-8").splitlines()[1:]
    return [(int(number), was, now, by) for number, was, now, by in ((*row.split("\t"), "")[:4] for row in table)]


@BOTH
def test_every_line_is_there_in_hindi_letters_with_its_names(night):
    """Neither a Latin nor a Kannada letter, nor the one letter of Marathi that Hindi has not; and every name as `names.json` spells it."""
    lines = HINDI[night]
    assert list(lines) == list(BOOK.nights[night].lines)
    assert {number: fault for number, line in lines.items() if (fault := fault_in(number, line, "hi", KANNADA[night], NAMES))} == {}
    assert not re.search(r"[A-Za-zळ೦-೯०-९]", "".join(lines.values()))


@BOTH
def test_a_speech_opens_and_closes_where_it_does_in_the_kannada(night):
    lines, kannada = HINDI[night], KANNADA[night]
    assert {number: line for number, line in lines.items() if marks_of(line) != marks_of(kannada[number]) or '"' in line} == {}
    assert with_marks(lines, kannada) == lines, "set once more they stay as they are"


@BOTH
def test_a_sentence_ends_with_the_stop_of_hindi(night):
    lines = HINDI[night]
    assert not any(re.search(r"[^.]\.(?!\.)", line) for line in lines.values()), "a full stop of another language"
    goes_on = {number for number, line in KANNADA[night].items() if line.endswith((",", ";"))}
    assert {number for number, line in lines.items() if line.endswith((",", ";"))} == goes_on


@BOTH
def test_the_lines_that_were_put_right_by_hand_are_named(night):
    """The marks and the lines taken back, the text is to the letter as Sarvam's model left it; and the README names every one."""
    before = dict(HINDI[night])
    for number, was, now, by in reversed(rows(night)):  # the marks came last
        if by:
            assert before[number] == now
            before[number] = was
    left, many = AS_SARVAM_LEFT_IT[night]
    by_hand = [number for number, *_, by in rows(night) if by.startswith("hand")]
    assert hashlib.sha256("".join(f"{number}\t{line}\n" for number, line in before.items()).encode("utf-8")).hexdigest() == left and len(by_hand) == len(set(by_hand)) == many
    readme = (BOOK.folder / "README.md").read_text(encoding="utf-8").split("## The Hindi")[1]
    assert [number for number in by_hand if f"\n| {number} | " not in readme] == [] and "No reader of Hindi has read a line" in readme


@BOTH
def test_every_line_has_its_second_in_the_sound_and_none_beyond_its_end(night):
    said = json.loads(times_file("hi", 1, BOOK.folder, night).read_text(encoding="utf-8"))
    starts = list(said["starts"].values())
    assert list(map(int, said["starts"])) == list(HINDI[night]) and starts == sorted(set(starts)) and 0 <= starts[0] and starts[-1] < said["seconds"] - 0.5
    made = json.loads((BOOK.folder / f"night-0{night}.made.json").read_text(encoding="utf-8"))["languages"]["hi"]["parts"]["1"]
    assert made == {"text": True, "sound": True, "minutes": round(said["seconds"] / 60, 1)}


@pytest.mark.parametrize(
    ("night", "line", "kannada", "hindi"),
    [
        (1, 20016, "ಬಲ್ಲಾಯನ ಬಲಿಯಾಯಿತು", "ओझा बोम्मय्या ने चढ़ावा चढ़ाया"), (1, 20043, "ನಿನ್ನ ಬಸುರಿಂದ", "तुम्हारी कोख से"), (1, 20067, "ನಿನ್ನ ಮುಂದಿನ ಮಕ್ಕಳಿಗೆ", "तुम्हारे होने वाले बच्चों को"),
        (1, 20081, "ನಾನೇ ಉಣ್ಣುವೆ", "अपना किया मैं आप ही भुगतूँगी"), (1, 20087, "ಹಿರಿಯ ಮಗುವಿಗೆ ಕೋಟಿ", "बड़े बच्चे का नाम कोटि"), (1, 20088, "ಕಿರಿಯ ಮಗುವಿಗೆ ಚೆನ್ನಯ", "छोटे बच्चे का नाम चेन्नय"),
        (2, 20100, "ಬಿಲ್ಲವರ ಮಕ್ಕಳು ಆ ದಿವಸ ಗೆದ್ದಿದ್ದರು", "बिल्लव"), (2, 20118, "ಅನಿಲಜೆ ಬೈಲನ್ನು", "अनिलजे"), (2, 20129, "ಅದೇ ದಿನ", "उसी दिन"),
    ],
)  # fmt: skip
def test_what_later_lines_and_cards_lean_on_is_said_as_the_kannada_says_it(night, line, kannada, hindi):
    assert kannada in KANNADA[night][line] and hindi in HINDI[night][line]
