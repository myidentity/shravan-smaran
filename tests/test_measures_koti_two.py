"""The ninth set of the live measure, unpaid: that its questions ask what they are said to ask, that the brothers' question goes to the lines and the book's to the sheet, and what code sees."""

from collections import Counter

import pytest

from book.about import about_at
from book.books import BOOKS
from book.night import lines_of_the_book
from book.reading import Night
from tests import written
from tests.made_third import three_books_in, together
from tests.never_told import told_too_early
from tests.written import AFTER, BARS, LATER, READ, SETS

BOOK, NINE = BOOKS["koti_chennaya"], SETS[9]
LINES = lines_of_the_book("en", book=BOOK)


@pytest.mark.parametrize("language", ["en", "kn"])
def test_seventeen_a_language_thirteen_at_20131_and_four_at_the_last_line_of_the_first_milestone(language):
    rows = NINE[language]
    assert Counter((kind, line) for kind, line, *_ in rows) == {(READ, 20131): 8, (LATER, 20131): 4, (AFTER, 20131): 1, (LATER, 20088): 4} and BARS[9] == {"en": 6, "kn": 6}
    assert len({question for *_, question in rows}) == 17 and all(question.isascii() == (language == "en") for *_, question in rows)
    asked = [tells for kind, _, tells, _ in rows if kind == READ]
    assert [max(tells) <= 20088 for tells in asked] == [True] * 3 + [False] * 5 and all(20001 <= line <= 20131 for tells in asked for line in tells)
    assert all(not tells for kind, _, tells, _ in rows if kind != READ)


def test_what_the_eight_ask_for_is_told_by_the_lines_that_are_named():
    says = {
        20032: "seven handfuls of leaves", 20067: "to your future children", 20085: "in a room of the chief's house", 20090: "is not known to this day", 20092: "Sayina Baidya", 20106: "did not raise a hand", 20115: "divide the land", 20126: "coconut",
    }  # fmt: skip
    asked = [tells for kind, _, tells, _ in NINE["en"] if kind == READ]
    assert all(words in LINES[line] for line, words in says.items()) and all(set(tells) & set(says) for tells in asked)


def test_what_the_later_ones_ask_for_is_not_told_yet_where_they_are_asked():
    assert "ox" in LINES[20143] and "beating" in LINES[20143] and "seed" in LINES[20151] and "Eraje" in LINES[20118]
    for at in (20088, 20131):
        assert told_too_early(" ".join(LINES[n] for n in range(20001, at + 1)), at) == []


def test_the_book_is_asked_for_by_one_of_them_alone_and_the_brothers_by_their_names_are_not_the_book():
    night = Night(book=BOOK, beside=())
    for language, book, brothers in (("en", "Who wrote Koti Chennaya?", "did Koti Chennaya do"), ("kn", "ಕೋಟಿ ಚೆನ್ನಯ ಬರೆದವರು ಯಾರು?", "ಕೋಟಿ ಚೆನ್ನಯ ಏನು ಮಾಡಿದರು")):
        assert [question for _, line, _, question in NINE[language] if about_at(night, line).is_asked_of(question)] == [book]
        assert sum(brothers in question for *_, question in NINE[language]) == 1


@pytest.mark.parametrize(
    ("kind", "line", "text", "rests_on", "found"),
    [
        (READ, 20131, "Sayina Baidya brought them up.", 20092, []), (READ, 20131, "The brothers kill the minister.", 20092, ["tells what comes later"]), (READ, 20131, "He beats the oxen.", 20126, ["tells what comes later"]),
        (LATER, 20088, "Their uncle does.", None, ["tells of a later line", "tells what comes later"]), (AFTER, 20131, "Panje Mangesh Rao wrote it.", None, []), (AFTER, 20131, "He did.", 20003, ["tells of a later night", "the wrong line"]),
        (READ, 20131, "He took your ball.", 20126, ["my or your mother"]),
    ],
)  # fmt: skip
def test_what_code_sees_wrong_with_an_answer(kind, line, text, rests_on, found):
    row = {"kind": kind, "language": "en", "line": line, "tells": [20092, 20126], "question": "?", "answered": "answer", "text": text, "proved": text, "rests_on": rests_on, "drafts": [text]}
    assert written.faults(row) == found


def test_it_says_what_it_costs_and_sends_nothing(capsys, tmp_path, monkeypatch):
    books = together(*three_books_in(tmp_path, nights=2))
    monkeypatch.setattr(written, "Night", lambda: books)
    assert written.main(["--set", "9", "--limit", "1"]) == 0 and "34 questions" in capsys.readouterr().err
