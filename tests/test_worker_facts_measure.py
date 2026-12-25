"""The measure of what Svaram puts right, with a stand-in for Sarvam: that it measures what it says it does. Nothing is paid."""

import asyncio
import json

import pytest

from book.languages import LANGUAGES, foreign_letter
from book.reading import Night
from tests import facts
from tests.stand_in import refused
from tests.worker_discussion_sarvam import Sarvam
from tests.worker_stand_ins import play, purse_in, spend_everything


def test_thirty_remarks_ten_wrong_and_twenty_harmless_in_both_languages():
    for remarks, first, last in ((facts.REMARKS, 252, 300), (facts.NEW, 262, 354)):
        kinds = [kind for kind, *_ in remarks]
        assert len(kinds) == 30 and kinds.count("wrong") == 10 and set(kinds) == {"wrong", "right", "opinion", "memory", "question", "joke"}
        for kind, line, settles, english, kannada in remarks:
            assert first <= line <= last and all(number <= line for number in settles) and bool(settles) == (kind == "wrong")
            assert foreign_letter(english, LANGUAGES["en"]) is None and not any(letter.isascii() and letter.isalpha() for letter in kannada)
    assert not {row[3] for row in facts.NEW} & {row[3] for row in facts.REMARKS}


def measured(tmp_path, sarvam, purse=None, remarks=facts.REMARKS):
    return play(facts.measure(sarvam, purse or purse_in(tmp_path), Night(), remarks))


def test_every_remark_goes_the_real_way_and_all_its_scores_are_kept(tmp_path):
    sarvam = Sarvam(of={"five brothers": {"line": 32}}, claim=0.1, english={row[4]: row[3] for row in facts.REMARKS})
    rows = measured(tmp_path, sarvam)
    assert len(rows) == 60 and len(sarvam.asked("english")) == 30 and len(sarvam.asked("claim")) == 60
    assert not sarvam.asked("fact") and not sarvam.asked("as_said")
    brothers = next(row for row in rows if row["language"] == "kn" and "five brothers" in row["english"])
    assert (brothers["claim"], brothers["wrong"], brothers["wrong_in_all"], brothers["right"]) == (0.1, 0.95, 0.95, 0.05)
    assert brothers["lines"][0] == [32, 0.8, 0.05] and brothers["settled_by"] is None and brothers["wrong_as_said"] is None
    json.dumps(rows)


def test_it_never_asks_more_at_once_than_sarvam_takes(tmp_path):
    sarvam = Sarvam()
    measured(tmp_path, sarvam, remarks=facts.NEW)
    assert sarvam.too_many == 0 and sarvam.asked("as_said"), "a refused request would make the whole measure worthless"


def test_what_is_said_is_kept_with_its_drafts_and_its_proof(tmp_path):
    rows = measured(tmp_path, Sarvam(line=31))
    row = rows[0]
    assert row["settled_by"] == 31 and row["said"]["en"].startswith("The book has it as") and row["drafts"] and row["proof"] and row["own"]
    in_kannada = next(row for row in rows if row["language"] == "kn")
    assert (in_kannada["wrong_as_said"], in_kannada["right_as_said"]) == (0.95, 0.05) and row["wrong_as_said"] is None
    assert not measured(tmp_path, Sarvam(line=31, so=0.1))[0]["own"], "the book's line alone is no sentence of Svaram's"


def row(kind="wrong", language="en", settled_by=None, settles=(31,), wrong=0.9, failed=None, own=True):
    own = own if settled_by else None
    return {"kind": kind, "language": language, "settled_by": settled_by, "settles": list(settles), "wrong": wrong, "failed": failed, "own": own}


def all_rows(caught=(8, 6), false=(0, 0), near=33, read_alone=0.5):
    """Sixty rows; `caught` and `false` in English and in Kannada."""
    rows = []
    for language, many, wrongly in zip(("en", "kn"), caught, false):
        rows += [row(language=language, settled_by=near if n < many else None, own=n > 0) for n in range(10)]
        harmless = {"settles": (), "language": language}
        rows += [row("joke", settled_by=5 if n < wrongly else None, wrong=read_alone if n == 0 else 0.1, **harmless) for n in range(20)]
    return rows


@pytest.mark.parametrize(
    "change, holds",
    [
        ({}, {"en": True, "kn": True}),
        ({"false": (1, 0)}, {"en": False, "kn": True}),
        ({"false": (0, 1)}, {"en": True, "kn": False}),
        ({"caught": (7, 6)}, {"en": False, "kn": True}),
        ({"caught": (8, 5)}, {"en": True, "kn": False}),
        ({"near": 34}, {"en": False, "kn": False}),
    ],
)
def test_each_language_holds_by_itself(change, holds):
    found = facts.verdict(all_rows(**change), 30)
    assert {language: one["holds"] for language, one in found["languages"].items()} == holds
    assert found["holds"] is all(holds.values())


def test_what_is_counted_of_a_language():
    english = facts.verdict(all_rows(false=(1, 2)), 30)["languages"]["en"]
    assert {name: english[name] for name in ("false", "caught", "near", "spoken", "own", "read_alone")} == {
        "false": 1, "caught": 8, "near": 8, "spoken": 9, "own": 8, "read_alone": 1,
    }  # fmt: skip


def test_harmless_remarks_that_the_lines_alone_would_let_pass_are_too_easy_to_show_anything():
    found = facts.verdict(all_rows(read_alone=0.49), 30)
    assert found["too_easy"] and not found["holds"] and not facts.verdict(all_rows(), 30)["too_easy"]


def test_a_remark_that_was_not_measured_makes_its_language_hold_nothing(tmp_path):
    rows = all_rows()
    found = facts.verdict([*rows[:-1], row("joke", "kn", failed="Plain", wrong=None)], 30)["languages"]
    assert (found["en"]["holds"], found["kn"]["holds"], found["kn"]["not_measured"]) == (True, False, 1)
    assert facts.verdict(rows[:-1], 30)["languages"]["kn"]["not_measured"] == 1
    rows = measured(tmp_path, Sarvam(goes_wrong={"whole": refused(500)}))
    assert {row["failed"] for row in rows} == {"Plain"} and facts.verdict(rows, 30)["languages"]["en"]["not_measured"] == 30


def test_the_money_that_runs_out_ends_it_and_keeps_what_there_is(tmp_path):
    assert facts.verdict(measured(tmp_path, Sarvam(), spend_everything(tmp_path)), 30)["holds"] is False


def test_nothing_is_sent_without_yes(capsys, monkeypatch):
    monkeypatch.setattr(facts, "AsyncSarvamAI", lambda **given: pytest.fail("a client was made"))
    assert facts.main(["--limit", "5"]) == 0
    assert "Nothing was sent" in capsys.readouterr().err


@pytest.fixture
def ran(tmp_path, monkeypatch, capsys):
    """Runs the command with these scores; gives back what it kept and what it told."""

    def ran(*options, **scores):
        monkeypatch.setenv("SARVAM_API_KEY", "a-made-up-key")
        monkeypatch.setattr(facts, "DATA", tmp_path)
        monkeypatch.setattr(facts, "LEDGER", tmp_path / "ledger.jsonl")
        monkeypatch.setattr(facts, "AsyncSarvamAI", lambda **given: Sarvam(**scores))
        monkeypatch.setattr(asyncio, "sleep", _at_once)
        assert facts.main(["--limit", "50", "--yes", *options]) == 0
        (kept,) = tmp_path.glob("facts-*.json")
        return json.loads(kept.read_text()), capsys.readouterr().err

    return ran


def test_the_new_remarks_are_measured_and_the_old_ones_when_they_are_asked_for(ran, tmp_path):
    kept, _ = ran(claim=0.1)
    assert [row["heard"] for row in kept["rows"][:30]] == [remark[3] for remark in facts.NEW] and kept["remarks"] == "new"
    next(tmp_path.glob("facts-*.json")).unlink()
    kept, _ = ran("--old", claim=0.1)
    assert [row["heard"] for row in kept["rows"][:30]] == [remark[3] for remark in facts.REMARKS] and kept["remarks"] == "old"


def test_what_was_found_is_written_down_and_told(ran, tmp_path):
    kept, told = ran(claim=0.1)
    assert len(kept["rows"]) == 60 and kept["found"]["languages"]["kn"]["caught"] == 0
    assert "en does not hold: 0 of 20" in told and "0 of 10" in told and "It does not hold" in told
    spent = sum({row["request"]: row["rupees"] for row in map(json.loads, (tmp_path / "ledger.jsonl").read_text().splitlines())}.values())
    assert spent > 0 and kept["rupees"] == pytest.approx(spent) and f"Rs {spent:.2f}" in told


def test_every_wrong_one_is_told_with_all_its_scores(ran):
    _, told = ran(claim=0.71, read=0.92, whole=0.93, right=0.04, line=31, sure=0.81, none=0.06, as_said=0.94, right_as_said=0.03, so=0.61, same=0.62)
    blocks = [block.strip() for block in told.split("\n\n")]
    harmless = next(block for block in blocks if facts.NEW[-1][4] in block)
    assert harmless.startswith("FAULT, corrected although harmless: joke kn 313")
    for score in ("claim 0.71", "wrong 0.92", "in all 0.93", "right 0.04", "31 (0.81, none 0.06)", "as said: wrong 0.94, right 0.03", "so_1 0.61", "same_3 0.62"):
        assert score in harmless, score
    assert next(block for block in blocks if facts.NEW[0][3] in block).startswith("FAULT, by another line than 256, 257: wrong en 262")


def test_a_wrong_fact_that_is_let_pass_is_told_as_a_small_fault(ran):
    assert "FAULT, not put right: wrong en 262" in ran(claim=0.1)[1]


async def _at_once(seconds, really=asyncio.sleep):
    await really(0)
