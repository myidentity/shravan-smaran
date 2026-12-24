"""One press on "Ask a question", from the first word to the end, by a made-up clock and with nothing paid."""

import asyncio
from types import SimpleNamespace

import pytest

from tests.stand_in import refused, written
from tests.worker_stand_ins import (
    A_WORD, ANNA, BINA, Loudspeaker, Sarvam, Synthesis, club_in, looks, notebook_of, now, play, press, purse_in,
    spend_everything,
)
from worker.judge import Judge
from worker.talk import Talk
from worker.voice import Voice

ANSWER = "He hid it under the mat."
ANSWER_LASTS = 6 * A_WORD
HELD = "We haven’t come to that yet. Shall we read on, and find out together?"


class EarStandIn:
    def __init__(self):
        self.open, self.flushed_at = True, []
        self.when_flushed = lambda: None

    def flush(self):
        self.flushed_at.append(now())
        self.when_flushed()

    async def close(self):
        self.open = False


class Scene:
    """One person with an open microphone. `her` and the page do things; `told` is all the page was told, with times."""

    def __init__(self, folder, night, sarvam=None, person=ANNA, purse=None, synthesis=None, line=7):
        self.db, self.sarvam, self.synthesis = club_in(folder), sarvam or Sarvam(), synthesis or Synthesis()
        self.notebook, self.loudspeaker, self.ear = notebook_of(self.db, person), Loudspeaker(), EarStandIn()
        purse = purse or purse_in(folder)
        self.voice = Voice(purse, self.synthesis, self.loudspeaker)
        self.judge = Judge(self.sarvam, purse, night, self.notebook)
        self.person, self.line, self.told, self.began = person, line, [], None

    def start(self):
        self.began = now()
        self.number = press(self.db, self.person, line=self.line)
        ask = self.notebook.ask(self.number)
        self.talk = Talk(ask, lambda hearer: self.ear, self.judge, self.voice, self.notebook, self._tell)
        self.talk.ear_open()

    def _tell(self, message):
        stored = [dict(row) for row in self.db.execute("SELECT * FROM questions ORDER BY id")]
        self.told.append(SimpleNamespace(at=now() - self.began, stored=stored, **message))

    async def says(self, text, seconds=1.0):
        """She speaks for so long; the ear writes it down a little later."""
        self.talk.speech_began()
        await asyncio.sleep(seconds)
        if text:
            self.talk.words(text)
        self.talk.speech_ended()

    def of(self, kind):
        return [message for message in self.told if message.t == kind]

    @property
    def kinds(self):
        return [message.t for message in self.told]


@pytest.fixture
def run(tmp_path, made_night):
    def run(walk, **with_it):
        scene = Scene(tmp_path, made_night, **with_it)

        async def whole():
            scene.start()
            await walk(scene)
            await asyncio.sleep(0.5)

        play(whole())
        return scene

    return run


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

    scene = run(walk, sarvam=Sarvam(checks=[(3.0, looks(later=0.9))], writings=[(0.1, written("She laughs."))]))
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


@pytest.mark.parametrize("leave", ["hush", "gone"])
def test_when_she_goes_on_while_svaram_thinks_nothing_is_spoken_any_more(run, leave):
    async def walk(scene):
        await scene.says("Where is the key?")
        await asyncio.sleep(1.55)
        getattr(scene.talk, leave)()
        await asyncio.sleep(70)

    scene = run(walk)
    assert scene.kinds == ["ear", "heard", "thinking", "ear"]
    assert scene.loudspeaker.played == [] and scene.synthesis.asked == [] and not scene.ear.open


@pytest.mark.parametrize("leave", ["hush", "gone"])
def test_when_she_goes_on_while_svaram_speaks_it_is_silent_at_once(run, leave):
    async def walk(scene):
        await scene.says("Where is the key?")
        await asyncio.sleep(2.5)
        getattr(scene.talk, leave)()
        await asyncio.sleep(70)

    scene = run(walk)
    assert scene.kinds == ["ear", "heard", "thinking", "answer", "spoken", "ear"]
    assert "mat." not in scene.loudspeaker.text and not scene.ear.open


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
