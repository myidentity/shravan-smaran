"""The rupees that asking may cost in a day: hers, her address's, everybody's, and the whole; the last ones for typed questions only."""

import asyncio
import json
import subprocess
import sys
from pathlib import Path

import pytest

from book.books import BOOKS
from book.day import day_of
from book.ledger import Ledger
from book.reading import Night
from server.limits import Limits
from server.settings import club_room
from tests.both_nights import the_book_of
from tests.made_night import night_in
from tests.worker_stand_ins import ANNA, BINA, LINK, Sarvam, club_in, notebook_of, press, purse_in
from worker.ahead import where_told
from worker.asking import OutOfMoney
from worker.checks import check
from worker.rests import rests_on
from worker.spending import Spending, Whose, most_of_a_question
from worker.told import told_to
from worker.writer import write

REPO = Path(__file__).parent.parent
NOW = 1_798_000_000.0
A_DAY = 24 * 3600
HERS, THERE = Whose("entry-x-own-1", "mark-1"), Whose("entry-x-own-2", "mark-1")
ELSEWHERE, UNKNOWN = Whose("entry-x-own-3", "mark-2"), Whose("entry-x-own-4", None)


class Till:
    """One ledger, and a clock that a test turns."""

    def __init__(self, folder, limit=100.0, **limits):
        self.now = NOW
        self.path, self.limits = folder / "ledger.jsonl", Limits(**limits)
        self.spending = Spending(purse_in(folder, limit=limit), self.limits, lambda: self.now, a_question=0.5)

    def spend(self, whose, rupees, typed=True, alone=True):
        with self.spending.purse(lambda: whose, typed=typed, alone=alone).take("sarvam-prism", rupees) as entry:
            entry.settle("so many tokens", rupees)

    def refused(self, whose, rupees, **more):
        before = Ledger(self.path).spent()
        try:
            self.spend(whose, rupees, **more)
        except OutOfMoney:
            assert Ledger(self.path).spent() == before
            return True
        return False


@pytest.fixture
def till(tmp_path):
    return lambda **limits: Till(tmp_path, **limits)


def test_every_row_says_whose_it_is_from_which_address_and_of_which_day(till):
    one = till()
    one.spend(HERS, 0.5)
    one.spend(UNKNOWN, 0.5)
    rows = [json.loads(row) for row in one.path.read_text().splitlines()]
    assert [(row["whose"], row["mark"]) for row in rows] == [(HERS.room, "mark-1")] * 2 + [(UNKNOWN.room, None)] * 2
    assert {row["day"] for row in rows} == {day_of(NOW)} and {row["command"] for row in rows} == {"worker"}


def test_one_person_has_eight_rupees_a_day(till):
    one = till()
    one.spend(HERS, 7.5)
    assert one.refused(HERS, 0.6) and not one.refused(HERS, 0.5) and not one.refused(THERE, 0.5)


def test_one_address_has_twenty(till):
    one = till(rupees_a_person=100.0)
    one.spend(HERS, 10)
    one.spend(THERE, 9.5)
    assert one.refused(HERS, 0.6) and one.refused(THERE, 0.6)
    assert not one.refused(ELSEWHERE, 0.6) and not one.refused(UNKNOWN, 0.6)


def test_everybody_together_has_forty_and_the_last_ten_are_for_typed_questions(till):
    one = till(rupees_a_person=100.0, rupees_an_address=100.0)
    one.spend(HERS, 29.5)
    assert one.refused(ELSEWHERE, 0.6, typed=False) and one.refused(ELSEWHERE, 0.6, typed=False, alone=False)
    one.spend(ELSEWHERE, 10)
    assert one.refused(UNKNOWN, 0.6) and not one.refused(UNKNOWN, 0.5)


def test_whoever_is_in_a_club_has_no_number_of_their_own(till):
    one = till()
    one.spend(HERS, 25, typed=False, alone=False)
    assert one.refused(HERS, 0.1, typed=False)
    assert not one.refused(HERS, 0.1, typed=False, alone=False)


def test_a_club_has_fifteen_and_the_others_go_on(till):
    one = till()
    alone_with, here = {"typed": False, "alone": False}, Whose("entry-x-own-1", "mark-1", "entry-x-club")
    one.spend(here, 9, **alone_with)
    one.spend(Whose("entry-x-club", None, "entry-x-club"), 5.5, **alone_with)
    assert one.refused(Whose("entry-x-own-2", None, "entry-x-club"), 0.6, **alone_with) and not one.refused(here, 0.5, **alone_with)
    assert not one.refused(Whose("entry-y-own-1", "mark-1", "entry-y-club"), 0.6, **alone_with), "another club"
    assert not one.refused(THERE, 0.6), "and whoever reads alone, from the same address"


def test_the_whole_limit_holds_for_every_day_and_for_the_making_of_the_book(till):
    one = till(limit=50.0)
    with Ledger(one.path, limit=100).hold("record", "bulbul:v4-flash", 49.0) as entry:
        entry.settle("a book", 49.0)
    assert not one.refused(HERS, 0.9), "a book counts for no day"
    assert one.refused(HERS, 0.2)
    one.now += 3 * A_DAY
    assert one.refused(HERS, 0.2)


def test_a_new_day_begins_at_five_in_india(till):
    one = till()
    midnight = NOW - (NOW + 5.5 * 3600) % A_DAY
    one.now = midnight + 4.99 * 3600
    one.spend(HERS, 8)
    assert one.refused(HERS, 0.1) and one.spending.over(HERS) == "all"
    one.now = midnight + 5.01 * 3600
    assert one.spending.over(HERS) is None and not one.refused(HERS, 0.1)


def test_a_request_counts_for_the_day_in_which_it_was_sent(till):
    one = till()
    with one.spending.purse(lambda: HERS, typed=True, alone=True).take("sarvam-prism", 2.0) as entry:
        one.now += A_DAY
        entry.settle("so many tokens", 1.0)
    assert Ledger(one.path).sums().of(day_of(NOW)) == 1.0 and Ledger(one.path).sums().of(day_of(one.now)) == 0


@pytest.mark.parametrize(
    ("spent", "asked", "over"),
    [
        ([], HERS, None),
        ([(HERS, 7.4)], HERS, None),
        ([(HERS, 7.6)], HERS, "all"),  # no question can be paid any more: the least one needs half a rupee
        ([(HERS, 7.6)], THERE, None),
        ([(HERS, 7), (THERE, 7), (Whose("r", "mark-1"), 5.6)], Whose("s", "mark-1"), "all"),
        ([(HERS, 7), (THERE, 7), (Whose("r", "mark-1"), 5.6)], ELSEWHERE, None),
        ([(Whose(f"r{n}", f"m{n}"), 7.4) for n in range(4)], ELSEWHERE, "talk"),
        ([(Whose(f"r{n}", f"m{n}"), 7.36) for n in range(4)], ELSEWHERE, None),
        ([(Whose(f"r{n}", f"m{n}"), 7.92) for n in range(5)], ELSEWHERE, "all"),
    ],
)
def test_what_is_used_up_is_said_before_she_asks_in_vain(till, spent, asked, over):
    one = till()
    for whose, rupees in spent:
        one.spend(whose, rupees)
    assert one.spending.over(asked) == over


def test_in_a_club_it_is_the_clubs_sum_that_is_used_up_and_not_that_of_one_of_them(till):
    one, club = till(), "entry-y-club"
    hers, theirs = Whose("entry-y-own-1", None, club), Whose("entry-y-own-2", None, club)
    one.spend(hers, 9, alone=False)
    assert one.spending.over(hers) is None, "more than somebody who reads alone may use up"
    one.spend(theirs, 5.6, alone=False)
    assert one.spending.over(hers) == "all" and one.spending.over(Whose("entry-z-own-3", None, "entry-z-club")) is None


def test_when_the_whole_is_spent_everything_is_over(till):
    one = till(limit=3.0)
    one.spend(HERS, 2.6)
    assert one.spending.over(ELSEWHERE) == "all"


def test_a_question_that_is_under_way_does_not_say_that_the_day_is_over(till):
    """It is entered at the most it can cost, which is much more than it will."""
    one = till()
    one.spend(HERS, 7)
    with one.spending.purse(lambda: HERS, typed=True, alone=True).take("sarvam-prism", 1.0) as entry:
        assert one.refused(HERS, 0.1) and one.spending.over(HERS) is None
        entry.settle("so many tokens", 0.1)
    assert one.spending.over(HERS) is None


@pytest.mark.parametrize("nights", [1, 2])
def test_what_a_question_can_need_is_reckoned_from_the_longest_text_up_to_the_last_line_that_is_here(tmp_path, nights):
    made_night = night_in(tmp_path / "book", nights=nights)
    db = club_in(tmp_path)
    notebook, purse = notebook_of(db, BINA), purse_in(tmp_path)
    told = told_to(notebook.ask(press(db, BINA, line={1: 13, 2: 21}[nights], way="eye")), "ನಿಮ್ಮಲ್ಲಿ ಯಾವ ಪುಸ್ತಕಗಳಿವೆ?", made_night, notebook)  # one that asks for the shelf: its books stand before the lines then

    async def ask():
        await asyncio.gather(write(Sarvam(), purse, told.to_write), check(Sarvam(), purse, told.state, told.questions))

    asyncio.run(ask())
    first_rows = {row["request"]: row for row in reversed([json.loads(row) for row in purse.path.read_text().splitlines()])}
    at_once = sum(row["rupees"] for row in first_rows.values())
    assert at_once <= most_of_a_question(made_night) < 2 * at_once


@pytest.mark.parametrize("at", ["its first line", "its last line"])
def test_the_look_for_the_line_that_tells_it_beside_the_writing_is_reckoned_too(tmp_path, at):
    """Each line stands in that request twice: before the last line those that she has read, before the first one all that is to come. In a book of which every line is read to her."""
    book, purse = Night(book=BOOKS["koti_chennaya"]), purse_in(tmp_path)
    notebook, sarvam = notebook_of(club_in(tmp_path), BINA), Sarvam()
    ask = notebook.ask(press(notebook._db, BINA, line=book.first if at == "its first line" else book.nights[-1].last, way="eye"))
    told = told_to(ask, "ದೇಯಿ ಯಾರು?", book, notebook)

    def begin(state, asked):
        return asyncio.create_task(check(sarvam, purse, state, asked))

    async def walk():
        look = where_told(told, ask, book, begin) if at == "its first line" else rests_on(told, None, ask, begin)
        await asyncio.gather(write(sarvam, purse, told.to_write), look)

    asyncio.run(walk())
    as_held = {row["request"]: row["rupees"] for row in reversed([json.loads(row) for row in purse.path.read_text().splitlines()])}
    assert len(sarvam.asked_to_check) == 1 and len(as_held) == 2 and sum(as_held.values()) <= most_of_a_question(book)


def test_with_night_two_here_a_question_can_need_more_than_with_night_one_alone(tmp_path):
    """Else whoever has come to its end begins one for which the day's last rupees are not enough."""
    one, both = (most_of_a_question(the_book_of(nights, tmp_path / str(nights))) for nights in (1, 2))
    assert one < both < 2 * one


def test_whose_it_is_comes_from_the_store(tmp_path):
    db = club_in(tmp_path)
    notebook = notebook_of(db, ANNA)
    room = notebook.whose().room
    assert room.startswith("entry-") and room.endswith("-own-1") and LINK not in room and notebook.whose().mark is None
    db.execute("INSERT INTO seen (person, at, mark) VALUES (?, 0, 'mark-7')", (ANNA,))
    assert notebook.whose() == Whose(room, "mark-7", club_room(LINK)) and notebook_of(db, BINA).whose().mark is None
    db.execute("UPDATE clubs SET alone = 1")
    assert notebook.whose() == Whose(room, "mark-7", own=True), "whoever reads alone is in no club"


ONE_PROGRAM = """
import sys
from server.limits import Limits
from server.settings import club_room
from worker.asking import OutOfMoney, Purse
from worker.spending import Spending, Whose

spending = Spending(Purse(sys.argv[1], limit=100), Limits(rupees_a_day=4, rupees_for_typing=0), lambda: 1_798_000_000.0, a_question=0.5)
purse = spending.purse(lambda: Whose(sys.argv[2], sys.argv[2]), typed=True, alone=True)
print("ready", flush=True)
sys.stdin.readline()
try:
    while True:
        with purse.take("sarvam-prism", 0.005) as entry:
            entry.settle("so many tokens", 0.005)
except OutOfMoney:
    print("stopped")
"""


def test_two_programs_at_once_cannot_pass_the_day_together(tmp_path):
    ledger = tmp_path / "ledger.jsonl"
    pipes = {"cwd": REPO, "stdin": subprocess.PIPE, "stdout": subprocess.PIPE, "text": True}
    running = [subprocess.Popen([sys.executable, "-c", ONE_PROGRAM, ledger, name], **pipes) for name in ("a", "b")]
    assert [program.stdout.readline() for program in running] == ["ready\n"] * 2
    for program in running:
        program.stdin.write("go\n")
        program.stdin.flush()
    assert [program.communicate(timeout=60)[0] for program in running] == ["stopped\n"] * 2
    sums = Ledger(ledger).sums()
    assert sums.of(day_of(NOW)) == pytest.approx(4.0)
    assert min(sums.of(day_of(NOW), whose=name) for name in ("a", "b")) > 0, "both were at it"
