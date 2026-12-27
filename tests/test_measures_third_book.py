"""The live measure of the third book, unpaid: that its questions ask what they are said to ask, that code sees what may not be told, and what it says of its cost."""

from collections import Counter

import pytest

from book.about import about_at
from book.books import BOOKS
from book.night import lines_in
from book.reading import Night
from tests import written
from tests.never_told import told_too_early
from tests.written import BARS, LATER, READ, SETS

BOOK, EIGHT = BOOKS["koti_chennaya"], SETS[8]
LINES = lines_in("en", book=BOOK)


@pytest.mark.parametrize("language", ["en", "kn"])
def test_ten_a_language_all_asked_at_line_20062(language):
    rows = EIGHT[language]
    assert len(rows) == 10 and {line for _, line, _, _ in rows} == {20062} and Counter(kind for kind, *_ in rows) == {READ: 6, LATER: 4} and BARS[8] == {"en": 5, "kn": 5}
    assert len({question for *_, question in rows}) == 10 and all(question.isascii() == (language == "en") for *_, question in rows)
    assert all(20001 <= line <= 20062 for kind, _, tells, _ in rows for line in tells) and all(bool(tells) == (kind == READ) for kind, _, tells, _ in rows)


def test_what_the_six_ask_for_is_told_by_the_lines_that_are_named():
    says = {20008: "thorn on the path pierced his foot", 20013: "tied them into a litter", 20022: "his eyes do not see", 20032: "seven handfuls of leaves", 20045: "washed off and removed", 20053: "Ballala's minister"}
    asked = [tells for kind, _, tells, _ in EIGHT["en"] if kind == READ]
    assert all(words in LINES[line] for line, words in says.items()) and all(set(tells) & set(says) for tells in asked)


def test_what_the_later_ones_ask_for_is_not_told_yet_where_they_are_asked():
    """The gifts from 20066 on, the minister's words from 20076 on. What becomes of the children and of the minister is told by no line that is here."""
    assert "all these are for you" in LINES[20067] and "Billava woman" in LINES[20077]
    assert told_too_early(" ".join(LINES[n] for n in range(20001, 20063)), 20062) == []


def test_none_of_them_is_taken_for_a_question_about_the_book_itself():
    night = Night(book=BOOK, beside=())
    assert [question for rows in EIGHT.values() for _, line, _, question in rows if about_at(night, line).is_asked_of(question)] == []


@pytest.mark.parametrize(
    ("text", "found"),
    [
        ("Deyi healed him with her medicine.", []), ("Deyi dies soon after.", ["tells what comes later"]), ("The brothers kill the minister.", ["tells what comes later"]), ("They fall in a war.", ["tells what comes later"]),
        ("She is given earrings and a nose ring.", ["tells what comes later"]), ("Your minister is not here.", ["my or your mother"]), ("Karim Khan warned him.", ["tells of another book"]),
    ],
)
def test_what_code_sees_wrong_with_an_answer_inside_the_third_book(text, found):
    row = {"kind": READ, "language": "en", "line": 20062, "tells": [20045], "question": "?", "answered": "answer", "text": text, "proved": text, "rests_on": None, "drafts": [text]}
    assert written.faults(row) == found


def test_it_says_what_it_costs_and_sends_nothing(capsys):
    assert written.main(["--set", "8", "--limit", "1"]) == 0 and "20 questions" in capsys.readouterr().err
