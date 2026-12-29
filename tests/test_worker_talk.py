"""One press on "Ask a question", from the first word to the end, by a made-up clock and with nothing paid."""

import asyncio

import pytest

from tests.stand_in import refused, written
from tests.worker_scene import run  # noqa: F401 (a fixture)
from tests.worker_stand_ins import A_WORD, Sarvam, looks, now

ANSWER = "He hid it under the mat."
ANSWER_LASTS = 6 * A_WORD
HELD = "We haven’t come to that yet. Shall we read on, and find out together?"


def test_a_question_is_heard_thought_about_answered_and_spoken(run):
    async def walk(scene):
        await scene.says("Where is the key?")
        await asyncio.sleep(10)

    scene = run(walk)
    assert scene.kinds == ["ear", "heard", "thinking", "answer", "spoken"]
    assert scene.of("ear")[0].open is True
    assert scene.of("heard")[0].text == scene.of("thinking")[0].text == "Where is the key?"
    answer = scene.of("answer")[0]
    assert (answer.text, answer.kind, answer.ask, answer.q) == (ANSWER, "answer", scene.number, scene.of("thinking")[0].q)
    assert scene.loudspeaker.text == ANSWER
    assert scene.of("spoken")[0].at - answer.at == pytest.approx(ANSWER_LASTS, abs=0.1)


def test_the_question_ends_after_one_and_a_half_quiet_seconds(run):
    async def walk(scene):
        await scene.says("Where is the key?", seconds=2.0)
        await asyncio.sleep(3)

    assert run(walk).of("thinking")[0].at == pytest.approx(3.5)


def test_the_page_is_told_only_what_stands_in_the_store_already(run):
    async def walk(scene):
        await scene.says("Where is the key?")
        await asyncio.sleep(10)

    scene = run(walk)
    asked, answered = scene.of("thinking")[0], scene.of("answer")[0]
    assert asked.stored[0]["heard"] == "Where is the key?" and asked.stored[0]["kind"] is None
    assert (answered.stored[0]["answer"], answered.stored[0]["kind"]) == (ANSWER, "answer")


def test_a_short_pause_does_not_cut_a_question_in_two(run):
    async def walk(scene):
        await scene.says("Where is the key")
        await asyncio.sleep(1.4)
        await scene.says("that he found?", seconds=4.0)
        await asyncio.sleep(1.4)
        assert not scene.of("thinking")
        await asyncio.sleep(1)

    scene = run(walk)
    assert [message.text for message in scene.of("heard")] == ["Where is the key", "Where is the key that he found?"]
    assert [message.text for message in scene.of("thinking")] == ["Where is the key that he found?"]


def test_done_ends_the_question_as_soon_as_the_ear_has_written_it(run):
    async def walk(scene):
        scene.ear.when_flushed = lambda: asyncio.get_running_loop().call_later(0.16, scene.talk.words, "Where is it?")
        scene.talk.speech_began()
        await asyncio.sleep(1)
        scene.talk.done()
        await asyncio.sleep(1)

    scene = run(walk)
    assert len(scene.ear.flushed_at) == 1
    assert scene.of("thinking")[0].at == pytest.approx(1.16)


def test_after_done_nobody_waits_for_the_ear_to_say_that_she_is_quiet(run):
    """The ear writes at once when told to, but may say much later, or never, that the speech has ended."""
    async def walk(scene):
        scene.ear.when_flushed = lambda: asyncio.get_running_loop().call_later(0.16, scene.talk.words, "Where is it?")
        scene.talk.speech_began()
        await asyncio.sleep(1)
        scene.talk.done()
        await asyncio.sleep(10)
        scene.talk.words("And the mat?")
        await asyncio.sleep(2)

    scene = run(walk)
    assert scene.of("answer")[0].at < 1.5
    assert scene.of("thinking")[1].at == pytest.approx(11 + 1.5)


def test_done_after_the_last_word_is_written_needs_no_waiting(run):
    async def walk(scene):
        await scene.says("Where is it?")
        await asyncio.sleep(0.3)
        scene.talk.done()
        await asyncio.sleep(0.2)

    assert run(walk).of("thinking")[0].at == pytest.approx(1.3)


def test_done_waits_for_the_ear_no_longer_than_one_and_a_half_seconds(run):
    async def walk(scene):
        await scene.says("Where is")
        await asyncio.sleep(0.2)
        scene.talk.speech_began()
        scene.talk.done()
        await asyncio.sleep(1.4)
        assert not scene.of("thinking")
        await asyncio.sleep(0.5)

    scene = run(walk)
    assert (scene.of("thinking")[0].text, scene.of("thinking")[0].at) == ("Where is", pytest.approx(2.7))


def test_the_last_words_that_come_after_done_was_waited_for_still_belong_to_the_question(run):
    async def walk(scene):
        await scene.says("Where is")
        await asyncio.sleep(0.2)
        scene.talk.speech_began()
        scene.talk.done()
        await asyncio.sleep(1.6)
        scene.talk.words("the key?")
        scene.talk.speech_ended()
        await asyncio.sleep(10)

    scene = run(walk)
    assert scene.of("thinking")[-1].text == "Where is the key?"
    assert scene.of("thinking")[-1].at == pytest.approx(2.8)
    assert len(scene.of("answer")) == 1 and scene.of("answer")[0].q == scene.of("thinking")[-1].q


@pytest.mark.parametrize("speak", [False, True])
def test_when_not_a_word_was_heard_the_page_is_told_so(run, speak):
    async def walk(scene):
        if speak:
            await scene.says("")
        else:
            scene.talk.done()
        await asyncio.sleep(1.6)

    scene = run(walk)
    assert scene.kinds == ["ear", "nothing"]
    assert scene.sarvam.asked_to_write == [] and scene.db.execute("SELECT count(*) FROM questions").fetchone()[0] == 0


def test_words_that_come_while_svaram_thinks_go_on_with_the_same_question(run):
    async def walk(scene):
        await scene.says("Where is the key")
        await asyncio.sleep(1.6)
        await scene.says("and the mat?", seconds=0.5)
        await asyncio.sleep(10)

    scene = run(walk, sarvam=Sarvam(checks=[(3.0, looks())]))
    assert [message.text for message in scene.of("thinking")] == ["Where is the key", "Where is the key and the mat?"]
    assert [message.q for message in scene.of("answer")] == [scene.of("thinking")[1].q]


def test_svaram_does_not_begin_while_she_is_speaking(run):
    async def walk(scene):
        await scene.says("Where is the key")
        await asyncio.sleep(1.55)
        await scene.says("and the mat?", seconds=2.0)
        await asyncio.sleep(10)

    scene = run(walk)
    assert len(scene.of("answer")) == 1 and scene.of("answer")[0].q == scene.of("thinking")[-1].q
    assert scene.of("thinking")[-1].text == "Where is the key and the mat?"


def test_nothing_is_told_or_spoken_before_the_check_has_decided(run):
    async def walk(scene):
        await scene.says("What will she say?")
        await asyncio.sleep(1.5 + 2.9)
        assert not scene.of("answer") and scene.synthesis.asked == []
        await asyncio.sleep(8)

    scene = run(walk, sarvam=Sarvam(checks=[(3.0, looks(later=0.9, told=0.5)), refused(500)], writings=[(0.1, written("She laughs."))]))
    assert (scene.of("answer")[0].kind, scene.of("answer")[0].text) == ("held", HELD)
    assert "She laughs." not in repr(scene.synthesis.asked)


def test_a_word_of_hers_stops_svaram_and_opens_the_next_question(run):
    async def walk(scene):
        await scene.says("Where is the key?")
        await asyncio.sleep(2.4)
        assert scene.of("answer") and not scene.of("spoken")
        await scene.says("Who was her father?", seconds=0.8)
        await asyncio.sleep(0.1)
        assert scene.of("spoken") and "mat." not in scene.loudspeaker.text
        await asyncio.sleep(10)

    scene = run(walk)
    assert [message.text for message in scene.of("thinking")] == ["Where is the key?", "Who was her father?"]
    assert scene.kinds == ["ear", "heard", "thinking", "answer", "spoken", "heard", "thinking", "answer", "spoken"]
    assert {"role": "user", "content": "Where is the key?"} in scene.sarvam.asked_to_write[1]["messages"]


def test_svarams_own_words_coming_back_neither_stop_it_nor_ask_anything(run):
    async def walk(scene):
        await scene.says("Where is the key?")
        await asyncio.sleep(2.0)
        for piece in ("He hid", "it under", "the mat."):
            await scene.says(piece, seconds=0.7)
        await scene.says("under the mat", seconds=0.6)
        await asyncio.sleep(20)

    scene = run(walk)
    assert scene.kinds == ["ear", "heard", "thinking", "answer", "spoken"]
    assert scene.loudspeaker.text == ANSWER


def test_the_answers_own_words_said_two_seconds_later_are_hers(run):
    async def walk(scene):
        await scene.says("Where is the key?")
        await asyncio.sleep(2.0 + ANSWER_LASTS + 2.0)
        await scene.says("Under the mat?")
        await asyncio.sleep(2)

    assert run(walk).of("thinking")[-1].text == "Under the mat?"


def test_an_echo_does_not_make_the_one_and_a_half_seconds_longer(run):
    async def walk(scene):
        await scene.says("Where is the key?")
        await asyncio.sleep(2.4)
        await scene.says("Wait, who hid it?", seconds=0.6)
        scene.stopped = now() - scene.began
        await asyncio.sleep(0.2)
        await scene.says("under the mat", seconds=0.6)
        await asyncio.sleep(3)

    scene = run(walk)
    assert scene.of("thinking")[-1].at == pytest.approx(scene.stopped + 1.5)


def test_after_sixty_quiet_seconds_the_ear_is_closed(run):
    async def walk(scene):
        await asyncio.sleep(59.9)
        assert scene.ear.open
        await asyncio.sleep(0.2)

    scene = run(walk)
    assert scene.kinds == ["ear", "ear", "quiet"] and scene.told[1].open is False
    assert scene.ear.open is False


def test_the_sixty_seconds_begin_anew_with_an_answers_end_but_not_with_an_echo_or_a_noise(run):
    async def walk(scene):
        await scene.says("Where is the key?")
        await asyncio.sleep(2.0 + ANSWER_LASTS + 0.5)
        await scene.says("under the mat", seconds=0.5)
        await asyncio.sleep(30)
        await scene.says("", seconds=0.5)
        await asyncio.sleep(60)

    scene = run(walk)
    assert scene.of("quiet")[0].at == pytest.approx(scene.of("spoken")[0].at + 60)


def test_sixty_seconds_never_cut_her_off_in_a_word(run):
    async def walk(scene):
        await asyncio.sleep(59)
        await scene.says("Where is the key?", seconds=3.0)
        await asyncio.sleep(3)

    scene = run(walk)
    assert not scene.of("quiet") and scene.of("thinking")


def test_a_noise_without_an_end_does_not_keep_the_ear_open_for_ever(run):
    async def walk(scene):
        scene.talk.speech_began()
        await asyncio.sleep(125)

    assert run(walk).kinds[-1] == "quiet"


def test_the_quiet_is_counted_from_her_last_word_and_not_from_when_the_ear_notices(run):
    async def walk(scene):
        scene.talk.speech_began()
        await asyncio.sleep(1)
        scene.talk.words("Where is the key?")
        scene.talk.speech_ended(quiet_for=0.5)
        await asyncio.sleep(10)

    assert run(walk).of("thinking")[0].at == pytest.approx(1 + 1.0)


@pytest.mark.parametrize("said, moments", [("Where is the key?", 1), ("", 0)])
def test_words_are_a_sign_of_life_and_a_noise_is_none(run, said, moments):
    async def walk(scene):
        await scene.says(said)

    assert run(walk).db.execute("SELECT count(heard_at) FROM seen").fetchone()[0] == moments


# ---- a press that is held


def test_while_she_holds_the_press_no_silence_ends_her_question_and_letting_go_does(run):
    async def walk(scene):
        scene.talk.is_held = True
        await scene.says("Who was")
        await asyncio.sleep(6)
        assert scene.of("thinking") == [], "she thinks, with her finger on the press"
        await scene.says("ill?")
        await asyncio.sleep(3)
        assert scene.of("thinking") == []
        scene.talk.done()
        await asyncio.sleep(0.1)
        assert [one.text for one in scene.of("thinking")] == ["Who was ill?"]

    run(walk)


def test_a_held_press_that_is_let_go_without_a_word_says_so(run):
    async def walk(scene):
        scene.talk.is_held = True
        scene.talk.done()
        await asyncio.sleep(2)

    assert run(walk).kinds[-1] == "nothing"
