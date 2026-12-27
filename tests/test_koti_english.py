"""The English of the third book: every line is there, its marks of speech are those of the Kannada line, and whoever put a line right is named beside it."""

import hashlib
import re

import pytest

from book.books import BOOKS
from book.marks import GOES_ON, fault_in, marks_of, put_marks, with_marks
from book.night import lines_in, second_read_file, text_file
from book.sarvam import Plain

BOOK = BOOKS["koti_chennaya"]
KANNADA, ENGLISH = lines_in("kn", book=BOOK), lines_in("en", book=BOOK)
BY_HAND = [20071, 20073, 20081]
# The text as Sarvam's model left it, before three lines were put right by hand and the marks were set.
AS_SARVAM_LEFT_IT = "ae96604ce818ecf2151d9df448421cd2a1c09d0b2537d85efe70e0f376de06c2"


def rows():
    """[(line, as it was, as it is, by whom)] of the second-read file, in its order: a line whose marks were set too has two rows."""
    table = second_read_file("en", BOOK.folder).read_text(encoding="utf-8").splitlines()[1:]
    return [(int(number), was, now, by) for number, was, now, by in ((*row.split("\t"), "")[:4] for row in table)]


OF_THE_MARKS = {number: (was, now) for number, was, now, by in rows() if by.startswith("marks")}


def test_all_88_lines_are_there():
    assert list(ENGLISH) == list(range(20001, 20089)) and all(ENGLISH.values())


def test_a_speech_opens_and_closes_where_it_does_in_the_kannada():
    assert {number: marks_of(line) for number, line in ENGLISH.items() if marks_of(line) != marks_of(KANNADA[number])} == {}
    assert sum(len(marks_of(line)) for line in ENGLISH.values()) == 42
    assert not any('"' in line for line in ENGLISH.values()) and ENGLISH[20009] == "“Hey!" and ENGLISH[20057] == "“By all means, go!"


def test_a_line_that_goes_on_begins_small():
    goes_on = [number for number in ENGLISH if KANNADA.get(number - 1, "").endswith((",", ";"))]
    assert goes_on == [20008, 20033, 20046, 20048, 20088] and all(ENGLISH[number][0].islower() for number in (*goes_on, 20066, 20080))


def test_setting_the_marks_changed_no_letter_but_the_size_of_a_first_one_and_one_u():
    def letters(line):
        return re.sub("[“”‘’\"' ]", "", line)

    assert len(OF_THE_MARKS) == 21
    for number, (was, now) in OF_THE_MARKS.items():
        assert was != now == ENGLISH[number], number
        before, after = letters(was).replace("labor ", "labour "), letters(now)
        assert (before[0].lower() + before[1:]).replace("herlaborreached", "herlabourreached") == after[0].lower() + after[1:], number
    assert "her labour reached" in ENGLISH[20083]


def test_three_lines_and_no_other_were_put_right_by_hand():
    """The marks and the three taken back, the text is to the letter as Sarvam's model left it."""
    by_hand = {number: was for number, was, _, by in rows() if by.startswith("hand")}
    before = ENGLISH | {number: was for number, (was, _) in OF_THE_MARKS.items()} | by_hand
    assert sorted(by_hand) == BY_HAND
    assert hashlib.sha256("".join(f"{number}\t{line}\n" for number, line in before.items()).encode("utf-8")).hexdigest() == AS_SARVAM_LEFT_IT


def test_the_readme_names_every_line_that_was_put_right_by_hand():
    readme = (BOOK.folder / "README.md").read_text(encoding="utf-8")
    assert all(f"\n| {number} | " in readme for number in BY_HAND) and "by that AI and not by Sarvam's model" in readme


def test_marks_are_set_by_the_line_as_it_was_written():
    assert put_marks('"That is true!"', "“ಅದು ಹೌದು!") == "“That is true!" and put_marks('"With child," he said.', "ಬಸುರಿ” ಎಂದನು.") == "With child,” he said."
    assert put_marks('He said, "Go." "No."', "“ಹೋಗು” ಎಂದನು. “ಇಲ್ಲ”") == "He said, “Go.” “No.”" and put_marks("Ballala's", "ಬಲ್ಲಾಳನ") == "Ballala's"
    assert put_marks("Saying 'Live on', he named Koti's brother.", "'ಬಾಳು' ಎಂದನು") == "Saying ‘Live on’, he named Koti's brother."


def test_a_speech_that_the_book_sets_between_single_marks_has_single_ones():
    """Line 20102 of the second milestone: what the losers say and what Chennaya answers. The model set double ones, of which the Kannada line has none."""
    two = "'ಬಾಡಿಗೆ ಕೊಡಬೇಕು' ಎಂದು ಮಕ್ಕಳು 'ಕಟ್ಟು ಮಾಡಿಲ್ಲ' ಎಂದು ಚೆನ್ನಯನು ಕಚ್ಚಾಡಿ, ಹೋದರು."
    assert put_marks('"Pay rent," said the minister\'s children, "It was not agreed," said Chennaya.', two) == "‘Pay rent,’ said the minister's children, ‘It was not agreed,’ said Chennaya."
    assert put_marks("“Pay rent,” said they, “It was not agreed,” said he.", two) == "‘Pay rent,’ said they, ‘It was not agreed,’ said he."
    with pytest.raises(Plain, match="one too many"):
        put_marks('"Pay rent," said they, "It was not agreed, said he.', two)


def test_a_speech_that_goes_on_in_the_next_line_is_not_closed_before_the_stop_either():
    """Line 20131: the model closed it, and set the stop of the sentence behind the mark."""
    assert put_marks("He went about, “Men are wanted, oxen are wanted”.", "ಹೋಗಿ “ಆಳುಬೇಕು, ಎತ್ತುಬೇಕು.") == "He went about, “Men are wanted, oxen are wanted."
    assert put_marks("He said “go”.", "“ಹೋಗು” ಎಂದನು.") == "He said “go”.", "where it is closed in the book it is closed here"


def test_a_line_that_begins_a_sentence_begins_large():
    written = {1: "“ಅಯ್ಯಾ!", 2: "ಕಟ್ಟಿಡಿ!", 3: "ನಾನು ಹೋದೆ,", 4: "ಮನೆಗೆ.”", 5: "ಎಂದನು."}
    said = with_marks({1: "“sir!", 2: "put it away!", 3: "i went,", 4: "Home.”", 5: "he said."}, written, goes_on=(5,))
    assert said == {1: "“sir!", 2: "Put it away!", 3: "I went,", 4: "home.”", 5: "he said."}


def test_a_speech_that_begins_after_a_comma_keeps_its_large_letter():
    """Line 20114, with which the chief begins to speak."""
    assert with_marks({1: "He decided,", 2: '"You two, stay apart.'}, {1: "ನಿಶ್ಚಯಿಸಿ,", 2: "“ನೀವು ಇಬ್ಬರು."}) == {1: "He decided,", 2: "“You two, stay apart."}


def test_what_was_set_before_stays_as_it_is():
    assert with_marks(ENGLISH, KANNADA, GOES_ON["koti_chennaya"]) == ENGLISH


def test_a_line_whose_speech_cannot_be_found_is_named_and_not_guessed():
    with pytest.raises(Plain, match="no mark"):
        put_marks("Baiditi asked.", "“ಅವಳಿಗೆ?” ಎಂದಳು.")
    assert fault_in("Go", "“ಹೋಗು”") and fault_in("“Go”", "“ಹೋಗು”") is None and text_file("en", BOOK.folder).exists()
