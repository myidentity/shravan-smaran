"""Which line of the book stands under an answer in writing: chosen by a model, looked at by code, waited for a moment only."""

import asyncio
from types import SimpleNamespace

import pytest

from tests.stand_in import refused
from tests.worker_stand_ins import ANNA, BINA, Sarvam, club_in, notebook_of, now, play, press, purse_in, spend_everything, stands_on
from worker.judge import Judge


@pytest.fixture
def line_under(tmp_path, made_night):
    """Asks for the line under one answer; gives back (what came, the seconds it took)."""
    db = club_in(tmp_path)

    def ask(sarvam, person=BINA, line=7, purse=None):
        notebook = notebook_of(db, person)
        judge = Judge(sarvam, purse or purse_in(tmp_path), made_night, notebook)

        async def walk():
            began = now()
            found = await judge.line_under(notebook.ask(press(db, person, line=line, way="eye")), "Where is it?", "Under the mat.")
            took = now() - began
            await asyncio.sleep(60)
            return found, took

        return play(walk())

    return ask


@pytest.fixture
def in_slices(monkeypatch):
    monkeypatch.setattr("worker.told.LINES_AT_ONCE", 4)


def test_the_likeliest_line_is_taken_with_its_likelihood(line_under):
    found, _ = line_under(Sarvam(checks=[stands_on({5: 0.8, 6: 0.1}, none=0.1)]))
    assert (found.line, found.likelihood) == (5, 0.8)


@pytest.mark.parametrize("none", [0.3, 0.6])
def test_a_line_that_is_not_likelier_than_none_does_not_count(line_under, none):
    assert line_under(Sarvam(checks=[stands_on({5: 0.3, 6: 0.1}, none=none)]))[0] is None


@pytest.mark.parametrize(
    ("first", "second", "line"),
    [
        (stands_on({4: 0.5}, none=0.4), stands_on({8: 0.7}, none=0.2), 8),
        (stands_on({4: 0.8}, none=0.1), stands_on({8: 0.7}, none=0.2), 4),
        (stands_on({4: 0.45}, none=0.5), stands_on({8: 0.4}, none=0.3), 8),
        (stands_on({4: 0.2}, none=0.8), stands_on({8: 0.2}, none=0.7), None),
    ],
)
def test_each_stretch_is_measured_against_its_own_none_and_of_two_the_likelier_counts(line_under, in_slices, first, second, line):
    sarvam = Sarvam(checks=[first, second])
    found, took = line_under(sarvam, line=9)
    assert (found and found.line) == line
    assert len(sarvam.asked_to_check) == 2 and took == pytest.approx(0.2), "one after the other"


def test_a_line_that_the_book_does_not_have_in_her_language_is_none(line_under, made_night, monkeypatch):
    its_line, fifth = made_night.line, stands_on({5: 0.9}, none=0.1)
    monkeypatch.setattr(made_night, "line", lambda language, number: None if (language, number) == ("kn", 5) else its_line(language, number))
    assert line_under(Sarvam(checks=[fifth]))[0] is None and line_under(Sarvam(checks=[fifth]), person=ANNA)[0].line == 5


@pytest.mark.parametrize("name", ["001", "003", "008", "013", "999", "a line"])
def test_code_looks_once_more_that_the_line_may_be_told(line_under, name):
    assert line_under(Sarvam(checks=[stands_on({name: 0.9}, none=0.1)]))[0] is None


def test_both_requests_together_have_a_second_and_a_half(line_under, in_slices):
    slow = [(0.8, stands_on({4: 0.9}, none=0.1)), (0.8, stands_on({8: 0.95}, none=0.0))]
    found, took = line_under(Sarvam(checks=slow), line=9)
    assert found is None and took == pytest.approx(1.5)
    quick = [(0.7, stands_on({4: 0.9}, none=0.1)), (0.7, stands_on({8: 0.95}, none=0.0))]
    assert line_under(Sarvam(checks=quick), line=9)[0].line == 8


def test_after_the_time_nothing_more_is_sent_and_what_is_under_way_is_paid_at_its_true_cost(line_under, in_slices, tmp_path):
    sarvam = Sarvam(checks=[(2.0, stands_on({4: 0.9}, none=0.1))])
    assert line_under(sarvam, line=9)[0] is None
    assert len(sarvam.asked_to_check) == 1
    assert purse_in(tmp_path).spent() == pytest.approx(1000 * 4 / 1e6)


@pytest.mark.parametrize("answer", [refused(500), ValueError("x"), SimpleNamespace(answers={}, usage=SimpleNamespace(input_tokens=1))])
def test_whatever_goes_wrong_the_answer_comes_alone(line_under, answer):
    assert line_under(Sarvam(checks=[answer]))[0] is None


def test_without_money_the_answer_comes_alone(line_under, tmp_path):
    assert line_under(Sarvam(), purse=spend_everything(tmp_path))[0] is None


@pytest.mark.parametrize(
    ("person", "likelihood", "shown"), [(ANNA, 0.69, False), (ANNA, 0.7, True), (BINA, 0.69, True), (BINA, 0.2, True)]
)
def test_in_english_only_a_sure_line_is_shown_and_in_kannada_every_one(line_under, person, likelihood, shown):
    """Measured with the real models: in English the less likely ones were wrong too often."""
    found, _ = line_under(Sarvam(checks=[stands_on({5: likelihood}, none=0.1)]), person=person)
    assert (found is not None) == shown
