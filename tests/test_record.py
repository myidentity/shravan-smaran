import json

import pytest

from book import record
from book.ledger import Ledger
from book.sarvam import Plain
from book.sound import wav
from tests.stand_in import StandIn, never_called, refused, spoken
from tests.test_sound import silence, tone

LINES = {252: "One.", 253: "Two two.", 254: "Three."}


def sound(seconds):
    return spoken(wav(silence(0.2) + tone(seconds) + silence(0.2)))


def recorder(tmp_path, answers, limit=5):
    client = StandIn(answers)
    sleeps = []
    made = record.Recorder(client, Ledger(tmp_path / "ledger.jsonl", limit), tmp_path / "sound", sleeps.append, at_once=1)
    return made, client, sleeps


def test_one_request_a_line_in_svarams_voice(tmp_path):
    maker, client, _ = recorder(tmp_path, [sound(1), sound(1), sound(1)])
    maker.record("en", LINES)
    assert [call["text"] for call in client.calls] == list(LINES.values())
    assert {call["speaker"] for call in client.calls} == {"aparna_en_companion"}
    assert (tmp_path / "sound" / "en" / "253.wav").exists()


def test_a_line_that_is_there_is_never_paid_for_twice(tmp_path):
    maker, client, _ = recorder(tmp_path, [sound(1), sound(1), sound(1)])
    maker.record("en", LINES)
    again, client, _ = recorder(tmp_path, [])
    again.record("en", LINES)
    assert client.calls == []


def test_only_a_deleted_line_and_a_changed_line_are_recorded_again(tmp_path):
    maker, client, _ = recorder(tmp_path, [sound(1)] * 3)
    maker.record("en", LINES)
    (tmp_path / "sound" / "en" / "252.wav").unlink()
    again, client, _ = recorder(tmp_path, [sound(1), sound(1)])
    again.record("en", {**LINES, 254: "Three, put right."})
    assert [call["text"] for call in client.calls] == ["One.", "Three, put right."]


def test_a_429_is_waited_out(tmp_path):
    maker, client, sleeps = recorder(tmp_path, [refused(429), refused(429), sound(1)])
    maker.record("en", {252: "One."})
    assert [s for s in sleeps if s >= 2] == [2, 5]


def test_at_most_90_requests_a_minute():
    now, slept = [0.0], []

    def sleep(seconds):
        slept.append(seconds)
        now[0] += seconds

    pace = record.Pace(90, clock=lambda: now[0], sleep=sleep)
    for _ in range(91):
        pace.wait()
    assert now[0] >= 60.0 - 1e-6


def test_every_line_is_in_the_ledger_and_it_stops_at_the_limit(tmp_path):
    maker, client, _ = recorder(tmp_path, [sound(1)] * 3, limit=0.02)
    with pytest.raises(Plain, match="limit"):
        maker.record("en", {252: "abcde", 253: "abcdef"})
    assert maker.ledger.spent() == pytest.approx(0.01)
    assert len(client.calls) == 1


def test_the_part_is_joined_and_each_start_written_down(tmp_path):
    maker, client, _ = recorder(tmp_path, [sound(1.0), sound(2.0), sound(1.0)])
    maker.record("en", LINES)
    times = maker.join("en", 2, LINES, tmp_path / "times.json")
    kept = json.loads((tmp_path / "times.json").read_text())
    assert kept == times
    assert list(kept["starts"]) == ["252", "253", "254"]
    assert kept["starts"]["252"] == 0
    assert 1.35 <= kept["starts"]["253"] <= 1.5
    assert 3.7 <= kept["starts"]["254"] <= 4.0
    assert (tmp_path / "sound" / "en" / "part-2.m4a").exists()


def test_without_yes_nothing_is_sent_and_the_count_and_cost_are_shown(tmp_path, capsys):
    code = record.main(["--lang", "kn", "--part", "2"], env={}, make_client=never_called, data=tmp_path)
    shown = capsys.readouterr()
    assert code == 0
    assert "103 lines" in shown.err and "characters" in shown.err and "Rs " in shown.err and "Nothing was sent" in shown.err
