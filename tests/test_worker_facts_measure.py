"""The measure of what Svaram puts right, with a stand-in for Sarvam: that it measures what it says it does. Nothing is paid."""

import asyncio
import json

import pytest

from book.languages import LANGUAGES, foreign_letter
from book.reading import Night
from tests import facts
from tests.stand_in import refused
from tests.worker_discussion_sarvam import HARMLESS, Sarvam
from tests.worker_stand_ins import play, purse_in, spend_everything


def test_thirty_remarks_ten_wrong_and_twenty_harmless_in_both_languages():
    kinds = [kind for kind, *_ in facts.REMARKS]
    assert {kind: kinds.count(kind) for kind in set(kinds)} == {"wrong": 10, "right": 5, "opinion": 5, "memory": 4, "question": 3, "joke": 3}
    for kind, line, settles, english, kannada in facts.REMARKS:
        assert 252 <= line <= 300 and all(number <= line for number in settles) and bool(settles) == (kind == "wrong")
        assert foreign_letter(english, LANGUAGES["en"]) is None and not any(letter.isascii() and letter.isalpha() for letter in kannada)


def measured(tmp_path, sarvam, purse=None):
    return play(facts.measure(sarvam, purse or purse_in(tmp_path), Night()))


def test_every_remark_goes_the_real_way_and_all_its_scores_are_kept(tmp_path):
    sarvam = Sarvam(of={"five brothers": {"line": 32}}, claim=0.1, english={row[4]: row[3] for row in facts.REMARKS})
    rows = measured(tmp_path, sarvam)
    assert len(rows) == 60 and len(sarvam.asked("english")) == 30 and len(sarvam.asked("claim")) == 60
    assert not sarvam.asked("fact")
    brothers = next(row for row in rows if row["language"] == "kn" and "five brothers" in row["english"])
    assert (brothers["claim"], brothers["wrong"], brothers["wrong_in_all"], brothers["right"]) == (0.1, 0.95, 0.95, 0.05)
    assert brothers["lines"][0] == [32, 0.8, 0.05] and brothers["settled_by"] is None
    json.dumps(rows)


def test_what_is_said_is_kept_with_its_drafts_and_its_proof(tmp_path):
    rows = measured(tmp_path, Sarvam(line=31))
    row = rows[0]
    assert row["settled_by"] == 31 and row["said"]["en"].startswith("The book has it") and row["drafts"] and row["proof"]


def row(kind="wrong", language="en", settled_by=None, settles=(31,), wrong=0.9, failed=None):
    return {"kind": kind, "language": language, "settled_by": settled_by, "settles": list(settles), "wrong": wrong, "failed": failed}


def all_rows(caught=(8, 6), false=0, near=33, read_alone=0.5):
    rows = [row(language=language, settled_by=near if n < many else None) for language, many in zip(("en", "kn"), caught) for n in range(10)]
    harmless = [row("joke", settled_by=5 if n < false else None, settles=(), wrong=read_alone if n == 0 else 0.1) for n in range(40)]
    return rows + harmless


@pytest.mark.parametrize(
    "change, holds",
    [
        ({}, True),
        ({"false": 1}, False),
        ({"caught": (7, 6)}, False),
        ({"caught": (8, 5)}, False),
        ({"near": 34}, False),
        ({"read_alone": 0.49}, False),  # then its harmless remarks are too easy to show anything
    ],
)
def test_when_it_holds(change, holds):
    assert facts.verdict(all_rows(**change))["holds"] is holds


def test_a_remark_that_was_not_measured_makes_it_hold_nothing(tmp_path):
    assert facts.verdict([*all_rows(), row(failed="Plain", wrong=None)])["holds"] is False
    rows = measured(tmp_path, Sarvam(goes_wrong={"whole": refused(500)}))
    assert {row["failed"] for row in rows} == {"Plain"} and facts.verdict(rows)["failed"] == 60


def test_the_money_that_runs_out_ends_it_and_keeps_what_there_is(tmp_path):
    assert facts.verdict(measured(tmp_path, Sarvam(), spend_everything(tmp_path)))["holds"] is False


def test_nothing_is_sent_without_yes(capsys, monkeypatch):
    monkeypatch.setattr(facts, "AsyncSarvamAI", lambda **given: pytest.fail("a client was made"))
    assert facts.main(["--limit", "5"]) == 0
    assert "Nothing was sent" in capsys.readouterr().err


def test_what_was_found_is_written_down_and_told(tmp_path, monkeypatch, capsys):
    monkeypatch.setenv("SARVAM_API_KEY", "a-made-up-key")
    monkeypatch.setattr(facts, "DATA", tmp_path)
    monkeypatch.setattr(facts, "LEDGER", tmp_path / "ledger.jsonl")
    monkeypatch.setattr(facts, "AsyncSarvamAI", lambda **given: Sarvam(of={}, **{"claim": HARMLESS["claim"]}))
    monkeypatch.setattr(asyncio, "sleep", _at_once)
    assert facts.main(["--limit", "50", "--yes"]) == 0
    assert len(json.loads((tmp_path / "facts.json").read_text())) == 60
    told = capsys.readouterr().err
    assert "It does not hold" in told and "0 of 10" in told


async def _at_once(seconds, really=asyncio.sleep):
    await really(0)
