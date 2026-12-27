"""Questions in writing, answered in the server's process: taken at once, paid once, in their turn, and told when they are written down."""

import asyncio
import json
import logging
import sqlite3
import time

import pytest

from book.day import day_of
from book.sarvam import Plain
from server.limits import Limits
from tests.made_night import LINES
from tests.stand_in import refused, written
from tests.worker_stand_ins import (
    ANNA, BINA, CHITRA, Sarvam, club_in, looks, notebook_of, now, play, press, proof, purse_in, same, spend_everything, stands_on,
)
from worker import written as written_module
from worker.written import Whose, WrittenAnswers, written_answers

ANSWER = "He hid it under the mat."
NO_CHECK = "I couldn’t look that up just now. Please ask me again."
SECRET = "zibbledorf"
NOW = 1_798_000_000.0


def whose(person=ANNA, mark="a-mark"):
    return Whose(f"entry-x-own-{person}", mark)


class Desk:
    """The answers in writing of one store, and what the page was told of each."""

    def __init__(self, folder, night, sarvam=None, purse=None, limits=Limits(), db=None, **more):
        self.folder, self.sarvam, self.db = folder, sarvam or Sarvam(), db or club_in(folder)
        self.db.execute("UPDATE clubs SET alone = 1")
        self.answers = WrittenAnswers(
            db_path=folder / "club.db", night=night, client=self.sarvam, purse=purse or purse_in(folder), limits=limits,
            clock=lambda: NOW, **more,
        )
        self.told = []  # (when, message)

    def press(self, person=ANNA, typed=1, **more):
        return press(self.db, person, typed=typed, way="eye", **more)

    def take(self, ask, text="Where is the key?", person=ANNA, **more):
        self.answers.take(person, ask, text, whose(person, **more), lambda message: self.told.append((now(), message)))

    @property
    def messages(self):
        return [message for _, message in self.told]

    def stored(self):
        return [dict(row) for row in self.db.execute("SELECT * FROM questions ORDER BY id")]


@pytest.fixture
def run(tmp_path, made_night):
    def run(walk, **with_it):
        desk = Desk(tmp_path, made_night, **with_it)

        async def whole():
            await walk(desk)
            await asyncio.sleep(60)
            await desk.answers.close()

        play(whole())
        return desk

    return run


def test_a_question_is_answered_with_its_line_of_the_book_in_her_language_and_a_word_for_its_sound(run):
    async def walk(desk):
        desk.take(desk.press(person=BINA), "ಅದು ಎಲ್ಲಿದೆ?", person=BINA)
        assert desk.told == [] and desk.stored()[0]["heard"] == "ಅದು ಎಲ್ಲಿದೆ?", "it stands there at once, and nothing is told yet"

    sarvam = Sarvam(checks=[looks(), proof(), same(), stands_on({5: 0.9})], writings=[written("Under the mat."), written("ಚಾಪೆಯ ಕೆಳಗೆ.")])
    desk = run(walk, sarvam=sarvam)
    (message,), (row,) = desk.messages, desk.stored()
    assert message == {"t": "written", "kind": "answer", "text": "ಚಾಪೆಯ ಕೆಳಗೆ.", "book": LINES["kn"][5], "sound": row["sound"]}
    assert (row["kind"], row["answer"], row["rests_on"]) == ("answer", "ಚಾಪೆಯ ಕೆಳಗೆ.", 5)
    assert len(row["sound"]) > 40


def test_what_is_told_stands_in_the_store_before(run):
    async def walk(desk):
        ask, seen = desk.press(), []
        desk.answers.take(ANNA, ask, "Where?", whose(), lambda message: seen.append(desk.stored()[0]["answer"]))
        await asyncio.sleep(10)
        assert seen == [ANSWER]

    run(walk)


@pytest.mark.parametrize(
    ("checks", "kind"), [([looks(later=0.9, told=0.1)], "held"), ([looks(told=0.1)], "not_told"), ([refused(500)], "no_check")]
)
def test_a_fixed_sentence_has_no_line_no_sound_and_no_request_for_them(run, checks, kind):
    """Before "not told" one request asks whether a line that she has read answers the question itself, and before both one asks where a later line does (`test_worker_ahead.py`); here none does."""
    async def walk(desk):
        desk.take(desk.press())

    desk = run(walk, sarvam=Sarvam(checks=checks))
    (message,) = desk.messages
    assert (message["kind"], message["book"], message["sound"]) == (kind, None, None) and message["text"]
    assert len(desk.sarvam.asked_to_check) == {"not_told": 3, "held": 2, "no_check": 1}[kind]
    assert (desk.stored()[0]["sound"], desk.stored()[0]["rests_on"]) == (None, None)


def test_an_answer_that_no_line_tells_gives_way_to_the_line_and_the_next_question_knows_it(run):
    async def walk(desk):
        for typed, question in ((1, "Where is the key?"), (2, "And why?")):
            desk.take(desk.press(typed=typed), question)
            await asyncio.sleep(10)

    desk = run(walk, sarvam=Sarvam(checks=[looks(), proof(tells=0.1), stands_on({5: 0.9})]))
    assert desk.messages[0] == {"t": "written", "kind": "line", "text": "", "book": LINES["en"][5], "sound": None}
    row = desk.stored()[0]
    assert (row["kind"], row["answer"], row["rests_on"], row["sound"]) == ("line", "", 5, None)
    assert [message["content"] for message in desk.sarvam.asked_to_write[1]["messages"][1:]] == ["Where is the key?", LINES["en"][5], "And why?"]


def test_she_never_hears_of_a_club(run):
    async def walk(desk):
        desk.take(desk.press(), "What do the others say?")

    assert run(walk, sarvam=Sarvam(checks=[looks(about="friends")])).messages[0]["text"] == "Here it is only you and the book."


def test_a_line_that_has_no_words_in_her_language_is_not_shown_in_another(run):
    async def walk(desk):
        desk.take(desk.press(person=BINA), "?", person=BINA)

    desk = run(walk, sarvam=Sarvam(checks=[looks(), proof(), same(), stands_on({2: 0.9})], writings=[written("Nobody."), written("ಯಾರೂ ಇಲ್ಲ.")]))
    assert desk.messages[0]["kind"] == "answer" and desk.messages[0]["book"] is None and desk.stored()[0]["rests_on"] is None


def test_the_same_question_again_is_asked_and_paid_once_and_told_to_everybody_who_waits(run):
    async def walk(desk):
        ask = desk.press()
        desk.take(ask)
        desk.take(ask)
        await asyncio.sleep(0.15)
        desk.take(ask)
        await asyncio.sleep(10)
        assert len(desk.told) == 3
        paid = purse_in(desk.folder).spent()
        desk.take(ask, "Something else?")
        assert len(desk.told) == 3, "never before `take` has returned"
        await asyncio.sleep(0)
        assert len(desk.told) == 4 and purse_in(desk.folder).spent() == paid

    desk = run(walk)
    assert len(desk.sarvam.asked_to_write) == 1 and len(desk.stored()) == 1
    assert all(message == desk.messages[0] for message in desk.messages) and desk.messages[0]["text"] == ANSWER


def test_a_question_whose_program_ended_before_its_answer_is_answered_anew(run):
    async def walk(desk):
        ask = desk.press()
        notebook = notebook_of(desk.db, ANNA)
        notebook.write_question(notebook.ask(ask), "Where is the key?")
        desk.take(ask, "something else")

    desk = run(walk)
    assert desk.messages[0]["text"] == ANSWER and len(desk.stored()) == 1
    assert desk.sarvam.asked_to_write[0]["messages"][-1]["content"] == "Where is the key?"


def test_a_press_of_somebody_else_brings_nothing(run):
    async def walk(desk):
        with pytest.raises(LookupError):
            desk.take(desk.press(person=BINA), person=ANNA)

    assert run(walk).stored() == []


def test_the_question_of_somebody_else_that_is_under_way_is_told_to_nobody_but_her(run):
    async def walk(desk):
        ask = desk.press()
        desk.take(ask)
        with pytest.raises(LookupError):
            desk.take(ask, person=BINA)

    assert len(run(walk).told) == 1


def test_what_one_person_types_is_in_nothing_that_a_model_is_given_for_another(run):
    async def walk(desk):
        desk.take(desk.press(), f"What is the {SECRET}?")
        await asyncio.sleep(10)
        before = len(desk.sarvam.asked_to_check), len(desk.sarvam.asked_to_write)
        desk.take(desk.press(person=CHITRA), "And then?", person=CHITRA)
        await asyncio.sleep(10)
        given = desk.sarvam.asked_to_check[before[0] :], desk.sarvam.asked_to_write[before[1] :]
        assert len(given[0]) == 3 and len(given[1]) == 1 and SECRET not in repr(given)
        desk.take(desk.press(typed=2), "And then?")

    assert SECRET in repr(run(walk).sarvam.asked_to_write[-1])


def test_when_the_money_ends_on_the_way_it_says_over_and_the_question_can_be_asked_again(tmp_path, run):
    async def walk(desk):
        ask = desk.press()
        for _ in range(2):
            desk.take(ask)
            await asyncio.sleep(5)

    desk = run(walk, purse=spend_everything(tmp_path))
    assert desk.messages == [{"t": "written", "kind": "over", "text": "", "book": None, "sound": None}] * 2
    assert desk.stored()[0]["kind"] is None and desk.sarvam.asked_to_write == []


def ask_many(desk, count, first=1):
    for typed in range(first, first + count):
        desk.take(desk.press(typed=typed), mark=None)


def test_never_more_than_five_requests_are_under_way_and_sarvam_refuses_none(run):
    async def walk(desk):
        ask_many(desk, 12)

    desk = run(walk, sarvam=Sarvam())
    assert [message["kind"] for message in desk.messages] == ["answer"] * 12
    assert (desk.sarvam.most_at_once, desk.sarvam.too_many) == (5, 0)


def test_a_question_waits_fifteen_seconds_for_its_turn_and_then_gets_the_fixed_sentence(run):
    async def walk(desk):
        ask_many(desk, 3)
        await asyncio.sleep(14.9)
        assert desk.told == []
        await asyncio.sleep(0.2)
        assert [(message["kind"], message["text"]) for message in desk.messages] == [("no_check", NO_CHECK)] * 2

    desk = run(walk, sarvam=Sarvam(writings=[(19.0, written(ANSWER))]), limits=Limits(requests_at_once=2))
    assert [row["kind"] for row in desk.stored()] == ["answer", "no_check", "no_check"] and desk.messages[2]["text"] == ANSWER


def test_a_store_that_fails_leaves_nobody_waiting(run, monkeypatch):
    def fails(*answer):
        raise sqlite3.OperationalError("database is locked")

    async def walk(desk):
        monkeypatch.setattr("worker.notebook.Notebook.write_answer", fails)
        desk.take(desk.press())
        await asyncio.sleep(5)
        assert desk.messages == [{"t": "written", "kind": "no_check", "text": NO_CHECK, "book": None, "sound": None}]
        assert desk.answers.refuses(ANNA, whose()) is None

    run(walk)


def test_one_question_of_hers_at_a_time_and_three_of_an_address(run):
    async def walk(desk):
        assert desk.answers.refuses(ANNA, whose()) is None
        desk.take(desk.press())
        assert desk.answers.refuses(ANNA, whose()) == "busy"
        assert desk.answers.refuses(BINA, whose(BINA)) is None
        desk.take(desk.press(person=BINA), person=BINA)
        desk.take(desk.press(person=CHITRA), person=CHITRA)
        assert desk.answers.refuses(4, whose(4)) == "busy"
        assert desk.answers.refuses(4, whose(4, "another-mark")) is None
        assert desk.answers.refuses(4, whose(4, None)) is None
        await asyncio.sleep(10)
        assert desk.answers.refuses(ANNA, whose()) is None

    run(walk)


def test_whoever_comes_when_too_many_stand_in_line_is_sent_away(run):
    async def walk(desk):
        ask_many(desk, 4)  # two at Sarvam, two in line
        assert desk.answers.refuses(BINA, whose(BINA)) is None
        ask_many(desk, 1, first=5)
        assert desk.answers.refuses(BINA, whose(BINA)) == "busy"

    run(walk, sarvam=Sarvam(checks=[(3.0, looks())] * 5), limits=Limits(typed_in_turn=3))


def test_a_program_that_ends_leaves_nothing_under_way(run):
    async def walk(desk):
        ask_many(desk, 9)
        await asyncio.sleep(0.05)
        await desk.answers.close()
        await asyncio.sleep(0.05)
        assert len(asyncio.all_tasks()) == 1 or all(task.done() for task in asyncio.all_tasks() - {asyncio.current_task()})

    run(walk)


def test_what_she_typed_is_in_no_log_and_not_in_the_ledger(run, caplog, tmp_path):
    caplog.set_level(logging.DEBUG)

    async def walk(desk):
        for typed in range(4):
            desk.take(desk.press(typed=typed), f"What is the {SECRET}?")
            await asyncio.sleep(10)

    checks = [looks(), ValueError(SECRET), refused(500), looks(), ValueError(SECRET), looks(), proof(), stands_on({5: 0.9})]
    desk = run(walk, sarvam=Sarvam(checks=checks, writings=[written(f"The {SECRET}.")] * 4))
    assert SECRET in desk.sarvam.everything_asked
    assert SECRET not in caplog.text and not any(SECRET in repr(vars(record)) for record in caplog.records)
    assert SECRET not in (tmp_path / "ledger.jsonl").read_text() and json.loads((tmp_path / "ledger.jsonl").read_text().splitlines()[0])


def spent_by(folder, person, rupees, mark="a-mark"):
    """So much has gone for this person's talk today."""
    about = {"day": day_of(NOW), "whose": whose(person).room, "mark": mark}
    with purse_in(folder).hold("worker", "something", rupees, about=about) as entry:
        entry.settle("something", rupees)


def test_every_request_of_a_question_is_written_down_as_hers_and_of_her_address(run, tmp_path):
    async def walk(desk):
        desk.take(desk.press())

    run(walk, sarvam=Sarvam(checks=[looks(told=0.5), proof(), stands_on({5: 0.9})]))
    rows = [json.loads(row) for row in (tmp_path / "ledger.jsonl").read_text().splitlines()]
    assert len(rows) == 2 * 4, "the check, the writing, the proof, the line"
    assert {(row["whose"], row["mark"], row["day"]) for row in rows} == {(whose().room, "a-mark", day_of(NOW))}


def test_when_her_rupees_of_the_day_are_gone_she_is_refused_and_told_so_and_nobody_else_is(run, tmp_path):
    async def walk(desk):
        assert desk.answers.over(whose()) is None and desk.answers.refuses(ANNA, whose()) is None
        spent_by(tmp_path, ANNA, 7.99)
        assert desk.answers.over(whose()) == desk.answers.refuses(ANNA, whose()) == "all"
        assert desk.answers.over(whose(BINA)) is None and desk.answers.refuses(BINA, whose(BINA)) is None
        desk.take(desk.press())  # it was on its way already
        await asyncio.sleep(5)
        assert desk.messages[0]["kind"] == "over"

    assert run(walk).sarvam.asked_to_write == []


def test_when_only_the_last_rupees_of_the_day_are_left_she_can_still_type(run, tmp_path):
    async def walk(desk):
        for person in range(10, 16):
            spent_by(tmp_path, person, 5.0)
        elsewhere = whose(mark="another-mark")
        assert desk.answers.over(elsewhere) == "talk" and desk.answers.refuses(ANNA, elsewhere) is None
        desk.take(desk.press(), mark="another-mark")
        await asyncio.sleep(5)
        assert desk.messages[0]["kind"] == "answer"

    run(walk)


# For the server's program.

GIVEN = {"SARVAM_API_KEY": "a-made-up-key"}


@pytest.fixture
def make(tmp_path, made_night, monkeypatch):
    monkeypatch.setattr(written_module, "LEDGER", tmp_path / "ledger.jsonl")
    quiet = []
    monkeypatch.setattr(written_module, "keep_words_out", lambda: quiet.append(True))

    def make(env=GIVEN, limit=5):
        return written_answers(env, db_path=tmp_path / "club.db", night=made_night, limit=limit, limits=Limits(), clock=time.time), quiet

    return make


@pytest.mark.parametrize("limit", [None, 0, -1, "many", float("nan"), float("inf"), ""])
def test_without_a_limit_it_refuses_in_one_plain_sentence(make, limit):
    with pytest.raises(Plain, match="--limit"):
        make(limit=limit)


def test_without_a_key_it_refuses_in_one_plain_sentence(make):
    with pytest.raises(Plain, match="SARVAM_API_KEY"):
        make(env={})


@pytest.mark.parametrize("limit", [5, "5", 0.5])
async def test_with_both_it_stands_ready_and_keeps_words_out_of_the_servers_log(make, limit):
    answers, quiet = make(limit=limit)
    assert answers.refuses(ANNA, whose()) is None and quiet == [True]
    await answers.close()
