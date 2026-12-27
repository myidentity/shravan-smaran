"""The English of the third book's second milestone: every line is there, its marks of speech are those of the Kannada line, and whoever put a line right is named beside it."""

import hashlib
import re

import pytest

from book.books import BOOKS
from book.marks import GOES_ON, marks_of, with_marks
from book.night import lines_in, second_read_file

BOOK = BOOKS["koti_chennaya"]
KANNADA, ENGLISH = lines_in("kn", night=2, book=BOOK), lines_in("en", night=2, book=BOOK)
BY_HAND = [20093, 20122, 20123, 20125, 20126]
# The text as Sarvam's model left it, before those lines were put right by hand and the marks were set.
AS_SARVAM_LEFT_IT = "346f1a3b57d9057b47dee2132938f93128ae0c7e765ebcf23303020956d5d06f"


def rows():
    """[(line, as it was, as it is, by whom)] of the second-read file, in its order: a line whose marks were set too has two rows."""
    table = second_read_file("en", BOOK.folder, 2).read_text(encoding="utf-8").splitlines()[1:]
    return [(int(number), was, now, by) for number, was, now, by in ((*row.split("\t"), "")[:4] for row in table)]


OF_THE_MARKS = {number: (was, now) for number, was, now, by in rows() if by.startswith("marks")}


def test_all_64_lines_are_there():
    assert list(ENGLISH) == list(range(20089, 20153)) and all(ENGLISH.values())


def test_a_speech_opens_and_closes_where_it_does_in_the_kannada():
    assert {number: marks_of(line) for number, line in ENGLISH.items() if marks_of(line) != marks_of(KANNADA[number])} == {}
    assert sum(len(marks_of(line)) for line in ENGLISH.values()) == 18 and not any('"' in line for line in ENGLISH.values())
    assert ENGLISH[20102].count("‘") == ENGLISH[20102].count("’ ") + ENGLISH[20102].count(",’") - 2 == 2, "and what the children say to each other stands between single ones, as in the book"


def test_with_what_letter_a_line_begins():
    small = [number for number, line in ENGLISH.items() if re.search(r"\w", line)[0].islower()]
    assert small == [number for number in ENGLISH if KANNADA.get(number - 1, "").endswith((",", ";")) and not KANNADA[number].startswith("“")] == [20093, 20113, 20117, 20127, 20131, 20143]
    assert ENGLISH[20108].startswith("Put ") and ENGLISH[20115].startswith("I will") and ENGLISH[20114].startswith("“You")


def test_setting_the_marks_changed_no_letter_but_the_size_of_a_first_one():
    def letters(line):
        return re.sub("[“”‘’\"' ]", "", line).lower()

    assert all(was != now == ENGLISH[number] and letters(was) == letters(now) for number, (was, now) in OF_THE_MARKS.items()) and len(OF_THE_MARKS) == 10
    assert with_marks(ENGLISH, KANNADA, GOES_ON["koti_chennaya"]) == ENGLISH, "set once more it stays as it is"


def test_these_lines_and_no_other_were_put_right_by_hand():
    """The marks and the lines taken back, the text is to the letter as Sarvam's model left it."""
    by_hand = {number: was for number, was, _, by in rows() if by.startswith("hand")}
    before = ENGLISH | {number: was for number, (was, _) in OF_THE_MARKS.items()} | by_hand
    assert sorted(by_hand) == BY_HAND and len(BY_HAND) <= 10
    assert hashlib.sha256("".join(f"{number}\t{line}\n" for number, line in before.items()).encode("utf-8")).hexdigest() == AS_SARVAM_LEFT_IT


def test_the_readme_names_every_line_that_was_put_right_by_hand():
    whole = (BOOK.folder / "README.md").read_text(encoding="utf-8").split("## Milestone Two: pages 6 to 9")[1]
    assert all(f"\n| {number} | " in whole.split("### Its English")[1] for number in BY_HAND) and "by that AI and not by Sarvam's model" in whole


@pytest.mark.parametrize(
    ("line", "kannada", "english"),
    [
        (20090, "ಈ ತನಕ ತಿಳಿಯಲಿಲ್ಲ", "is not known to this day"), (20100, "ಬಿಲ್ಲವರ", "Billava"), (20109, "ತಂದೇವು", "we shall"), (20116, "ಮೇಲಿನ ಕಂಬುಳವು ಬಿಲ್ಲವರಿಗೆ", "the upper Kambula to the Billavas"), (20118, "ಅನಿಲಜೆ ಬೈಲನ್ನು", "the Anilaje field"),
        (20127, "ಸುಳ್ಳೇ", "lied"), (20129, "ಅದೇ ದಿನ", "that same day"), (20146, "ನಮ್ಮ ಎದೆಗೆ", "in our hearts"),
    ],
)  # fmt: skip
def test_where_the_model_had_gone_wrong_or_a_reader_might_the_line_says_what_the_kannada_says(line, kannada, english):
    assert kannada in KANNADA[line] and english in ENGLISH[line]


def test_no_kannada_word_stands_untranslated_but_the_names_the_titles_and_the_feast():
    assert not re.search(r"\b(?:bayilu|beedu|muhurta|joisa|gadde|mandari|pookare)\b", " ".join(ENGLISH.values()), re.IGNORECASE)
