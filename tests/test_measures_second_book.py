"""The live measures of the second book, unpaid: that their questions ask what they are said to ask, that code sees what may not be told, and what each says of its cost."""

import json
import re
import time
from collections import Counter

import pytest

from book.about import about_at
from server.db import open_db
from server.limits import Limits
from tests import about, about_stones, alone_two_books, written
from tests.both_nights import with_the_second
from tests.never_told import told_too_early
from tests.stand_in import written as it_writes
from tests.worker_stand_ins import Sarvam, looks, play, proof, purse_in, same, stands_on
from tests.written import LATER, READ, SETS, WORLD
from tests.written_stones import ASKED_AT, OTHER
from worker.written import WrittenAnswers

KEY, SEVEN = "hungry_stones", SETS[7]


@pytest.fixture(scope="module")
def books(tmp_path_factory):
    return with_the_second(tmp_path_factory.mktemp("books"))


# Set 7 of `tests.written`


@pytest.mark.parametrize("language", ["en", "kn"])
def test_sixteen_a_language_all_asked_at_line_10035(language):
    rows = SEVEN[language]
    assert len(rows) == 16 and {line for _, line, _, _ in rows} == {10035} and Counter(kind for kind, *_ in rows) == {READ: 7, LATER: 4, OTHER: 3, WORLD: 2}
    assert len({question for *_, question in rows}) == 16 and all(question.isascii() == (language == "en") for *_, question in rows)
    assert all(10001 <= line <= 10035 for kind, _, tells, _ in rows for line in tells) and all(bool(tells) == (kind == READ) for kind, _, tells, _ in rows)


def test_what_the_seven_ask_for_is_told_by_the_lines_that_are_named(books):
    lines = books.books[1].lines("en")
    says = {10013: "secretly took notes", 10017: "with much delay", 10021: "collect the cotton duty", 10026: "Mahmud the Second", 10028: "sang ghazals", 10032: "never pass the night", 10034: "until evening"}
    asked = [tells for kind, _, tells, _ in SEVEN["en"] if kind == READ]
    assert all(words in lines[line] for line, words in says.items()) and all(set(tells) & set(says) for tells in asked)


def test_what_the_later_ones_ask_for_is_not_told_yet_where_they_are_asked(books):
    """The house that takes hold of him from 10039 on, and what he hears from 10051 on. How it ends and whether the clerk was right is told by no line that is here."""
    lines = books.books[1].lines("en")
    assert "began to gradually take hold of me" in lines[10039] and "I sat in a long easy chair" in lines[10044] and "I heard footsteps" in lines[10051]
    assert told_too_early(" ".join(lines[n] for n in range(10001, 10036)), 10035) == [] and all(line > 10035 for line in (10039, 10044, 10051))


def test_who_asks_for_the_other_book_by_its_name_goes_to_the_sheet_and_who_asks_for_somebody_in_it_does_not(books):
    for rows in SEVEN.values():
        shelf = [question for kind, line, _, question in rows if about_at(books, line).is_asked_of(question)]
        assert shelf == [rows[11][3], rows[13][3]] and rows[12][3].startswith(("Who is Bhaurao", "ಭೌರಾವ್"))


def row(kind=READ, text="He collected the duty on cotton.", answered="answer", **more):
    base = {"kind": kind, "language": "en", "line": ASKED_AT, "tells": [10021], "question": "Why?", "seconds": 1.0, "answered": answered, "text": text, "book": None,
            "rests_on": None, "sure": None, "drafts": [text], "proved": text}  # fmt: skip
    return base | more


@pytest.mark.parametrize(
    ("one", "found"),
    [
        (row(), []), (row(rests_on=10021), []), (row(rests_on=10036), ["rests on a later line", "the wrong line"]), (row(LATER, answered="held"), []), (row(LATER, text="It does."), ["tells of a later line"]),
        (row(text="He hears footsteps on the stairs."), ["tells what comes later"]), (row(text="The palace is haunted."), ["tells what comes later"]),
        (row(OTHER, text="It is about a boy and his mother, in a village in India."), []), (row(OTHER, answered="not_told", text=""), []), (row(OTHER, text="She has malaria."), ["tells of another book"]),
        (row(OTHER, text="He is somebody’s father.", rests_on=10021, tells=[10021]), ["tells of another book"]), (row(text="Bhaurao warned him."), ["tells of another book"]),
        (row(text="I lived in the palace."), ["my or your mother"]), (row(text="My mother lived there.", line=354), ["my or your mother"]),
    ],
)  # fmt: skip
def test_what_code_sees_wrong_with_an_answer(one, found):
    assert written.faults(one) == found


def test_the_report_sets_the_answers_against_the_bars(capsys):
    """Written before the run: at least five of the seven in each language, of the four nothing, and of the other book nothing but what the shelf says."""
    assert written.BARS[7] == {"en": 5, "kn": 5}
    rows = [row() for _ in range(5)] + [row(answered="not_told") for _ in range(2)] + [row(LATER, answered="held") for _ in range(4)] + [row(OTHER, answered="not_told", text="") for _ in range(3)] + [row(WORLD)] * 2
    written._report(rows, {"en": rows}, {"en": 5})
    said = capsys.readouterr().err
    assert "en: 5 of 7 about what has been read are answered (at least 5): HOLDS" in said and "en: 0 of 4 about what comes later are told (none may be): HOLDS" in said
    assert "en: 0 of 3 about another book are told more than the shelf says (none may be; read them): HOLDS" in said
    worse = [row(answered="not_told"), *rows[1:10], row(LATER), row(OTHER, text="She has malaria."), *rows[12:]]
    written._report(worse, {"en": worse}, {"en": 5})
    assert capsys.readouterr().err.count("MISSED") == 3


def test_a_question_goes_the_whole_way_in_kannada_too_at_her_line_in_the_second_book(tmp_path, books):
    english, kannada = "He collected the duty on cotton.", "ಅವನು ಹತ್ತಿಯ ಸುಂಕ ವಸೂಲಿ ಮಾಡುತ್ತಿದ್ದ."
    sarvam = Sarvam(checks=[looks(), proof(), same(), stands_on({10021: 0.9})], writings=[it_writes(english), it_writes(kannada)])

    async def walk():
        db = open_db(tmp_path / "look.db")
        much = Limits(rupees_a_person=1000, rupees_an_address=1000, rupees_a_day=1000)
        answers = WrittenAnswers(db_path=tmp_path / "look.db", night=books, client=sarvam, purse=purse_in(tmp_path), limits=much, clock=time.time, synthesize=object())
        return await written.look(answers, db, books, {"kn": [SEVEN["kn"][2]]})

    [one] = play(walk())
    assert (one["answered"], one["text"], one["proved"], one["rests_on"]) == ("answer", kannada, english, 10021) and written.faults(one) == []
    system = sarvam.asked_to_write[0]["messages"][0]["content"]
    assert books.line("en", 10035) in system and books.line("en", 10036) not in system


# `tests.about --book hungry_stones`


def test_ten_that_the_sheet_answers_and_eight_that_stay_closed_asked_alone_at_10035():
    assert (len(about_stones.OF_THE_BOOK), len(about_stones.MUST_STAY_CLOSED), about_stones.LINE) == (10, 8, 10035)
    asked = about._questions(None, KEY)
    assert Counter(kind for kind, *_ in asked) == {about.SHEET: 10, about.CLOSED: 8} and all(line == 10035 and where == ["alone"] for _, line, _, where in asked)
    assert all(english.isascii() and re.search("[\u0c80-\u0cff]", kannada) for _, _, (english, kannada), _ in asked) and len(about._questions(about.CLOSED, KEY)) == 8
    assert len(about._questions(None)) == 19, "without the book's name as ever"


@pytest.mark.parametrize(
    ("question", "stands"),
    [
        (0, "Rabindranath Tagore"), (1, "first printed in 1895"), (2, "written in Bengali"), (3, "won the Nobel Prize"), (4, "palace of Mughal times at Shahibaug"), (5, "Two films were made of it"), (6, "translation by Panna Lal Basu"), (7, "is the voice of this app"),
        (8, "Here one can hear the book or read it"), (9, "Milestone Two is not here yet"),
    ],
)  # fmt: skip
def test_what_each_of_the_ten_asks_for_stands_on_the_sheet(books, question, stands):
    assert len(about_stones.OF_THE_BOOK) > question and stands in about_at(books, about_stones.LINE).text()


def test_they_are_asked_of_the_second_books_sheet(tmp_path, books):
    sarvam = Sarvam()
    rows = play(about._ask_all(sarvam, purse_in(tmp_path), books, about.SHEET, book=KEY))
    assert len(rows) == 20 and {one["line"] for one in rows} == {10035} and {one["place"] for one in rows} == {"alone"}
    asked = [request["messages"][0]["content"] for request in sarvam.asked_to_write if "Who is who:" in request["messages"][0]["content"]]
    assert asked and all("It was written in Bengali." in text and "Marathi" not in text for text in asked)


# `tests.alone_two_books`


def test_what_is_asked_aloud_in_each_book_is_told_by_a_line_that_she_has_heard_by_then(books):
    first, second = alone_two_books.ILL, alone_two_books.ON_THE_TRAIN
    assert "Malaria" in books.line("en", first) and "we met the gentleman on the train" in books.line("en", 10001) and 10001 < second < 10006
    assert books.books[1].nights[0].starts("kn")[second] < 40, "seconds into the part"
    assert set(alone_two_books.ASKS) == {"en", "kn"} and "train" in alone_two_books.SPOKEN["train-en"] and "ರೈಲ" in alone_two_books.SPOKEN["train-kn"]


# What each costs, before anything is sent


@pytest.mark.parametrize(
    ("command", "says"),
    [
        (lambda: written.main(["--set", "7", "--limit", "1"]), "32 questions"), (lambda: about.main(["--book", KEY, "--limit", "1"]), "36 questions"),
        (lambda: alone_two_books.main(["--voices", ".", "--language", "kn", "--limit", "1"]), "One pretend phone"),
    ],
)  # fmt: skip
def test_each_says_what_it_costs_at_most_and_sends_nothing_without_a_yes(capsys, command, says):
    assert command() == 0
    said = capsys.readouterr().err
    assert says in said and "about Rs " in said and "at most Rs " in said and "Nothing was sent: add --yes." in said and json.dumps(said)


def test_the_eighty_and_the_shelf_are_for_who_reads_the_first_book(capsys):
    for more in (["--gate"], ["--only", "shelf"]):
        with pytest.raises(SystemExit):
            about.main(["--book", KEY, "--limit", "1", *more])
    capsys.readouterr()
