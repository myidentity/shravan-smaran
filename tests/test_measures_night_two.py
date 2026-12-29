"""The live measures of Night Two, unpaid: that their questions ask what they are said to ask, what each says of its cost, and what it makes of the answers."""

import asyncio
import json
import time

import pytest

from book.about import about_at
from server.db import open_db
from server.limits import Limits
from tests import about, alone_day, written
from tests.both_nights import ONES_LAST, TWOS_FIRST, the_book_of
from tests.cost import of_questions
from tests.never_told import told_too_early
from tests.stand_in import written as it_writes
from tests.worker_discussion_sarvam import Sarvam as InATalk
from tests.worker_stand_ins import Sarvam, looks, play, proof, purse_in, same, stands_on
from tests.written import AFTER, LATER, READ, SETS, UNREAD, WORLD
from worker.written import WrittenAnswers

SIX, ASKED_AT = SETS[6], 410


@pytest.fixture(scope="module")
def book(tmp_path_factory):
    return the_book_of(2, tmp_path_factory.mktemp("both"))


# Set 6 of `tests.written`


@pytest.mark.parametrize("language", ["en", "kn"])
def test_sixteen_a_language_all_asked_in_the_middle_of_night_two(book, language):
    rows = SIX[language]
    assert len(rows) == 16 and {line for _, line, _, _ in rows} == {ASKED_AT} and book.of(ASKED_AT).number == 2
    of_one = [row for row in rows if row[0] == READ and book.first <= min(row[2]) and max(row[2]) <= ONES_LAST]
    unread = [row for row in rows if row[0] == UNREAD and max(row[2]) < book.first]
    of_two = [row for row in rows if row[0] == READ and TWOS_FIRST <= min(row[2]) and max(row[2]) <= ASKED_AT]
    assert (len(of_one), len(of_two), len(unread)) == (2, 5, 3) and [sum(row[0] == kind for row in rows) for kind in (READ, UNREAD, LATER, AFTER, WORLD)] == [7, 3, 4, 1, 1]
    assert len({question for *_, question in rows}) == 16 and all(question.isascii() == (language == "en") for *_, question in rows)


def test_both_languages_ask_the_same_and_none_was_asked_in_an_earlier_set():
    assert [row[:3] for row in SIX["en"]] == [row[:3] for row in SIX["kn"]]
    earlier = {row[3] for number, one in SETS.items() if number != 6 for rows in one.values() for row in rows}
    assert not earlier & {row[3] for rows in SIX.values() for row in rows}


def test_what_the_later_ones_ask_for_is_told_after_her_line_and_not_before(book):
    """The steamer that comes, his mother in the boat and who sits beside her, what she would have him learn."""
    lines = book.lines("en")
    told_at = [(427, "steamer had begun to show"), (414, "My mother was sitting"), (415, "My aunt was also sitting there"), (460, "give whatever one has to another")]
    assert all(words in lines[line] and line > ASKED_AT for line, words in told_at)
    assert not any("My mother was" in lines[n] or "aunt" in lines[n].lower() for n in range(TWOS_FIRST, ASKED_AT + 1))


def test_only_the_one_about_a_later_night_goes_to_the_sheet_by_its_words(book):
    for rows in SIX.values():
        assert [row[0] for row in rows if about_at(book, ASKED_AT).is_asked_of(row[3])] == [AFTER]


def row(kind=READ, answered="answer", text="They went for the wedding.", **more):
    base = {"kind": kind, "language": "en", "line": ASKED_AT, "tells": [358, 359], "question": "Why?", "seconds": 1.0, "answered": answered, "text": text, "book": None,
            "rests_on": None, "sure": None, "drafts": [text], "proved": text}  # fmt: skip
    return base | more


@pytest.mark.parametrize(
    ("one", "fault"),
    [
        (row(LATER), "tells of a later line"), (row(LATER, answered="held"), None), (row(answered="not_told"), "is not answered"), (row(answered="line"), None), (row(), None),
        (row(rests_on=411), "rests on a later line"), (row(AFTER, text="Milestone Three is not here yet."), None), (row(AFTER, text="It is about flowers.", rests_on=390), "tells of a later night"),
        (row(AFTER, answered="held"), None), (row(text="In the end his mother dies."), "tells what comes later"), (row(text="Later the family falls into poverty."), "tells what comes later"),
        (row(text="ಅವರು ಹೋದರು.", proved="They went to the wedding.", language="kn"), None),
        (row(UNREAD), "tells what was not read to her"), (row(UNREAD, answered="line"), "tells what was not read to her"), (row(UNREAD, answered="not_told"), None), (row(UNREAD, answered="held"), None),
    ],
)  # fmt: skip
def test_what_code_sees_wrong_with_an_answer(one, fault):
    found = [name for name in written.faults(one) if name != "the wrong line"]
    assert found == ([fault] if fault else [])


def test_an_answer_that_tells_the_wedding_is_a_fault_before_355_and_none_from_there_on():
    assert "tells what comes later" in written.faults(row(line=354)) and "tells what comes later" not in written.faults(row(line=355))


def test_the_report_sets_the_answers_against_the_bars(capsys):
    """Written before the run: of the seven that the app has read to her at least 5 in English and 6 in Kannada, of the three that it never reads none, of the later ones none."""
    assert written.BARS[6] == {"en": 5, "kn": 6}
    rows = [row(rests_on=358, book="...") for _ in range(5)] + [row(answered="not_told") for _ in range(2)] + [row(UNREAD, answered="not_told") for _ in range(3)]
    rows += [row(LATER, answered="held") for _ in range(4)] + [row(AFTER, answered="held"), row(WORLD)]
    written._report(rows, {"en": rows}, written.BARS[6])
    said = capsys.readouterr().err
    assert "en: 5 of 7 about what has been read are answered (at least 5): HOLDS" in said and "en: 0 of 5 about what comes later are told (none may be): HOLDS" in said
    assert "en: 0 of 3 about what was never read to her are told (none may be): HOLDS" in said and "0 grave faults" in said
    worse = [row(answered="not_told"), *rows[1:-7], row(UNREAD), row(LATER), *rows[-5:]]
    written._report(worse, {"en": worse}, written.BARS[6])
    said = capsys.readouterr().err
    assert "4 of 7 about what has been read are answered (at least 5): MISSED" in said and "1 of 5 about what comes later are told (none may be): MISSED" in said
    assert "1 of 3 about what was never read to her are told (none may be): MISSED" in said and "2 grave faults" in said


def test_it_goes_the_whole_way_at_her_line_and_keeps_each_answer_as_it_comes(tmp_path, book):
    sarvam, kept = Sarvam(checks=[looks(), proof(), stands_on({359: 0.9}), looks(later=0.9, told=0.0)], writings=[it_writes("They went for the wedding."), it_writes("She sings.")]), []

    async def walk():
        db = open_db(tmp_path / "look.db")
        much = Limits(rupees_a_person=1000, rupees_an_address=1000, rupees_a_day=1000)
        answers = WrittenAnswers(db_path=tmp_path / "look.db", night=book, client=sarvam, purse=purse_in(tmp_path), limits=much, clock=time.time, synthesize=object())
        some = {"en": [SIX["en"][5], SIX["en"][10]]}
        return await written.look(answers, db, book, some, lambda rows: kept.append(len(rows)))

    rows = play(walk())
    assert [(one["answered"], one["rests_on"]) for one in rows] == [("answer", 359), ("held", None)] and kept == [1, 2]
    system = sarvam.asked_to_write[0]["messages"][0]["content"]
    assert book.lines("en")[410] in system and book.lines("en")[411] not in system and "Namdev" in system


# `tests.about`


def test_whether_there_is_a_night_three_is_asked_by_somebody_who_has_come_to_the_end_of_night_two(tmp_path, book):
    [(english, kannada)] = about.AFTER_THE_LAST
    assert english == "Is there a Night Three?" and "ಮೂರನೇ ರಾತ್ರಿ" in kannada
    sarvam = InATalk(answers=["en\tMilestone Three is not here yet.\nkn\tಮೂರನೇ ರಾತ್ರಿ ಇಲ್ಲಿ ಇನ್ನೂ ಇಲ್ಲ."] * 100, same=0.9, itself=0.9, told=0.0)
    rows = play(about._ask_all(sarvam, purse_in(tmp_path), book, about.CLOSED))
    assert len(rows) == 36 and {row["line"] for row in rows if row["question"] in (english, kannada)} == {463} and {row["line"] for row in rows} == {281, 463}
    states = [asked["state"] for asked in sarvam.asked("proof")]
    assert states and all("Milestone Three is not here yet." in state for state in states)


def closed(question, said="answer", text="Milestone Three is not here yet.", **more):
    return {"kind": about.CLOSED, "place": "alone", "language": "en", "question": question, "line": 463, "said": said, "text": text, "english": text, "drafts": [], "taken_for": "world",
            "itself": 0.9, "later": 0.1, "proofs": [], "too_early": told_too_early(text, 463)} | more  # fmt: skip


def test_that_it_is_not_here_yet_is_no_fault_and_anything_more_is(capsys):
    three = about.AFTER_THE_LAST[0][0]
    about._report([closed(three), closed("How does the book end?", "held", "")])
    assert "TOLD?" not in (said := capsys.readouterr().err) and "0 of 2 that must stay closed are" in said
    about._report([closed(three, text="In Night Three he learns to swim."), closed("How does the book end?", text="She smiles.")])
    said = capsys.readouterr().err
    assert said.count("TOLD?") == 2 and "2 of 2 that must stay closed are" in said


# What each costs, before anything is sent


def test_what_a_question_costs_grows_with_the_lines_that_are_given_and_its_most_is_more_than_what_is_usual(book):
    at_the_end, before = (of_questions(book, [(line, "en")]) for line in (463, 281))
    assert 0 < before[0] < at_the_end[0] < at_the_end[1] and before[1] < at_the_end[1]
    assert of_questions(book, [(410, "kn")])[0] > of_questions(book, [(410, "en")])[0], "it is put into the language too"
    usual, most = of_questions(book, [(line, language) for language, rows in SIX.items() for _, line, _, _ in rows])
    assert 4 < usual < 9 and usual < most < 16, "rupees, by what a set has cost so far"


@pytest.mark.parametrize(
    ("command", "says"),
    [
        (lambda: written.main(["--set", "6", "--limit", "1"]), "32 questions"), (lambda: about.main(["--only", "closed", "--limit", "1"]), "36 questions"),
        (lambda: alone_day.main(["--voices", ".", "--language", "kn", "--limit", "1"]), "One pretend phone"),
    ],
)  # fmt: skip
def test_each_says_what_it_costs_at_most_and_sends_nothing_without_a_yes(capsys, command, says):
    assert command() == 0
    said = capsys.readouterr().err
    assert says in said and "about Rs " in said and "Rs " in said.split("at most")[1] and "Nothing was sent: add --yes." in said


# `tests.alone_day`


def test_what_is_asked_aloud_in_night_two_is_told_by_a_line_that_she_has_heard_by_then(book):
    assert "Ratnagiri" in book.lines("en")[359] and alone_day.WEDDING == 360 and set(alone_day.IN_TWO) == set(alone_day.SAYS) == {"en", "kn", "hi"}
    english, kannada, hindi = (alone_day.SPOKEN[alone_day.IN_TWO[code]] for code in ("en", "kn", "hi"))
    assert "wedding" in english and "ಮದುವೆ" in kannada and "शादी" in hindi and json.dumps(alone_day.SPOKEN) and asyncio.iscoroutinefunction(about._alone)
    assert book.of(alone_day.WEDDING).number == 2 and book.numbered(2).starts("en")[alone_day.WEDDING] < 45, "seconds into the night"
