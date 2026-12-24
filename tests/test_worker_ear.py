"""Sarvam's ear: connected as long as the microphone is open, paid by the second, no word lost before it is ready."""

import asyncio
import json
from types import SimpleNamespace

import pytest

from livekit.agents.stt import SpeechEventType

from book.prices import hearing_cost
from tests.worker_stand_ins import play, purse_in, spend_everything
from worker.ear import NOTICES_AFTER, Ear

FRAME = SimpleNamespace(duration=0.05)


class Listening:
    """Stands in for one connection to Sarvam's ear."""

    def __init__(self, connects_after=0.4, fails_after=None):
        self.connects_after, self.fails_after = connects_after, fails_after
        self.heard, self.flushed, self.closed = [], 0, False
        self.events = asyncio.Queue()

    def push(self, frame):
        self.heard.append(frame)

    def flush(self):
        self.flushed += 1

    async def connected(self):
        await asyncio.sleep(self.connects_after)

    async def close(self):
        self.closed = True

    async def __aiter__(self):
        if self.fails_after is not None:
            await asyncio.sleep(self.fails_after)
            raise ConnectionError("the words of a person may stand in here")
        while True:
            yield await self.events.get()

    def says(self, kind, text="", end_time=0.0):
        self.events.put_nowait(SimpleNamespace(type=kind, alternatives=[SimpleNamespace(text=text, end_time=end_time)]))


class Hearer:
    def __init__(self):
        self.told = []

    def __getattr__(self, name):
        return lambda *words: self.told.append((name, *words))


def seconds_paid(folder):
    rows = [json.loads(row) for row in (folder / "ledger.jsonl").read_text().splitlines()]
    last = {row["request"]: row for row in rows if row["product"] == "saaras:v4"}
    return sum(row["rupees"] for row in last.values()) / hearing_cost(1)


def test_the_ear_is_paid_for_as_long_as_the_microphone_was_open(tmp_path):
    async def walk():
        for seconds in (3.0, 25.0, 10.0):
            listening = Listening()
            ear = Ear(lambda: listening, purse_in(tmp_path), Hearer())
            await asyncio.sleep(seconds)
            await ear.close()
            assert listening.closed
            paid.append(seconds_paid(tmp_path))
            await asyncio.sleep(100)

    paid = []
    play(walk())
    assert paid == pytest.approx([3.0, 28.0, 38.0], abs=0.01)


def test_ten_seconds_are_held_at_a_time_and_the_hold_stands_before_the_ear_is_connected(tmp_path):
    held = []

    def listen():
        held.append(purse_in(tmp_path).spent())
        return Listening()

    async def walk():
        ear = Ear(listen, purse_in(tmp_path), Hearer())
        await asyncio.sleep(12)
        held.append(purse_in(tmp_path).spent())
        await ear.close()

    play(walk())
    assert held == pytest.approx([hearing_cost(10), hearing_cost(20)], abs=1e-5)


def test_sound_kept_from_before_the_track_came_is_paid_too(tmp_path):
    async def walk():
        ear = Ear(Listening, purse_in(tmp_path), Hearer())
        for _ in range(100):
            ear.push(FRAME)
        await asyncio.sleep(1)
        await ear.close()

    play(walk())
    assert seconds_paid(tmp_path) == pytest.approx(5.0, abs=0.01)


def test_what_is_heard_goes_to_the_hearer_in_order(tmp_path):
    async def walk():
        listening, hearer = Listening(), Hearer()
        ear = Ear(lambda: listening, purse_in(tmp_path), hearer, ["Bayo"])
        ear.push(FRAME)
        await asyncio.sleep(1)
        ear.push(FRAME)
        for kind, text in (
            (SpeechEventType.START_OF_SPEECH, ""), (SpeechEventType.RECOGNITION_USAGE, ""),
            (SpeechEventType.FINAL_TRANSCRIPT, " Who Is Bayo? "), (SpeechEventType.END_OF_SPEECH, ""),
        ):
            listening.says(kind, text)
        await asyncio.sleep(1)
        ear.flush()
        await ear.close()
        assert listening.heard == [FRAME, FRAME] and listening.flushed == 1
        return hearer.told

    assert play(walk()) == [("ear_open",), ("speech_began",), ("words", "Who is Bayo?"), ("speech_ended", NOTICES_AFTER)]


def test_how_long_she_has_been_quiet_is_counted_in_the_sound_itself(tmp_path):
    """Sarvam says at which second of the sound her last word ended; the notice of it comes later, now more, now less."""
    async def walk():
        listening, hearer = Listening(), Hearer()
        ear = Ear(lambda: listening, purse_in(tmp_path), hearer)
        for pushed, said_until in ((40, 1.2), (20, 2.9), (10, 0.0)):  # after 2, 3 and 3.5 seconds of sound
            for _ in range(pushed):
                ear.push(FRAME)
            await asyncio.sleep(1)
            listening.says(SpeechEventType.START_OF_SPEECH)
            listening.says(SpeechEventType.FINAL_TRANSCRIPT, "Who?", said_until)
            listening.says(SpeechEventType.END_OF_SPEECH)
            await asyncio.sleep(1)
        await ear.close()
        return [quiet for name, *quiet in hearer.told if name == "speech_ended"]

    assert play(walk()) == [[pytest.approx(0.8)], [pytest.approx(0.1)], [NOTICES_AFTER]]


def test_an_ear_that_breaks_before_it_is_ready_is_connected_anew_and_hears_the_first_words(tmp_path):
    ways = [Listening(fails_after=0.2), Listening()]

    async def walk():
        hearer = Hearer()
        ear = Ear(lambda: next(left), purse_in(tmp_path), hearer)
        ear.push(FRAME)
        await asyncio.sleep(3)
        await ear.close()
        return hearer.told

    left = iter(ways)
    assert ("ear_open",) in play(walk())
    assert ways[1].heard == [FRAME] and ways[0].closed


def test_an_ear_that_keeps_breaking_says_so_once_and_costs_no_more(tmp_path):
    async def walk():
        hearer = Hearer()
        Ear(lambda: Listening(fails_after=0.1), purse_in(tmp_path), hearer)
        await asyncio.sleep(60)
        return hearer.told

    assert play(walk()).count(("ear_lost",)) == 1
    assert seconds_paid(tmp_path) < 2


def test_no_ear_is_connected_when_the_money_is_spent(tmp_path):
    def never():
        raise AssertionError("an ear was connected although the money is spent")

    async def walk():
        hearer = Hearer()
        Ear(never, spend_everything(tmp_path), hearer)
        await asyncio.sleep(1)
        return hearer.told

    assert play(walk()) == [("ear_lost",)]


def test_the_ear_closes_when_the_money_runs_out_under_way(tmp_path):
    async def walk():
        listening, hearer = Listening(), Hearer()
        Ear(lambda: listening, purse_in(tmp_path, limit=hearing_cost(25)), hearer)
        await asyncio.sleep(60)
        return listening.closed, hearer.told

    assert play(walk()) == (True, [("ear_open",), ("ear_lost",)])
    assert seconds_paid(tmp_path) == pytest.approx(20.0, abs=0.01)


def test_a_connection_that_stood_for_a_while_may_break_as_often_as_it_likes(tmp_path):
    async def walk():
        hearer = Hearer()
        ear = Ear(lambda: Listening(fails_after=6.0), purse_in(tmp_path), hearer)
        await asyncio.sleep(50)
        await ear.close()
        return hearer.told

    told = play(walk())
    assert told.count(("ear_open",)) == 9 and ("ear_lost",) not in told
