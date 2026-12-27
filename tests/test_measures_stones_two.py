"""The live measure of the second part of The Hungry Stones, unpaid: that its questions ask what they are said to ask, that code sees what may not be told, and what it says of its cost."""

from collections import Counter

import pytest

from book.about import about_at
from book.books import BOOKS
from book.night import lines_of_the_book
from book.reading import Night
from tests import written
from tests.never_told import told_too_early
from tests.written import BARS, LATER, READ, SETS

BOOK, TEN = BOOKS["hungry_stones"], SETS[10]
LINES = lines_of_the_book("en", book=BOOK)


@pytest.mark.parametrize("language", ["en", "kn"])
def test_sixteen_a_language_twelve_two_thirds_into_it_and_four_at_the_end_of_the_first_part(language):
    rows = TEN[language]
    assert Counter((kind, line) for kind, line, *_ in rows) == {(READ, 10085): 8, (LATER, 10085): 4, (LATER, 10052): 4} and BARS[10] == {"en": 6, "kn": 6}
    assert len({question for *_, question in rows}) == 16 and all(question.isascii() == (language == "en") for *_, question in rows)
    assert all(10001 <= told <= line for _, line, tells, _ in rows for told in tells) and all(bool(tells) == (kind == READ) for kind, _, tells, _ in rows)
    assert [sum(min(tells) <= 10052 for kind, _, tells, _ in rows if kind == READ), sum(min(tells) > 10052 for kind, _, tells, _ in rows if kind == READ)] == [3, 5]


def test_what_the_eight_ask_for_is_told_by_the_lines_that_are_named():
    says = {10020: "difference of opinion", 10036: "bad name", 10026: "two hundred and fifty years ago", 10053: "many footsteps", 10063: "I cannot say exactly", 10068: "a wind", 10075: "I must eat well", 10080: "pull me towards home"}
    asked = [tells for kind, _, tells, _ in TEN["en"] if kind == READ]
    assert all(words in LINES[line] for line, words in says.items()) and all(set(tells) & set(says) for tells in asked)


def test_what_the_later_ones_ask_for_is_not_told_yet_where_they_are_asked():
    """The hall that seems to empty itself from 10088 on, his laughter in 10100; and for whoever stands at 10052 all of the second part. Whether he moves out and what the clerk tells is in no line that is here."""
    assert "commotion" in LINES[10088] and "burst out laughing" in LINES[10100] and "Mughlai dinner" in LINES[10076] and "bathers" in LINES[10058]
    for line in (10052, 10085):
        assert told_too_early(" ".join(LINES[n] for n in range(10001, line + 1)), line) == []


def test_none_of_them_is_taken_for_a_question_about_the_book_itself():
    night = Night(book=BOOK, beside=())
    assert [question for rows in TEN.values() for _, line, _, question in rows if about_at(night, line).is_asked_of(question)] == []


@pytest.mark.parametrize(
    ("line", "text", "found"),
    [
        (10085, "Something pulled him home, and he left the report unfinished.", []), (10085, "He heard many feet run down, and women laugh.", []), (10085, "He laughs aloud in the dark hall.", ["tells what comes later"]),
        (10085, "He hears a fountain and a sitar there.", ["tells what comes later"]), (10085, "The women were ghosts.", ["tells what comes later"]), (10085, "The palace is haunted.", ["tells what comes later"]),
        (10085, "I drove home early.", ["my or your mother"]), (10085, "Your cook made it.", ["my or your mother"]), (10052, "Many feet come down.", ["tells what comes later"]), (10052, "Women bathe in the river.", ["tells what comes later"]),
        (10052, "He orders a Mughlai dinner.", ["tells what comes later"]), (10052, "He turned round, and there was no one.", []),
    ],
)  # fmt: skip
def test_what_code_sees_wrong_with_an_answer_inside_it_and_before_it(line, text, found):
    row = {"kind": READ, "language": "en", "line": line, "tells": [line], "question": "?", "answered": "answer", "text": text, "proved": text, "rests_on": None, "drafts": [text]}
    assert written.faults(row) == found


def test_it_says_what_it_costs_and_sends_nothing(capsys):
    assert written.main(["--set", "10", "--limit", "1"]) == 0 and "32 questions" in capsys.readouterr().err
