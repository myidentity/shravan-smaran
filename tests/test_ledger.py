import json
import subprocess
import sys
from pathlib import Path

import pytest

from book.ledger import Ledger
from book.sarvam import NotBilled, Plain

REPO = Path(__file__).parent.parent


def spend(ledger, most, cost, command="text"):
    with ledger.hold(command, "sarvam-105b", most) as entry:
        entry.settle("10 tokens", cost)


def test_what_every_command_spent_is_added_up_across_runs(tmp_path):
    path = tmp_path / "data" / "ledger.jsonl"
    spend(Ledger(path, limit=10), 2, 1.25)
    spend(Ledger(path, limit=10), 2, 0.2, command="record")
    assert Ledger(path, limit=10).spent() == pytest.approx(1.45)


def test_rows_written_before_requests_had_numbers_still_count(tmp_path):
    path = tmp_path / "ledger.jsonl"
    path.write_text(json.dumps({"command": "text", "rupees": 1.5}) + "\n")
    ledger = Ledger(path, limit=10)
    spend(ledger, 1, 0.5)
    assert ledger.spent() == pytest.approx(2.0)


def test_a_cost_that_would_pass_the_limit_is_refused_and_says_so(tmp_path):
    ledger = Ledger(tmp_path / "ledger.jsonl", limit=2)
    spend(ledger, 1.5, 1.5)
    ledger.check(0.5)
    with pytest.raises(Plain, match="limit of Rs 2.00"):
        ledger.check(0.51)


def test_a_request_on_its_way_counts_at_its_most_for_every_command(tmp_path):
    path = tmp_path / "ledger.jsonl"
    with Ledger(path, limit=2).hold("text", "sarvam-105b", 1.5) as entry:
        with pytest.raises(Plain):
            with Ledger(path, limit=2).hold("record", "bulbul:v4-flash", 1.0):
                pass
        entry.settle("10 tokens", 0.1)
    assert Ledger(path, limit=2).spent() == pytest.approx(0.1)


def test_a_request_that_failed_after_it_was_sent_stays_at_its_most(tmp_path):
    ledger = Ledger(tmp_path / "ledger.jsonl", limit=2)
    with pytest.raises(Plain):
        with ledger.hold("text", "sarvam-105b", 1.5):
            raise Plain("Sarvam could not be reached (ReadTimeout).")
    assert ledger.spent() == pytest.approx(1.5)


def test_a_request_that_sarvam_refused_costs_nothing(tmp_path):
    ledger = Ledger(tmp_path / "ledger.jsonl", limit=2)
    with pytest.raises(NotBilled):
        with ledger.hold("text", "sarvam-105b", 1.5):
            raise NotBilled("Sarvam refused the request (status 429).")
    assert ledger.spent() == 0


def rows(path):
    return [json.loads(row) for row in path.read_text().splitlines()]


def asks(ledger, day, whose, mark, most, cost=None):
    """One request of a question, settled if `cost` is given."""
    with ledger.hold("worker", "sarvam-prism", most, about={"day": day, "whose": whose, "mark": mark}) as entry:
        if cost is not None:
            entry.settle("10 tokens", cost)


def test_what_a_question_costs_is_added_up_by_its_day_its_person_and_its_address(tmp_path):
    ledger = Ledger(tmp_path / "ledger.jsonl", limit=100)
    spend(ledger, 9, 8.0)  # a book that was made counts for no day
    asks(ledger, "2026-12-25", "room-1", "mark-1", 1, 0.5)
    asks(ledger, "2026-12-25", "room-2", "mark-1", 1, 0.25)
    asks(ledger, "2026-12-25", "room-3", None, 1, 0.125)
    asks(ledger, "2026-12-26", "room-1", "mark-9", 1)  # not settled: it counts at its most
    for reads in (ledger, Ledger(tmp_path / "ledger.jsonl")):
        sums = reads.sums()
        assert sums.of() == pytest.approx(9.875) == reads.spent()
        assert sums.of("2026-12-25") == pytest.approx(0.875)
        assert sums.of("2026-12-25", whose="room-1") == pytest.approx(0.5)
        assert sums.of("2026-12-25", mark="mark-1") == pytest.approx(0.75)
        assert sums.of("2026-12-26", whose="room-1") == sums.of("2026-12-26") == pytest.approx(1.0)
        assert sums.of("2026-12-27") == sums.of("2026-12-25", whose="room-9") == 0


def test_both_rows_of_a_request_hold_what_it_is_about(tmp_path):
    asks(Ledger(tmp_path / "ledger.jsonl", limit=9), "2026-12-25", "room-1", "mark-1", 1, 0.5)
    assert [(row["whose"], row["mark"], row["rupees"]) for row in rows(tmp_path / "ledger.jsonl")] == [("room-1", "mark-1", 1), ("room-1", "mark-1", 0.5)]


def test_one_more_look_can_refuse_a_request_and_then_it_is_not_written_down(tmp_path):
    ledger = Ledger(tmp_path / "ledger.jsonl", limit=9)

    def look(most):
        raise Plain(f"Not {most}.")

    with pytest.raises(Plain, match="Not 2"):
        with ledger.hold("worker", "sarvam-prism", 2, also=look):
            raise AssertionError("it was sent")
    assert ledger.spent() == 0


def test_what_was_read_once_is_not_read_again(tmp_path, monkeypatch):
    path, read = tmp_path / "ledger.jsonl", []
    path.write_text(json.dumps({"command": "old", "rupees": 0.001}) + "\n")
    ledger, other = Ledger(path, limit=9), Ledger(path, limit=9)
    loads = json.loads
    monkeypatch.setattr("book.ledger.json.loads", lambda row: read.append(row) or loads(row))
    assert ledger.spent() == ledger.spent() == pytest.approx(0.001) and len(read) == 1
    spend(other, 1, 0.5)
    read.clear()
    assert ledger.spent() == pytest.approx(0.501) and len(read) == 2


def test_a_row_that_is_still_being_written_is_read_when_it_is_whole(tmp_path):
    path = tmp_path / "ledger.jsonl"
    ledger, row = Ledger(path, limit=9), json.dumps({"command": "x", "rupees": 1.5})
    path.write_text(row[:9])
    assert ledger.spent() == 0
    path.write_text(row + "\n")
    assert ledger.spent() == pytest.approx(1.5)


def test_another_file_in_its_place_is_read_from_its_beginning(tmp_path):
    path = tmp_path / "ledger.jsonl"
    ledger = Ledger(path, limit=9)
    spend(ledger, 1, 0.5)
    path.unlink()
    assert ledger.spent() == 0
    spend(Ledger(path, limit=9), 3, 2.0)
    assert ledger.spent() == pytest.approx(2.0)
    path.write_text(json.dumps({"rupees": 0.25}) + "\n")
    assert ledger.spent() == pytest.approx(0.25)


def test_what_has_just_been_sent_can_be_left_out(tmp_path, monkeypatch):
    clock = [100.0]
    monkeypatch.setattr("book.ledger.time.monotonic", lambda: clock[0])
    ledger = Ledger(tmp_path / "ledger.jsonl", limit=9)
    asks(ledger, "2026-12-25", "room-1", "mark-1", 1)
    asks(ledger, "2026-12-25", "room-1", "mark-1", 1, 0.5)
    ledger.sums()
    assert ledger.sums().of("2026-12-25", whose="room-1") == pytest.approx(1.5)
    assert ledger.sums().settled("2026-12-25", whose="room-1") == pytest.approx(0.5)
    clock[0] += 61
    assert ledger.sums().settled("2026-12-25", whose="room-1") == pytest.approx(1.5), "its answer will not come any more"


ONE_COMMAND = """
import sys
from pathlib import Path
from book.ledger import Ledger
from book.record import Recorder
from book.sarvam import Plain
from book.sound import wav
from tests.stand_in import StandIn, spoken
from tests.test_sound import tone

folder, language = Path(sys.argv[1]), sys.argv[2]
lines = {number: "a" * 100 for number in range(1, 31)}  # Rs 0.20 each, Rs 6 in all
client = StandIn([spoken(wav(tone(0.05)))] * len(lines))
recorder = Recorder(client, Ledger(folder / "ledger.jsonl", limit=4), folder / "sound", lambda seconds: None, at_once=2)
try:
    recorder.record(language, lines)
except Plain as stopped:
    print(stopped)
"""


def test_two_commands_at_once_cannot_pass_the_limit_together(tmp_path):
    """Each alone would stay under Rs 4 for a while; together they must stop at the same Rs 4."""
    old = json.dumps({"command": "old", "rupees": 0.0}) + "\n"
    (tmp_path / "ledger.jsonl").write_text(old * 3000)  # a long ledger takes a while to add up: room for a race
    running = [
        subprocess.Popen([sys.executable, "-c", ONE_COMMAND, tmp_path, language], cwd=REPO, stdout=subprocess.PIPE, text=True)
        for language in ("en", "kn")
    ]
    said = [command.communicate(timeout=60)[0] for command in running]
    assert all("limit of Rs 4.00" in words for words in said)
    assert Ledger(tmp_path / "ledger.jsonl", limit=4).spent() == pytest.approx(4.0)
