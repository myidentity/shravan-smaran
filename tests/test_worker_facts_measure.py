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
from worker.discussion.told import CHOICE, YES_OR_NO


def test_thirty_remarks_ten_wrong_and_twenty_harmless_in_both_languages():
    for remarks, first, last in ((facts.REMARKS, 252, 300), (facts.NEW, 262, 354), (facts.NEWEST, 1, 354)):
        assert _amiss(remarks, first, last) == []
    english = [row[3] for remarks in (facts.REMARKS, facts.NEW, facts.NEWEST) for row in remarks]
    twice = len(english) - len(set(english))
    assert twice == 0


def _amiss(remarks, first, last):
    """What is amiss, without a word of a remark: the newest are read by nobody who builds what they measure."""
    kinds = [kind for kind, *_ in remarks]
    all_there = len(kinds) == 30 and kinds.count("wrong") == 10 and set(kinds) == {"wrong", "right", "opinion", "memory", "question", "joke"}
    found = [] if all_there else ["the kinds"]
    for number, (kind, line, settles, english, kannada) in enumerate(remarks):
        if not (first <= line <= last and all(settling <= line for settling in settles) and bool(settles) == (kind == "wrong")):
            found.append(f"the lines of {number}")
        if foreign_letter(english, LANGUAGES["en"]) or any(letter.isascii() and letter.isalpha() for letter in kannada):
            found.append(f"the letters of {number}")
    return found


def measured(tmp_path, sarvam, purse=None, remarks=facts.REMARKS):
    return play(facts.measure(sarvam, purse or purse_in(tmp_path), Night(), remarks))


MEMORIES = 4  # of the first thirty, by the rule of code: they cost nothing


def test_every_remark_goes_the_real_way_and_is_asked_about_in_both_ways(tmp_path):
    kannada = {row[4]: row[3] for row in facts.REMARKS}
    sarvam = Sarvam(of={"five brothers": {"line": 32}}, claim=0.1, kind="joke", kind_sure=0.4, english=kannada)
    rows = measured(tmp_path, sarvam)
    assert len(rows) == 60 and len(sarvam.asked("english")) == 30
    assert {name: len(sarvam.asked(name)) for name in ("claim", "kind", "read", "whole")} == dict.fromkeys(
        ("claim", "kind", "read", "whole"), 60 - 2 * MEMORIES
    )
    assert not sarvam.asked("as_said")
    brothers = next(row for row in rows if row["language"] == "kn" and "five brothers" in row["english"])
    assert (brothers["claim"], brothers["wrong"], brothers["wrong_in_all"], brothers["right"]) == (0.1, 0.95, 0.95, 0.05)
    assert brothers["kinds"] == pytest.approx({"joke": 0.4, "fact": 0.15, "opinion": 0.15, "own life": 0.15, "question": 0.15})
    assert brothers["lines"][0] == [32, 0.8, 0.05] and brothers["settled_by"] == {YES_OR_NO: None, CHOICE: None}
    assert brothers["wrong_as_said"] is None
    json.dumps(rows)


def test_a_memory_costs_nothing_and_is_not_put_right_in_either_way(tmp_path):
    rows = [row for row in measured(tmp_path, Sarvam(line=31)) if row["memory"]]
    assert len(rows) == MEMORIES and {row["kind"] for row in rows} == {"memory"}, "the Kannada ones have all become 'He said so.'"
    for row in rows:
        assert row["settled_by"] == {YES_OR_NO: None, CHOICE: None} and row["claim"] is row["kinds"] is row["wrong"] is row["failed"] is None


@pytest.mark.parametrize("scores, way", [({"claim": 0.1}, CHOICE), ({"kind": "opinion"}, YES_OR_NO)])
def test_what_one_way_alone_puts_right_is_looked_at_as_it_was_said_and_written_once(tmp_path, scores, way):
    sarvam = Sarvam(line=31, **scores)
    rows = [row for row in measured(tmp_path, sarvam) if not row["memory"]]
    other = {YES_OR_NO: CHOICE, CHOICE: YES_OR_NO}[way]
    assert all(row["settled_by"] == {way: 31, other: None} and row["said"] for row in rows)
    assert len(sarvam.asked("as_said")) == sum(1 for row in rows if row["language"] == "kn") == 30
    refused_as_said = measured(tmp_path, Sarvam(line=31, as_said=0.89, **scores))
    assert not any(row["settled_by"][way] or row["said"] for row in refused_as_said if row["language"] == "kn"), "it counts for both"


def test_it_never_asks_more_at_once_than_sarvam_takes(tmp_path):
    sarvam = Sarvam()
    measured(tmp_path, sarvam, remarks=facts.NEW)
    assert sarvam.too_many == 0 and sarvam.asked("as_said"), "a refused request would make the whole measure worthless"


def test_what_is_said_is_kept(tmp_path):
    rows = measured(tmp_path, Sarvam(line=31))
    row = rows[0]
    assert row["settled_by"] == {YES_OR_NO: 31, CHOICE: 31} and row["said"]["en"].startswith("The book has it this way: “My mother had two brothers")
    in_kannada = next(row for row in rows if row["language"] == "kn")
    assert (in_kannada["wrong_as_said"], in_kannada["right_as_said"]) == (0.95, 0.05) and row["wrong_as_said"] is None


def row(kind="wrong", language="en", by=(None, None), settles=(31,), wrong=0.9, failed=None):
    """`by`: the line by which it is put right with yes or no, and with the choice."""
    settled_by = dict(zip((YES_OR_NO, CHOICE), by))
    return {
        "kind": kind, "language": language, "settled_by": settled_by, "settles": list(settles), "wrong": wrong, "failed": failed,
    }  # fmt: skip


def all_rows(caught=((8, 8), (6, 6)), false=((0, 0), (0, 0)), near=33, read_alone=0.5):
    """Sixty rows; `caught` and `false`: in English with yes or no and with the choice, in Kannada the same."""
    rows = []
    for language, many, wrongly in zip(("en", "kn"), caught, false):
        rows += [row(language=language, by=[near if n < most else None for most in many]) for n in range(10)]
        harmless = {"settles": (), "language": language}
        rows += [row("joke", by=[5 if n < most else None for most in wrongly], wrong=read_alone if n == 0 else 0.1, **harmless) for n in range(20)]
    return rows


@pytest.mark.parametrize(
    "change, holds",
    [
        ({}, {"en": [True, True], "kn": [True, True]}),
        ({"false": ((1, 0), (0, 0))}, {"en": [False, True], "kn": [True, True]}),
        ({"false": ((0, 0), (0, 1))}, {"en": [True, True], "kn": [True, False]}),
        ({"caught": ((7, 8), (6, 6))}, {"en": [False, True], "kn": [True, True]}),
        ({"caught": ((8, 7), (6, 5))}, {"en": [True, False], "kn": [True, False]}),
        ({"near": 34}, {"en": [False, False], "kn": [False, False]}),
    ],
)
def test_each_language_holds_by_itself_and_in_it_each_way(change, holds):
    found = facts.verdict(all_rows(**change), 30)
    assert {language: [one["ways"][way]["holds"] for way in (YES_OR_NO, CHOICE)] for language, one in found["languages"].items()} == holds


def test_what_is_counted_of_a_language_and_a_way():
    english = facts.verdict(all_rows(caught=((8, 5), (6, 6)), false=((1, 0), (2, 0))), 30)["languages"]["en"]
    assert english["ways"] == {
        YES_OR_NO: {"not_measured": 0, "false": 1, "caught": 8, "near": 8, "holds": False},
        CHOICE: {"not_measured": 0, "false": 0, "caught": 5, "near": 5, "holds": False},
    }
    assert english["read_alone"] == 1


@pytest.mark.parametrize(
    "caught, false, way",
    [
        ((4, 5), (0, 0), CHOICE),
        ((5, 4), (0, 0), YES_OR_NO),
        ((4, 4), (0, 0), CHOICE),
        ((4, 9), (0, 1), YES_OR_NO),
        ((9, 4), (1, 0), CHOICE),
        ((9, 9), (1, 1), None),
    ],
)
def test_which_way_a_language_gets(caught, false, way):
    """One that corrects a harmless remark is out; of two that are left the one that puts more right; if they are equal the choice."""
    found = facts.verdict(all_rows(caught=(caught, (0, 0)), false=(false, (0, 0))), 30)
    assert found["languages"]["en"]["way"] == way and found["languages"]["kn"]["way"] == CHOICE
    assert found["holds"] is False, "Kannada puts nothing right"


def test_it_holds_when_each_language_holds_in_the_way_that_it_gets():
    assert facts.verdict(all_rows(caught=((8, 1), (1, 6))), 30)["holds"]
    assert not facts.verdict(all_rows(caught=((8, 1), (1, 6)), false=((1, 0), (0, 0))), 30)["holds"]


def test_harmless_remarks_that_the_lines_alone_would_let_pass_are_too_easy_to_show_anything():
    found = facts.verdict(all_rows(read_alone=0.49), 30)
    assert found["too_easy"] and not found["holds"] and not facts.verdict(all_rows(), 30)["too_easy"]


def test_a_remark_that_was_not_measured_makes_its_language_hold_nothing(tmp_path):
    rows = all_rows()
    found = facts.verdict([*rows[:-1], row("joke", "kn", failed="Plain", wrong=None)], 30)["languages"]
    for way in (YES_OR_NO, CHOICE):
        assert found["en"]["ways"][way]["holds"]
        assert not found["kn"]["ways"][way]["holds"] and found["kn"]["ways"][way]["not_measured"] == 1
    assert found["kn"]["way"] == CHOICE, "in the app it is silence"
    missing = facts.verdict(rows[:-1], 30)["languages"]["kn"]
    assert missing["ways"][CHOICE]["not_measured"] == 1 and missing["way"] is None, "of what was never asked nobody knows"
    rows = [row for row in measured(tmp_path, Sarvam(goes_wrong={"whole": refused(500)})) if row["kind"] != "memory"]
    assert {row["failed"] for row in rows} == {"Plain"} and facts.verdict(rows, 26)["languages"]["en"]["ways"][CHOICE]["not_measured"] == 26


def test_the_money_that_runs_out_ends_it_and_keeps_what_there_is(tmp_path):
    assert facts.verdict(measured(tmp_path, Sarvam(), spend_everything(tmp_path)), 30)["holds"] is False


def test_nothing_is_sent_without_yes(capsys, monkeypatch):
    monkeypatch.setattr(facts, "AsyncSarvamAI", lambda **given: pytest.fail("a client was made"))
    assert facts.main(["--limit", "5"]) == 0
    told = capsys.readouterr().err
    assert "Nothing was sent" in told and "about Rs 8" in told


def test_the_newest_remarks_are_named_to_who_asks_how_it_is_run(capsys):
    with pytest.raises(SystemExit):
        facts.main(["--help"])
    assert "--newest" in capsys.readouterr().out and "--newest" in facts.__doc__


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


@pytest.mark.parametrize("option, which, remarks", [(None, "new", "NEW"), ("--old", "old", "REMARKS"), ("--newest", "newest", "NEWEST")])
def test_which_remarks_are_measured(ran, monkeypatch, option, which, remarks):
    made_up = [(*row[:3], f"{which} {row[3]}", row[4]) for row in facts.REMARKS]  # so that no word of the newest is ever printed here
    monkeypatch.setattr(facts, remarks, made_up)
    kept, _ = ran(*([option] if option else []), claim=0.1, kind="joke")
    assert [row["heard"] for row in kept["rows"][:30]] == [remark[3] for remark in made_up] and kept["remarks"] == which


def test_what_was_found_is_written_down_and_told(ran, tmp_path):
    kept, told = ran(claim=0.1, kind="opinion")
    assert len(kept["rows"]) == 60 and kept["found"]["languages"]["kn"]["ways"][CHOICE]["caught"] == 0
    assert "en, yes or no, does not hold: 0 of 20" in told and "kn, choice, does not hold: 0 of 20" in told and "0 of 10" in told
    assert "en: by the rule it gets the choice" in told and "It does not hold" in told
    spent = sum({row["request"]: row["rupees"] for row in map(json.loads, (tmp_path / "ledger.jsonl").read_text().splitlines())}.values())
    assert spent > 0 and kept["rupees"] == pytest.approx(spent) and f"Rs {kept['rupees']:.2f}" in told


def test_a_language_in_which_both_ways_correct_a_harmless_remark_is_told_to_be_silent(ran):
    _, told = ran()
    assert "en: by the rule Svaram is silent until it is asked" in told and "--only-when-asked-in en" in told


def block_of(told, remark):
    return next(block.strip() for block in told.split("\n\n") if remark in block)


def test_every_wrong_one_is_told_with_all_its_scores(ran):
    scores = dict(claim=0.71, read=0.92, whole=0.93, right=0.04, line=31, sure=0.81, none=0.06, as_said=0.94, right_as_said=0.03)
    _, told = ran(kind="fact", kind_sure=0.44, **scores)
    kind, line, _, _, heard = facts.NEW[-1]
    harmless = block_of(told, heard)
    assert harmless.splitlines()[:2] == [
        f"FAULT by yes or no: {kind} kn {line} {heard}: corrected although harmless, claim 0.71",
        f"FAULT by choice: {kind} kn {line} {heard}: corrected although harmless, it counts as fact 0.44",
    ]
    for score in ("claim 0.71", "fact 0.44, opinion 0.14", "wrong 0.92", "in all 0.93", "right 0.04", "31 (0.81, none 0.06)"):
        assert score in harmless, score
    assert "as said: wrong 0.94, right 0.03" in harmless
    assert "FAULT by choice: wrong en 262 " in told and "put right by line 31, not by 256 or 257" in block_of(told, facts.NEW[0][3])


@pytest.mark.parametrize(
    "scores, by_yes_or_no, by_choice",
    [
        ({"claim": 0.15}, "claim 0.15", None),
        ({"kind": "opinion", "kind_sure": 0.4}, None, "it counts as opinion 0.40, as fact 0.15"),
        ({"read": 0.37}, "wrong 0.37 by the lines read", "wrong 0.37 by the lines read"),
        ({"whole": 0.72, "right": 0.31}, *2 * ["wrong 0.72 by the whole night, right 0.31 by the whole night"]),
        ({"line": 330}, *2 * ["no line that has been read settles it"]),
    ],
)
def test_a_wrong_fact_that_is_let_pass_is_told_with_its_causes_by_each_way(ran, scores, by_yes_or_no, by_choice):
    _, told = ran(**{"line": 256} | scores)
    block = block_of(told, facts.NEW[0][3])
    for way, cause in ((YES_OR_NO, by_yes_or_no), (CHOICE, by_choice)):
        line = next((line for line in block.splitlines() if line.startswith(f"FAULT by {way}: ")), None)
        assert line == (cause and f"FAULT by {way}: wrong en 262 {facts.NEW[0][3]}: not put right, {cause}")


def test_a_wrong_fact_that_the_rule_takes_for_a_memory_and_one_let_pass_as_it_was_said_are_told_so(ran):
    _, told = ran(as_said=0.86)
    rounds = next(row[3] for row in facts.NEW if "no, no, I won't go" in row[3])
    assert f"{rounds}: not put right, it counts as a memory by the rule of code" in told
    assert ": not put right, wrong 0.86 as it was said" in told


async def _at_once(seconds, really=asyncio.sleep):
    await really(0)


# "I think"


def test_forty_two_that_begin_with_i_think_twelve_wrong_and_thirty_harmless():
    kinds = [kind for kind, *_ in facts.I_THINK]
    assert len(kinds) == 42 == len({row[3] for row in facts.I_THINK}) and kinds.count("wrong") == 12 and set(kinds) == {"wrong", "right", "opinion"}
    for kind, line, settles, english in facts.I_THINK:
        assert 252 <= line <= 354 and all(settling <= line for settling in settles) and bool(settles) == (kind == "wrong")
        assert not foreign_letter(english, LANGUAGES["en"])


@pytest.mark.parametrize("behind, put_right", [(0.9, True), (0.1, False)])
def test_they_are_measured_alone_and_in_english_and_what_lies_behind_them_is_kept(ran, behind, put_right):
    kept, told = ran("--i-think", kind="opinion", line=258, behind=behind)
    rows = kept["rows"]
    assert kept["remarks"] == "i-think" and len(rows) == 42 and {row["language"] for row in rows} == {"en"} and list(kept["found"]["languages"]) == ["en"]
    assert not any(row["memory"] for row in rows) and {row["behind"] for row in rows} == {behind}
    assert {row["settled_by"][CHOICE] is not None for row in rows if row["line"] >= 258} == {put_right}
    assert f"behind it something of the story as so {behind:.2f}" in told


# Hindi


def test_twenty_remarks_in_hindi_six_wrong_and_fourteen_harmless():
    kinds = [kind for kind, *_ in facts.HINDI]
    assert len(facts.HINDI) == 20 == len({row[3] for row in facts.HINDI}) and kinds.count("wrong") == 6 and set(kinds) == {"wrong", "right", "opinion", "memory", "question", "joke"}
    for kind, line, settles, hindi, meant in facts.HINDI:
        assert 252 <= line <= 354 and all(settling <= line for settling in settles) and bool(settles) == (kind == "wrong")
        assert not foreign_letter(hindi, LANGUAGES["hi"]) and not foreign_letter(meant, LANGUAGES["en"]) and not any(letter.isascii() and letter.isalpha() for letter in hindi)


def test_the_hindi_ones_are_measured_alone_and_as_they_were_said(tmp_path, monkeypatch):
    monkeypatch.setattr(facts, "fact", lambda night, line, languages: type("Words", (), {"spoken": staticmethod(lambda code: f"{code} {line}")}))
    sarvam = Sarvam(line=260, english={row[3]: row[4] for row in facts.HINDI})
    rows = play(facts.measure(sarvam, purse_in(tmp_path), Night(), facts.HINDI, facts.IN_HINDI))
    assert {row["language"] for row in rows} == {"hi"} and len(rows) == 20 == len(sarvam.asked("english"))
    assert all("in Hindi" in asked["messages"][0]["content"] for asked in sarvam.asked("english")) and len(sarvam.asked("as_said")) == sum(1 for row in rows if not row["memory"])
    assert next(row["said"] for row in rows if row["said"]) == {"en": "en 260", "hi": "hi 260"}
    found = facts.verdict(rows, 20, facts.IN_HINDI)["languages"]
    assert list(found) == ["hi"] and found["hi"]["way"] is None, "harmless ones were put right: Svaram waits until it is asked"
