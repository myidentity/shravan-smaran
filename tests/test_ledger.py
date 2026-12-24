import json

import pytest

from book.ledger import Ledger
from book.sarvam import Plain


def test_what_every_command_spent_is_added_up_across_runs(tmp_path):
    path = tmp_path / "data" / "ledger.jsonl"
    Ledger(path, limit=10).add("text", "sarvam-105b", "10 tokens", 1.25)
    Ledger(path, limit=10).add("record", "bulbul:v4-flash", "100 characters", 0.2)
    assert Ledger(path, limit=10).spent() == pytest.approx(1.45)
    rows = [json.loads(row) for row in path.read_text().splitlines()]
    assert [row["command"] for row in rows] == ["text", "record"]


def test_a_cost_that_would_pass_the_limit_is_refused_and_says_so(tmp_path):
    ledger = Ledger(tmp_path / "ledger.jsonl", limit=2)
    ledger.add("text", "sarvam-105b", "x", 1.5)
    ledger.check(0.5)
    with pytest.raises(Plain, match="limit of Rs 2.00"):
        ledger.check(0.51)


def test_money_held_for_requests_on_their_way_counts_against_the_limit(tmp_path):
    ledger = Ledger(tmp_path / "ledger.jsonl", limit=2)
    with ledger.hold(1.5):
        with pytest.raises(Plain):
            with ledger.hold(1.0):
                pass
    with ledger.hold(1.0):
        pass
