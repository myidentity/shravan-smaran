"""One press on "Ask a question" by somebody who reads with her own eyes: one question, and its answer is written and not said."""

import asyncio

import pytest

from tests.made_night import LINES
from tests.stand_in import refused
from tests.worker_scene import Scene
from tests.worker_stand_ins import Sarvam, looks, play, proof, spend_everything, stands_on

ANSWER = "He hid it under the mat."


@pytest.fixture
def run(tmp_path, made_night):
    def run(walk, **with_it):
        scene = Scene(tmp_path, made_night, way="eye", **with_it)

        async def whole():
            scene.start()
            await walk(scene)
            await asyncio.sleep(30)

        play(whole())
        return scene

    return run


async def one_question(scene):
    await scene.says("Where is the key?")
    await asyncio.sleep(10)


def test_the_answer_comes_with_its_line_of_the_book_and_the_word_of_its_sound_and_is_not_said(run):
    scene = run(one_question, sarvam=Sarvam(checks=[looks(told=0.5), proof(), stands_on({5: 0.9})]))
    assert scene.kinds == ["ear", "heard", "thinking", "ear", "answer"]
    answer, (stored,) = scene.of("answer")[0], scene.of("answer")[0].stored
    assert (answer.text, answer.kind, answer.book) == (ANSWER, "answer", LINES["en"][5])
    assert answer.sound == stored["sound"] and len(answer.sound) > 40 and (stored["answer"], stored["rests_on"]) == (ANSWER, 5)
    assert scene.synthesis.asked == [] and scene.loudspeaker.played == []
    assert "reader has read" in scene.sarvam.asked_to_write[0]["messages"][0]["content"]


def test_a_fixed_sentence_comes_without_them(run):
    answer = run(one_question, sarvam=Sarvam(checks=[looks(told=0.1)])).of("answer")[0]
    assert (answer.kind, answer.book, answer.sound) == ("not_told", None, None)


def test_the_books_line_alone_can_be_the_answer(run):
    answer = run(one_question, sarvam=Sarvam(checks=[looks(), proof(tells=0.1), stands_on({5: 0.9})])).of("answer")[0]
    assert (answer.kind, answer.text, answer.book, answer.sound) == ("line", "", LINES["en"][5], None)


def test_the_ear_closes_when_the_question_is_complete(run):
    async def walk(scene):
        await scene.says("Where is the key?")
        await asyncio.sleep(1.6)
        assert scene.of("thinking") and not scene.of("answer") and scene.ear.open is False
        await scene.says("And who has it?")
        await asyncio.sleep(10)

    scene = run(walk)
    assert [message.open for message in scene.of("ear")] == [True, False]
    assert len(scene.of("thinking")) == len(scene.of("answer")) == 1 and len(scene.of("heard")) == 1


def test_done_ends_it_too_and_the_closed_microphone_does_not_end_the_answer(run):
    async def walk(scene):
        scene.ear.when_flushed = lambda: asyncio.get_running_loop().call_later(0.16, scene.talk.words, "Where is it?")
        scene.talk.speech_began()
        await asyncio.sleep(1)
        scene.talk.done()
        scene.talk.gone()
        await asyncio.sleep(5)

    scene = run(walk)
    assert scene.of("answer")[0].text == ANSWER and scene.of("thinking")[0].text == "Where is it?"


def test_a_question_that_got_no_answer_can_be_asked_once_more(run):
    async def walk(scene):
        await scene.says("Where is the key?")
        await asyncio.sleep(2)
        scene.talk.retry(scene.of("thinking")[0].q)
        await asyncio.sleep(10)
        scene.talk.again(scene.of("thinking")[0].q)
        scene.talk.retry(scene.of("thinking")[0].q)

    scene = run(walk, sarvam=Sarvam(checks=[(3.9, refused(500))]))
    assert [message.q for message in scene.of("thinking")] == [scene.of("answer")[0].q] * 2
    assert len(scene.of("answer")) == 1 and scene.synthesis.asked == []


def test_whoever_goes_on_with_the_book_is_told_nothing_more(run):
    async def walk(scene):
        await scene.says("Where is the key?")
        await asyncio.sleep(1.55)
        scene.talk.hush()

    scene = run(walk)
    assert not scene.of("answer") and scene.of("answer") == []


def test_without_money_it_says_that_it_failed(run, tmp_path):
    scene = run(one_question, purse=spend_everything(tmp_path))
    assert scene.kinds == ["ear", "heard", "thinking", "ear", "failed"] and scene.of("failed")[0].q == scene.of("thinking")[0].q
