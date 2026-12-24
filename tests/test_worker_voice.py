"""Svaram's voice: paid once, kept in memory, and it remembers what it said and when."""

import asyncio
import json

import pytest

from book.prices import speech_cost
from tests.worker_stand_ins import A_WORD, Loudspeaker, Synthesis, play, purse_in, spend_everything
from worker.asking import OutOfMoney
from worker.voice import Voice, VoiceFailed

TEXT = "He hid it under the mat."
SECONDS = 6 * A_WORD


async def say(voice, text=TEXT):
    speech = voice.speech(text, "en")
    await speech.begun()
    await voice.play(speech)


def test_a_text_is_said_whole_and_paid_by_its_characters(tmp_path):
    loudspeaker = Loudspeaker()
    play(say(Voice(purse_in(tmp_path), Synthesis(), loudspeaker)))
    assert loudspeaker.text == TEXT
    assert purse_in(tmp_path).spent() == pytest.approx(speech_cost(len(TEXT)))


def test_the_second_time_it_comes_from_memory_and_costs_nothing(tmp_path):
    synthesis, loudspeaker = Synthesis(), Loudspeaker()

    async def walk():
        voice = Voice(purse_in(tmp_path), synthesis, loudspeaker)
        await say(voice)
        await say(voice)

    play(walk())
    assert synthesis.asked == [(TEXT, "en")]
    assert [word for _, word in loudspeaker.played].count("mat.") == 2 * 8
    assert purse_in(tmp_path).spent() == pytest.approx(speech_cost(len(TEXT)))


def test_stopped_half_way_it_is_silent_at_once_and_still_kept_whole(tmp_path):
    synthesis, loudspeaker = Synthesis(), Loudspeaker()

    async def walk():
        voice = Voice(purse_in(tmp_path), synthesis, loudspeaker)
        saying = asyncio.create_task(say(voice))
        await asyncio.sleep(1.0)
        voice.stop()
        await asyncio.sleep(5)
        assert saying.done() and "mat." not in loudspeaker.text
        await say(voice)
        assert loudspeaker.text.endswith(TEXT)

    play(walk())
    assert len(synthesis.asked) == 1


def test_it_knows_what_it_was_saying_until_shortly_after_it_ended(tmp_path):
    async def walk():
        voice = Voice(purse_in(tmp_path), Synthesis(), Loudspeaker())
        clock = asyncio.get_running_loop().time
        assert voice.was_saying(clock()) == ""
        saying = asyncio.create_task(say(voice))
        await asyncio.sleep(1.0)
        assert voice.was_saying(clock()) == TEXT
        await saying
        ended = clock()
        assert voice.was_saying(ended + 0.79) == TEXT
        assert voice.was_saying(ended + 0.81) == ""
        assert voice.was_saying(ended - 1) == TEXT

    play(walk())


@pytest.mark.parametrize("synthesis", [Synthesis(fails=True), Synthesis(breaks_after=0)])
def test_a_voice_that_does_not_come_says_so_and_is_asked_anew_the_next_time(tmp_path, synthesis):
    async def walk():
        voice = Voice(purse_in(tmp_path), synthesis, Loudspeaker())
        for _ in range(2):
            with pytest.raises(VoiceFailed):
                await say(voice)

    play(walk())
    assert len(synthesis.asked) == 2


def test_a_voice_that_breaks_off_says_what_it_has_and_then_fails(tmp_path):
    loudspeaker = Loudspeaker()

    async def walk():
        voice = Voice(purse_in(tmp_path), Synthesis(breaks_after=2), loudspeaker)
        with pytest.raises(VoiceFailed):
            await say(voice)

    play(walk())
    assert loudspeaker.text == "He hid"


def test_nothing_is_synthesized_when_the_money_is_spent(tmp_path):
    synthesis = Synthesis()

    async def walk():
        voice = Voice(spend_everything(tmp_path), synthesis, Loudspeaker())
        with pytest.raises(OutOfMoney):
            await say(voice)

    play(walk())
    assert synthesis.asked == []


def test_a_silent_voice_is_not_waited_for_for_ever(tmp_path):
    async def walk():
        voice = Voice(purse_in(tmp_path), Synthesis(first_after=300), Loudspeaker())
        with pytest.raises(VoiceFailed):
            await asyncio.wait_for(say(voice), 15)

    play(walk())
    rows = [json.loads(row) for row in (tmp_path / "ledger.jsonl").read_text().splitlines()]
    assert len(rows) == 1  # it stays at its most
