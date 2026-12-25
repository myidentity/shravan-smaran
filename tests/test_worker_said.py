"""An answer in writing said aloud on a press: its sound is made once, begins as soon as there is some, and is forgotten after an hour."""

import asyncio
import json
import struct

import pytest

from book.ledger import Ledger
from book.prices import speech_cost
from livekit import rtc
from tests.test_worker_written import Desk, spent_by
from tests.worker_made_up_sarvam import made_up  # noqa: F401 (a fixture)
from tests.worker_stand_ins import ANNA, BINA, now, play
from worker import said
from worker.asking import OutOfMoney
from worker.voice import VoiceFailed

ANSWER = "He hid it under the mat."
HEAD = 44


class Synthesis:
    """Stands in for Sarvam's voice: one frame of a tenth of a second for each word, half a second apart."""

    def __init__(self, breaks_after=None):
        self.asked, self.breaks_after = [], breaks_after

    async def __call__(self, text, language):
        self.asked.append((text, language))
        for number, _ in enumerate(text.split(), start=1):
            await asyncio.sleep(0.5)
            if self.breaks_after is not None and number > self.breaks_after:
                raise ConnectionError(text)
            yield rtc.AudioFrame(struct.pack("<h", number) * 2400, 24_000, 1, 2400)


@pytest.fixture
def run(tmp_path, made_night):
    def run(walk, synthesis=None, **with_it):
        desk = Desk(tmp_path, made_night, synthesize=synthesis or Synthesis(), **with_it)

        async def whole():
            await walk(desk, desk.answers)
            await desk.answers.close()

        play(whole())
        return desk

    return run


async def an_answer(desk, typed=1, person=ANNA):
    """Asks, and gives back the word of the answer's sound."""
    desk.take(desk.press(person=person, typed=typed, language="en"), person=person)
    await asyncio.sleep(5)
    return desk.messages[-1]["sound"]


async def heard(found):
    """(when each piece came, all of it)"""
    kind, pieces = found
    assert kind == "audio/wav"
    came = [(now(), piece) async for piece in pieces]
    return [at for at, _ in came], b"".join(piece for _, piece in came)


def test_it_begins_with_the_first_sound_and_holds_every_word_of_the_answer(run):
    async def walk(desk, answers):
        word, began = await an_answer(desk), now()
        found = await answers.sound(word)
        assert now() - began == pytest.approx(0.5), "it does not wait for the rest"
        times, sound = await heard(found)
        assert [at - began for at in times] == pytest.approx([0.5, 1.0, 1.5, 2.0, 2.5, 3.0])
        assert sound[:4] == b"RIFF" and sound[8:16] == b"WAVEfmt " and sound[36:40] == b"data"
        assert struct.unpack("<HHIIHH", sound[20:36]) == (1, 1, 24_000, 48_000, 2, 16)
        assert sound[4:8] == sound[40:44] == b"\xff" * 4, "nobody knows yet how long it will be"
        assert sound[HEAD:] == b"".join(struct.pack("<h", number) * 2400 for number in range(1, 7))

    run(walk)


def test_two_who_ask_at_once_and_one_who_asks_later_pay_once(run, tmp_path):
    synthesis = Synthesis()

    async def walk(desk, answers):
        word, before = await an_answer(desk), Ledger(tmp_path / "ledger.jsonl").spent()
        both = await asyncio.gather(*(answers.sound(word) for _ in range(2)))
        (_, one), (_, two) = await asyncio.gather(*(heard(found) for found in both))
        began = now()
        _, later = await heard(await answers.sound(word))
        assert one == two == later and now() == began
        assert Ledger(tmp_path / "ledger.jsonl").spent() - before == pytest.approx(speech_cost(len(ANSWER)))

    run(walk, synthesis)
    assert synthesis.asked == [(ANSWER, "en")]


def test_whoever_stops_listening_does_not_stop_the_making(run):
    synthesis = Synthesis()

    async def walk(desk, answers):
        word = await an_answer(desk)
        _, pieces = await answers.sound(word)
        await anext(pieces)
        await pieces.aclose()
        await asyncio.sleep(10)
        assert len((await heard(await answers.sound(word)))[1]) == HEAD + 6 * 4800

    run(walk, synthesis)
    assert len(synthesis.asked) == 1


def test_it_is_forgotten_after_an_hour_and_made_again_when_it_is_asked_for(run):
    synthesis = Synthesis()

    async def walk(desk, answers):
        word = await an_answer(desk)
        await answers.sound(word)
        await asyncio.sleep(3590)
        await answers.sound(word)
        assert len(synthesis.asked) == 1 and len(answers._sounds._kept) == 1
        await asyncio.sleep(15)
        assert len(answers._sounds._kept) == 0, "also when nobody asks"
        await answers.sound(word)
        assert len(synthesis.asked) == 2

    run(walk, synthesis)


def test_so_many_are_kept_and_the_oldest_goes_first(run, monkeypatch):
    assert said.MOST_KEPT == 200
    monkeypatch.setattr(said, "MOST_KEPT", 2)
    synthesis = Synthesis()

    async def walk(desk, answers):
        words = [await an_answer(desk, typed) for typed in (1, 2, 3)]
        for word in (*words, words[2], words[1], words[0]):
            await answers.sound(word)
        assert len(synthesis.asked) == 4 and len(answers._sounds._kept) == 2

    run(walk, synthesis)


@pytest.mark.parametrize("word", ["", "a-word-that-was-never-given", "' OR 1=1 --"])
def test_a_word_that_stands_under_no_answer_has_no_sound(run, word):
    async def walk(desk, answers):
        await an_answer(desk)
        assert await answers.sound(word) is None

    run(walk)


@pytest.mark.parametrize("words", [0, 2])
def test_a_voice_that_fails_says_so_and_is_asked_anew_the_next_time(run, words):
    synthesis = Synthesis(breaks_after=words)

    async def walk(desk, answers):
        word = await an_answer(desk)
        for _ in range(2):
            with pytest.raises(VoiceFailed):
                await heard(await answers.sound(word))

    run(walk, synthesis)
    assert len(synthesis.asked) == 2


def test_it_counts_as_talk_and_ends_when_only_the_last_rupees_of_the_day_are_left(run, tmp_path):
    synthesis = Synthesis()

    async def walk(desk, answers):
        word = await an_answer(desk)
        for person in range(10, 16):
            spent_by(tmp_path, person, 4.99, mark=f"mark-{person}")
        with pytest.raises(OutOfMoney):
            await answers.sound(word)

    run(walk, synthesis)
    assert synthesis.asked == []


def test_it_is_paid_as_hers_whose_answer_it_is(run, tmp_path):
    async def walk(desk, answers):
        word = await an_answer(desk, person=BINA)
        desk.db.execute("INSERT INTO seen (person, at, mark) VALUES (?, 0, 'mark-7')", (BINA,))
        await answers.sound(word)

    run(walk)
    row = json.loads((tmp_path / "ledger.jsonl").read_text().splitlines()[-1])
    assert row["product"] == "bulbul:v4-flash" and row["whose"].endswith(f"-own-{BINA}") and row["mark"] == "mark-7"


async def test_through_the_kit_it_is_svarams_own_voice(tmp_path, made_night, made_up):  # noqa: F811
    desk = Desk(tmp_path, made_night)
    desk.take(desk.press())
    while not desk.told:
        await asyncio.sleep(0.02)
    _, sound = await heard(await desk.answers.sound(desk.messages[0]["sound"]))
    assert len(sound) - HEAD == pytest.approx(48_000, abs=4800) and " ".join(made_up.texts) == ANSWER
    assert made_up.config["speaker"] == "aparna_en_companion"
    await desk.answers.close()
