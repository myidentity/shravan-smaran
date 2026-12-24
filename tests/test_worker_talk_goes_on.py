"""What the page presses while Svaram thinks or speaks, and what happens when something fails, by a made-up clock."""

import asyncio

import pytest

from tests.stand_in import refused, written
from tests.worker_scene import run  # noqa: F401 (a fixture)
from tests.worker_stand_ins import ANNA, BINA, Sarvam, Synthesis, looks, purse_in, spend_everything

ANSWER = "He hid it under the mat."


def test_again_says_the_answer_once_more_and_costs_nothing(run, tmp_path):
    async def walk(scene):
        await scene.says("Where is the key?")
        await asyncio.sleep(8)
        spent = purse_in(tmp_path).spent()
        scene.talk.again(scene.of("answer")[0].q)
        await asyncio.sleep(8)
        assert purse_in(tmp_path).spent() == spent

    scene = run(walk)
    assert scene.kinds[-2:] == ["answer", "spoken"]
    assert scene.loudspeaker.text == f"{ANSWER} {ANSWER}"
    assert len(scene.synthesis.asked) == len(scene.sarvam.asked_to_write) == 1


def test_again_while_it_is_speaking_begins_anew_with_one_voice(run):
    async def walk(scene):
        await scene.says("Where is the key?")
        await asyncio.sleep(3.0)
        scene.talk.again(scene.of("answer")[0].q)
        await asyncio.sleep(8)

    scene = run(walk)
    assert scene.kinds[3:] == ["answer", "spoken", "answer", "spoken"]
    assert scene.loudspeaker.text.endswith(ANSWER)
    assert scene.loudspeaker.text != f"{ANSWER} {ANSWER}"
    times = [at for at, _ in scene.loudspeaker.played]
    cut_short = [earlier for earlier, later in zip(times, times[1:]) if later - earlier < 0.049]
    assert len(cut_short) <= 1  # only the frame that was playing at the press


def test_again_for_a_question_that_is_not_hers_or_not_answered_does_nothing(run):
    async def walk(scene):
        await scene.says("Where is the key?")
        await asyncio.sleep(1.6)
        scene.talk.again(scene.of("thinking")[0].q)
        scene.talk.again(999)
        await asyncio.sleep(10)

    assert run(walk, sarvam=Sarvam(checks=[(3.0, looks())])).kinds == ["ear", "heard", "thinking", "answer", "spoken"]


def test_retry_asks_the_same_question_again_and_there_is_one_answer(run):
    async def walk(scene):
        await scene.says("Where is the key?")
        await asyncio.sleep(1.5 + 10)
        scene.talk.retry(scene.of("thinking")[0].q)
        await asyncio.sleep(30)

    late = (12.0, written("It was the first answer."))
    scene = run(walk, sarvam=Sarvam(writings=[late, written(ANSWER)]))
    assert [message.text for message in scene.of("answer")] == [ANSWER]
    assert len({message.q for message in scene.of("thinking") + scene.of("answer")}) == 1
    assert scene.loudspeaker.text == ANSWER
    assert scene.db.execute("SELECT count(*) FROM questions").fetchone()[0] == 1


def test_retry_after_the_answer_has_come_changes_nothing(run):
    async def walk(scene):
        await scene.says("Where is the key?")
        await asyncio.sleep(2.5)
        scene.talk.retry(scene.of("thinking")[0].q)
        await asyncio.sleep(10)

    scene = run(walk)
    assert scene.kinds == ["ear", "heard", "thinking", "answer", "spoken"] and scene.loudspeaker.text == ANSWER


def test_when_she_goes_on_while_svaram_thinks_nothing_is_spoken_any_more(run):
    async def walk(scene):
        await scene.says("Where is the key?")
        await asyncio.sleep(1.55)
        scene.talk.hush()
        await asyncio.sleep(70)

    scene = run(walk)
    assert scene.kinds == ["ear", "heard", "thinking", "ear"]
    assert scene.loudspeaker.played == [] and scene.synthesis.asked == [] and not scene.ear.open


def test_when_she_goes_on_while_svaram_speaks_it_is_silent_at_once(run):
    async def walk(scene):
        await scene.says("Where is the key?")
        await asyncio.sleep(2.5)
        scene.talk.hush()
        await asyncio.sleep(70)

    scene = run(walk)
    assert scene.kinds == ["ear", "heard", "thinking", "answer", "spoken", "ear"]
    assert "mat." not in scene.loudspeaker.text and not scene.ear.open


@pytest.mark.parametrize("after", [1.55, 2.5])  # while Svaram thinks; while it speaks
def test_a_microphone_closed_after_the_question_does_not_cost_her_the_answer(run, after):
    async def walk(scene):
        await scene.says("Where is the key?")
        await asyncio.sleep(after)
        scene.talk.gone()
        await asyncio.sleep(0.01)
        assert not scene.ear.open
        await asyncio.sleep(70)

    scene = run(walk)
    assert scene.loudspeaker.text == ANSWER
    assert sorted(scene.kinds) == sorted(["ear", "heard", "thinking", "ear", "answer", "spoken"]), "and no `quiet` after it"


def test_a_microphone_closed_right_after_done_still_waits_for_her_last_words(run):
    async def walk(scene):
        scene.talk.speech_began()
        await asyncio.sleep(1)
        scene.talk.done()
        scene.talk.gone()
        await asyncio.sleep(0.2)
        assert scene.ear.open
        scene.talk.words("Where is the key?")
        await asyncio.sleep(0.01)
        assert not scene.ear.open
        await asyncio.sleep(10)

    scene = run(walk)
    assert scene.of("thinking")[0].text == "Where is the key?" and scene.loudspeaker.text == ANSWER


def test_a_microphone_closed_in_the_middle_of_a_question_asks_nothing(run):
    async def walk(scene):
        await scene.says("Where is")
        scene.talk.gone()
        await asyncio.sleep(70)

    scene = run(walk)
    assert scene.kinds == ["ear", "heard", "ear"] and scene.sarvam.asked_to_write == []


def test_the_line_of_the_press_holds_although_her_place_has_moved(run):
    async def walk(scene):
        scene.db.execute("UPDATE people SET line = 13 WHERE id = ?", (ANNA,))
        await scene.says("Where is the key?")
        await asyncio.sleep(10)

    scene = run(walk, line=5)
    for given in (scene.sarvam.asked_to_write[0]["messages"][0]["content"], scene.sarvam.asked_to_check[0]["state"]):
        assert "He hid it under the mat." in given and "His mother saw" not in given


def test_an_answer_in_the_wrong_script_is_not_spoken(run):
    async def walk(scene):
        await scene.says("ಕೀಲಿ ಎಲ್ಲಿದೆ?")
        await asyncio.sleep(10)

    scene = run(walk, person=BINA, sarvam=Sarvam(writings=[written("ಚಾಪೆಯ under ಕೆಳಗೆ.")]))
    assert scene.of("answer")[0].kind == "no_check"
    assert scene.synthesis.asked == [("ಅದನ್ನು ಈಗ ನೋಡಲು ನನಗೆ ಆಗಲಿಲ್ಲ. ದಯವಿಟ್ಟು ಇನ್ನೊಮ್ಮೆ ಕೇಳಿ.", "kn")]


def test_when_the_money_is_spent_nothing_is_asked_or_spoken_and_the_ear_closes(run, tmp_path):
    async def walk(scene):
        await scene.says("Where is the key?")
        await asyncio.sleep(10)

    scene = run(walk, purse=spend_everything(tmp_path))
    assert scene.kinds == ["ear", "heard", "thinking", "ear", "failed"]
    assert scene.of("failed")[0].q == scene.of("thinking")[0].q
    assert scene.sarvam.asked_to_write == scene.sarvam.asked_to_check == scene.synthesis.asked == []
    assert not scene.ear.open


def test_when_the_voice_fails_she_can_still_read_the_answer(run):
    async def walk(scene):
        await scene.says("Where is the key?")
        await asyncio.sleep(10)

    scene = run(walk, synthesis=Synthesis(fails=True))
    assert scene.kinds == ["ear", "heard", "thinking", "answer", "spoken", "failed"]


def test_an_ear_that_is_lost_is_told_to_the_page(run):
    async def walk(scene):
        scene.talk.ear_lost()
        await asyncio.sleep(70)

    scene = run(walk)
    assert scene.kinds == ["ear", "ear", "failed"] and not hasattr(scene.of("failed")[0], "q")


def test_a_refused_check_ends_in_the_sentence_that_says_so(run):
    async def walk(scene):
        await scene.says("Where is the key?")
        await asyncio.sleep(12)

    scene = run(walk, sarvam=Sarvam(checks=[refused(429), refused(429)]))
    assert scene.of("answer")[0].kind == "no_check"


def test_the_microphone_stays_open_for_a_further_question_with_the_same_line(run):
    async def walk(scene):
        for question in ("Where is the key?", "And the mat?"):
            await scene.says(question)
            await asyncio.sleep(10)

    scene = run(walk)
    assert [message.text for message in scene.of("thinking")] == ["Where is the key?", "And the mat?"]
    assert {message.ask for message in scene.told} == {scene.number} and scene.ear.open
