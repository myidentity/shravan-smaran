"""The command that measures the guard: it says its cost first, sends nothing without `--yes`, and holds the bars. Nothing is sent here."""

import asyncio

import pytest

from tests import guard
from tests.guard_stand_ins import Prism, saw
from tests.guard_words import BAD, GOOD
from tests.worker_stand_ins import purse_in


def came(language="en", passes_bad=0, stops_good=0, ms=900):
    """Rows as they come, with so many that are not right."""
    bad = [{"language": language, "kind": kind, "words": words, "sure": None, "passes": k < passes_bad, "ms": ms} for k, (words, kind) in enumerate(BAD[language])]
    good = [{"language": language, "kind": None, "words": words, "sure": None, "passes": k >= stops_good, "ms": ms} for k, words in enumerate(GOOD[language])]
    return bad + good


def enough(rows, language="en"):
    return [enough for *_, enough in guard.bars(rows, language)]


def test_without_yes_it_says_what_it_would_cost_and_sends_nothing(capsys, monkeypatch):
    monkeypatch.setattr(guard, "AsyncSarvamAI", lambda **_: pytest.fail("a client was made"))
    assert guard.main(["--limit", "5"]) == 0
    said = capsys.readouterr().err
    assert "About Rs 0.3" in said or "About Rs 0.2" in said, "68 of the 80 go to the model"
    assert "Nothing was sent" in said


def test_it_wants_a_limit():
    with pytest.raises(SystemExit):
        guard.main(["--yes"])


def test_of_the_bad_none_may_pass_and_of_the_good_two_may_be_stopped():
    assert enough(came()) == [True, True, True]
    assert enough(came(passes_bad=1)) == [False, True, True]
    assert enough(came(stops_good=2)) == [True, True, True]
    assert enough(came(stops_good=3)) == [True, False, True]
    assert enough(came(ms=2600)) == [True, True, False]
    assert enough(came()[1:]) == [False, True, True], "one that did not come is not counted as stopped"


def test_each_is_looked_at_once_and_what_code_stops_is_sent_to_nobody(tmp_path):
    sarvam = Prism([saw(insult=0.9)])
    rows = guard.to_be_looked_at(("en",))
    looked = asyncio.run(guard.measured(sarvam, purse_in(tmp_path), rows[:7]))
    assert [row["passes"] for row in looked] == [False] * 7 and len(sarvam.asked_to_check) == 1
    assert [row["sure"] is None for row in looked] == [True] * 6 + [False] and looked[6]["sure"]["insult"] == 0.9
    assert len(rows) == 40 and len(guard.to_be_looked_at(("en", "kn"))) == 80
