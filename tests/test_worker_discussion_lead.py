"""Svaram in a discussion, from what somebody says to what everybody is told, by a made-up clock and with nothing paid."""

import asyncio

import pytest

from tests.made_night import LINES
from tests.stand_in import refused
from tests.worker_discussion_sarvam import ANSWER, HARMLESS, HID, Sarvam
from tests.worker_discussion_scene import run  # noqa: F401 (a fixture)
from tests.worker_stand_ins import ANNA, BINA, CHITRA, Synthesis, purse_in

THE_FACT = "The book has it as under the mat. Shyam found a brass key."
THE_FACT_KN = "ಪುಸ್ತಕದಲ್ಲಿ ಅದು ಚಾಪೆಯ ಕೆಳಗೆ ಇತ್ತು. ಶ್ಯಾಮನಿಗೆ ಹಿತ್ತಾಳೆಯ ಕೀಲಿ ಸಿಕ್ಕಿತು."
THE_ANSWER, THE_ANSWER_KN = (row.split("\t")[1] for row in ANSWER.splitlines())
LIKED = "I liked the well behind the house."
FRIENDLY = {"I liked": HARMLESS}


def one_remark(text=HID, person=ANNA, then=20.0):
    async def walk(scene):
        scene.opens(person)
        await scene.says(person, text)
        await asyncio.sleep(then)

    return walk


# A remark.


def test_a_fact_that_is_wrong_is_put_right_for_everybody_in_their_language(run):
    scene = run(one_remark())
    english, kannada = scene.of("says")
    assert (english.to, kannada.to) == ([ANNA], [BINA])
    assert (english.kind, english.text, english.line, english.quote) == ("fact", THE_FACT, 5, LINES["en"][5])
    assert (kannada.kind, kannada.text, kannada.line, kannada.quote) == ("fact", THE_FACT_KN, 5, LINES["kn"][5])
    assert scene.loudspeaker.text == THE_FACT  # once, in the language of the remark
    assert all(" ".join(one.sentences) == one.text for one in (english, kannada))
    assert scene.kinds == ["hears", "heard", "thinking", "says", "says", "spoken"]
    assert scene.of("spoken")[0].q == english.q == kannada.q


def test_it_stands_in_the_store_before_anybody_is_told(run):
    scene = run(one_remark())
    assert scene.of("thinking")[0].stored[0].english == HID
    fact = scene.of("says")[0].stored[-1]
    assert (fact.person, fact.kind, fact.english, fact.line) == (None, "fact", THE_FACT.replace(". ", ".\n"), 5)
    assert fact.about == scene.of("says")[0].stored[0].number
    assert scene.db.execute("SELECT spoken FROM discussions").fetchone()[0] == 1


def test_a_harmless_remark_is_written_down_and_nothing_is_said(run):
    best = "The well behind the house is best of all."
    scene = run(one_remark(best), sarvam=Sarvam(of={"best of all": HARMLESS}))
    assert scene.said == [(ANNA, "remark", best)] and scene.kinds == ["hears", "heard"] and scene.sarvam.asked("read")


def test_a_memory_is_written_down_and_not_even_checked(run):
    scene = run(one_remark("I hid a key in our well once."), sarvam=Sarvam())
    assert scene.said == [(ANNA, "remark", "I hid a key in our well once.")] and scene.kinds == ["hears", "heard"]
    assert scene.sarvam.names() == []


THIS_WAY, THIS_WAY_KN = "The book has it this way:", "ಪುಸ್ತಕದಲ್ಲಿ ಅದು ಹೀಗಿದೆ:"


@pytest.mark.parametrize(
    "person, heard, spoken", [(ANNA, HID, f"{THIS_WAY} “{LINES['en'][5]}”"), (BINA, "ಅವನು ಬಚ್ಚಿಟ್ಟ.", f"{THIS_WAY_KN} “{LINES['kn'][5]}”")]
)
def test_the_books_line_alone_is_spoken_and_kept_as_a_quotation_and_shown_without_the_marks(run, person, heard, spoken):
    scene = run(one_remark(heard, person), sarvam=Sarvam(so=0.1, english={heard: HID}))
    assert scene.said[-1] == (None, "fact", f"{THIS_WAY} “{LINES['en'][5]}”")
    assert [text for text, _ in scene.synthesis.asked] == [spoken]
    english, kannada = scene.of("says")
    assert (english.text, english.sentences, english.quote) == (THIS_WAY, [THIS_WAY], LINES["en"][5])
    assert (kannada.text, kannada.sentences, kannada.quote) == (THIS_WAY_KN, [THIS_WAY_KN], LINES["kn"][5])


def test_a_remark_in_kannada_is_written_down_in_english_and_put_right_in_kannada(run):
    scene = run(one_remark("ಅವನು ಅದನ್ನು ಬಾವಿಯಲ್ಲಿ ಬಚ್ಚಿಟ್ಟ.", BINA), sarvam=Sarvam(english={"ಅವನು ಅದನ್ನು ಬಾವಿಯಲ್ಲಿ ಬಚ್ಚಿಟ್ಟ.": HID}))
    assert scene.said[0] == (BINA, "remark", HID) and scene.loudspeaker.text == THE_FACT_KN
    assert scene.ears[BINA][0].language == "kn"


HID_KN = "ಶಾಮ ಅದನ್ನು ಬಾವಿಯಲ್ಲಿ ಬಚ್ಚಿಟ್ಟ."
IN_ENGLISH = {HID_KN: HID}


def test_what_was_said_in_kannada_is_looked_at_once_more_as_the_ear_wrote_it(run):
    scene = run(one_remark(HID_KN, BINA), sarvam=Sarvam(english=IN_ENGLISH))
    assert scene.of("says") and HID_KN in repr(scene.sarvam.asked("as_said"))


@pytest.mark.parametrize("wrong", [{"as_said": 0.89}, {"right_as_said": 0.31}, {"goes_wrong": {"as_said": refused(429)}}])
def test_what_is_not_surely_wrong_as_it_was_said_is_written_down_and_nothing_is_said(run, wrong):
    scene = run(one_remark(HID_KN, BINA), sarvam=Sarvam(english=IN_ENGLISH, **wrong))
    assert scene.said == [(BINA, "remark", HID)] and scene.kinds == ["hears", "heard"]


def test_in_a_language_in_which_svaram_speaks_only_when_asked_nobody_is_put_right(run):
    async def walk(scene):
        scene.opens(ANNA), scene.opens(BINA)
        await scene.says(BINA, HID_KN)
        await asyncio.sleep(20)
        assert scene.said == [(BINA, "remark", HID)] and scene.sarvam.asked_to_check == [] and not scene.of("thinking")
        scene.presses(BINA, "ask")
        await scene.says(BINA, "ಕೀಲಿ ಎಲ್ಲಿದೆ?")
        await asyncio.sleep(15)
        assert scene.of("says")[-1].text == THE_ANSWER_KN, "whoever asks is answered as ever"
        await scene.says(ANNA, HID)
        await asyncio.sleep(20)
        assert [message.text for message in scene.of("says")[-2:]] == [THE_FACT, THE_FACT_KN], "in English Svaram speaks up"

    run(walk, sarvam=Sarvam(english=IN_ENGLISH), silent_in=("kn",))


def test_every_message_carries_the_number_of_its_talk(run):
    """The number that the server's state shows to the pages: what comes late from an older talk can be told apart."""
    async def walk(scene):
        scene.opens(ANNA), scene.opens(BINA)
        await scene.says(ANNA, HID)
        await asyncio.sleep(20)
        await asks()(scene)
        scene.lead.came(CHITRA)
        await asyncio.sleep(61)
        scene.presses(CHITRA, "ask")
        await asyncio.sleep(11)

    scene = run(walk)
    assert {"hears", "asked", "heard", "thinking", "says", "spoken", "quiet", "nothing"} <= set(scene.kinds)
    shown = scene.db.execute("SELECT number FROM discussions WHERE id = ?", (scene.discussion,)).fetchone()[0]
    assert {message.discussion for message in scene.told} == {shown} and shown != scene.discussion


def test_one_word_alone_is_written_down_but_not_checked(run):
    scene = run(one_remark("Yes."))
    assert scene.said == [(ANNA, "remark", "Yes.")] and scene.sarvam.asked_to_check == []


def test_what_is_said_with_short_pauses_is_one_remark(run):
    async def walk(scene):
        scene.opens(ANNA)
        await scene.says(ANNA, "I liked")
        await asyncio.sleep(1.4)
        await scene.says(ANNA, "the well.")
        await asyncio.sleep(1.6)
        await scene.says(ANNA, "I liked the mat.")
        await asyncio.sleep(3)

    scene = run(walk, sarvam=Sarvam(of=FRIENDLY))
    assert [english for _, _, english in scene.said] == ["I liked the well.", "I liked the mat."]


def test_what_two_people_say_is_written_down_in_order_although_one_must_be_put_into_english(run):
    async def walk(scene):
        scene.opens(ANNA), scene.opens(BINA)
        await scene.says(BINA, "ಬಾವಿ ಇಷ್ಟ.")
        await asyncio.sleep(0.1)
        await scene.says(ANNA, LIKED, seconds=0.3)
        await asyncio.sleep(6)

    scene = run(walk, sarvam=Sarvam(of=FRIENDLY | {"I like the": HARMLESS}, english={"ಬಾವಿ ಇಷ್ಟ.": "I like the well."}, goes_wrong={"english": 2.0}))
    assert scene.said == [(BINA, "remark", "I like the well."), (ANNA, "remark", LIKED)]


def test_what_does_not_come_into_english_holds_nobody_up_for_long(run):
    async def walk(scene):
        scene.opens(ANNA), scene.opens(BINA)
        await scene.says(BINA, "ಬಾವಿ ಇಷ್ಟ.")  # complete at 2.5
        await scene.says(ANNA, LIKED)
        await asyncio.sleep(5.6)  # until 7.6
        assert scene.said == [(ANNA, "remark", LIKED)]

    run(walk, sarvam=Sarvam(of=FRIENDLY, goes_wrong={"english": 30.0}))


def test_the_same_mistake_twice_in_one_second_is_put_right_once(run):
    async def walk(scene):
        scene.opens(ANNA), scene.opens(CHITRA)
        await asyncio.gather(scene.says(ANNA, HID), scene.says(CHITRA, "He hid the key down the well.", seconds=1.3))
        await asyncio.sleep(25)

    scene = run(walk, sarvam=Sarvam(before=0.9), people=(ANNA, CHITRA))
    assert len([one for one in scene.said if one[1] == "fact"]) == 1
    first, second = scene.sarvam.asked("read")
    assert "before_0" not in first["questions"] and HID in second["questions"]["before_0"]["instructions"]


def test_two_remarks_are_never_decided_at_the_same_moment(run):
    async def walk(scene):
        scene.opens(ANNA), scene.opens(CHITRA)
        await asyncio.gather(scene.says(ANNA, HID), scene.says(CHITRA, "The key was gold."))
        await asyncio.sleep(2.4)  # both are complete; the first is being decided
        assert len(scene.sarvam.asked("read")) == 1
        await asyncio.sleep(25)
        assert len(scene.sarvam.asked("read")) == 2

    run(walk, sarvam=Sarvam(goes_wrong={"read": 2.0}), people=(ANNA, CHITRA))


def test_svaram_waits_until_nobody_has_spoken_for_a_second(run):
    async def walk(scene):
        scene.opens(ANNA), scene.opens(CHITRA)
        await scene.says(ANNA, HID)
        await asyncio.sleep(1.4)
        await scene.says(CHITRA, LIKED, seconds=5.0)  # until 7.4
        await asyncio.sleep(20)

    scene = run(walk, sarvam=Sarvam(of=FRIENDLY), people=(ANNA, CHITRA))
    assert scene.of("says")[0].at == pytest.approx(8.4, abs=0.15)


def test_somebody_talks_for_21_seconds_after_a_remark_and_nothing_is_said(run):
    async def walk(scene):
        scene.opens(ANNA), scene.opens(CHITRA)
        await scene.says(ANNA, HID)
        await scene.says(CHITRA, LIKED, seconds=21.0)
        await asyncio.sleep(20)

    scene = run(walk, sarvam=Sarvam(of=FRIENDLY), people=(ANNA, CHITRA))
    assert not scene.of("says") and scene.loudspeaker.text == ""
    assert [kind for _, kind, _ in scene.said] == ["remark", "remark"]
    assert scene.kinds[scene.kinds.index("thinking") :].count("spoken") == 1  # the pages do not go on showing that it thinks


def test_anybodys_word_stops_the_voice_and_the_words_stay(run):
    async def walk(scene):
        scene.opens(ANNA), scene.opens(CHITRA)
        await scene.says(ANNA, HID)
        while not scene.of("says"):
            await asyncio.sleep(0.05)
        await scene.says(CHITRA, "Oh, wait.", seconds=0.6)
        await asyncio.sleep(10)

    scene = run(walk, sarvam=Sarvam(of={"Oh, wait": HARMLESS}), people=(ANNA, CHITRA))
    assert len(scene.loudspeaker.text.split()) < 4 and scene.kinds[-2:] == ["heard", "spoken"]
    assert scene.of("spoken")[0].at == scene.of("heard")[1].at


def test_svarams_words_that_come_back_through_two_microphones_are_nobodys_remark(run):
    async def walk(scene):
        scene.opens(ANNA), scene.opens(CHITRA)
        await scene.says(ANNA, HID)
        while not scene.of("says"):
            await asyncio.sleep(0.05)
        await asyncio.gather(scene.says(ANNA, "book has it as under the mat"), scene.says(CHITRA, "the book has it as under the", seconds=1.3))
        await asyncio.sleep(10)

    scene = run(walk, people=(ANNA, CHITRA))
    assert [kind for _, kind, _ in scene.said] == ["remark", "fact"] and scene.loudspeaker.text == THE_FACT
    assert len(scene.of("heard")) == 1


def test_they_are_nobodys_also_when_the_other_ear_writes_them_in_its_own_letters(run):
    async def walk(scene):
        scene.opens(ANNA), scene.opens(BINA)
        await scene.says(ANNA, HID)
        while not scene.of("says"):
            await asyncio.sleep(0.05)
        await scene.says(BINA, "ದಿ ಬುಕ್ ಹ್ಯಾಸ್ ಇಟ್ ಆಸ್ ಅಂಡರ್ ದ ಮ್ಯಾಟ್")
        await asyncio.sleep(10)

    scene = run(walk)
    assert [kind for _, kind, _ in scene.said] == ["remark", "fact"] and scene.loudspeaker.text == THE_FACT


# A question.


def asks(text="Where is the key?", person=ANNA, then=20.0):
    async def walk(scene):
        scene.opens(person)
        scene.presses(person, "ask")
        await asyncio.sleep(0.3)
        await scene.says(person, text)
        await asyncio.sleep(then)

    return walk


def test_a_question_is_answered_to_everybody_and_not_checked_as_a_remark(run):
    scene = run(asks())
    english, kannada = scene.of("says")
    assert (english.to, english.kind, english.text) == ([ANNA], "answer", THE_ANSWER)
    assert (kannada.to, kannada.kind, kannada.text) == ([BINA], "answer", THE_ANSWER_KN)
    assert not hasattr(english, "line") and scene.loudspeaker.text == THE_ANSWER
    assert not scene.sarvam.asked("read")
    assert scene.said == [(ANNA, "question", "Where is the key?"), (None, "answer", THE_ANSWER)]
    assert scene.kinds == ["hears", "asked", "heard", "thinking", "asked", "says", "says", "spoken"]
    assert [message.person for message in scene.of("asked")] == [ANNA, None]


def test_a_question_ends_after_one_and_a_half_quiet_seconds(run):
    assert run(asks()).of("thinking")[0].at == pytest.approx(0.3 + 1 + 1.5)


def test_done_ends_a_question_as_soon_as_the_ear_has_written_it(run):
    async def walk(scene):
        scene.opens(ANNA)
        scene.presses(ANNA, "ask")
        ear = scene.ears[ANNA][0]
        ear.when_flushed = lambda: asyncio.get_running_loop().call_later(0.16, ear.hearer.words, "Where is it?")
        ear.hearer.speech_began()
        await asyncio.sleep(1)
        scene.presses(ANNA, "done")
        await asyncio.sleep(1)

    scene = run(walk)
    assert scene.ears[ANNA][0].flushed == 1 and scene.of("thinking")[0].at == pytest.approx(1.16)


def test_what_was_said_before_ask_stays_a_remark(run):
    async def walk(scene):
        scene.opens(ANNA)
        await scene.says(ANNA, LIKED)
        await asyncio.sleep(0.5)
        scene.presses(ANNA, "ask")
        await scene.says(ANNA, "Where is it?")
        await asyncio.sleep(5)

    scene = run(walk, sarvam=Sarvam(of=FRIENDLY))
    assert scene.said[:2] == [(ANNA, "remark", LIKED), (ANNA, "question", "Where is it?")]


def test_ask_may_come_before_the_microphone(run):
    async def walk(scene):
        scene.presses(ANNA, "ask")
        await asyncio.sleep(0.5)
        scene.opens(ANNA)
        await scene.says(ANNA, "Where is it?")
        await asyncio.sleep(5)

    scene = run(walk)
    assert scene.of("asked")[0].at == 0 and scene.said[0] == (ANNA, "question", "Where is it?")


def test_ask_without_a_microphone_comes_to_an_end(run):
    async def walk(scene):
        scene.presses(ANNA, "ask")
        await asyncio.sleep(30)

    scene = run(walk)
    assert scene.kinds == ["asked", "asked", "nothing"] and scene.of("nothing")[0].to == [ANNA]


def test_a_question_without_a_word_is_nothing(run):
    async def walk(scene):
        scene.opens(ANNA)
        scene.presses(ANNA, "ask")
        await asyncio.sleep(1)
        scene.presses(ANNA, "done")
        await asyncio.sleep(3)

    scene = run(walk)
    assert scene.kinds == ["hears", "asked", "asked", "nothing"] and scene.of("nothing")[0].to == [ANNA] and scene.said == []


def test_a_question_that_waits_comes_before_the_fact_that_waits(run):
    """Somebody asks while a fact is ready to be said: she is not interrupted, and her answer comes first."""
    async def walk(scene):
        scene.opens(ANNA), scene.opens(CHITRA)
        await scene.says(ANNA, HID)
        await asyncio.sleep(1.4)
        scene.presses(CHITRA, "ask")
        await asyncio.sleep(3)  # she thinks about how to put it
        await scene.says(CHITRA, "Where is it?")
        await asyncio.sleep(15)

    scene = run(walk, people=(ANNA, CHITRA))
    assert [kind for _, kind, _ in scene.said] == ["remark", "question", "answer", "fact"]


def test_a_fact_that_is_dropped_does_not_end_the_thinking_about_a_question(run):
    async def walk(scene):
        scene.opens(ANNA), scene.opens(CHITRA)
        await scene.says(ANNA, HID)
        await asyncio.sleep(16)
        scene.presses(CHITRA, "ask")
        await scene.says(CHITRA, "Where is it?", seconds=2.0)
        await asyncio.sleep(15)

    talked = Sarvam(goes_wrong={"answer": 6.0, "fact": 15.0})
    scene = run(walk, sarvam=talked, people=(ANNA, CHITRA))
    assert [kind for _, kind, _ in scene.said] == ["remark", "question", "answer"]
    assert [message.q is None for message in scene.of("spoken")] == [False]


@pytest.mark.parametrize("scores, kind, english", [
    ({"about": "private"}, "private", "What someone asks me alone stays between them and me."),
    ({"told": 0.1}, "not_told", "The book hasn’t told us that yet."),
])
def test_the_apps_own_sentence_is_kept_as_one(run, scores, kind, english):
    scene = run(asks(), sarvam=Sarvam(**scores))
    assert scene.of("says")[0].kind == kind and scene.said[1] == (None, "fixed", english)


def test_the_talk_so_far_is_given_without_the_question_itself(run):
    async def walk(scene):
        scene.opens(ANNA), scene.opens(BINA)
        await scene.says(BINA, "ಬಾವಿ ಇಷ್ಟ.")
        await scene.says(ANNA, LIKED)
        await asyncio.sleep(1.6)
        await asks("What did Bina say?", then=5)(scene)

    scene = run(walk, sarvam=Sarvam(of=FRIENDLY | {"I like the": HARMLESS}, english={"ಬಾವಿ ಇಷ್ಟ.": "I like the well."}))
    asked = scene.sarvam.asked("answer")[0]["messages"][0]["content"]
    assert asked.endswith(f"Bina: I like the well.\nAnna: {LIKED}\n")


def test_a_question_that_cannot_be_put_into_english_fails_for_who_asked_only(run):
    scene = run(asks("ಎಲ್ಲಿದೆ?", BINA), sarvam=Sarvam(goes_wrong={"english": refused(500)}))
    assert [message.to for message in scene.of("failed")] == [[BINA]] and scene.said == [] and not scene.of("says")
    assert scene.of("asked")[-1].person is None


def test_an_answer_whose_voice_fails_is_shown_all_the_same(run):
    scene = run(asks(), synthesis=Synthesis(fails=True))
    assert scene.of("says")[0].text == THE_ANSWER and scene.kinds[-1] == "spoken"


# Microphones, ears, people.


def test_an_ear_is_open_only_while_its_microphone_is(run):
    async def walk(scene):
        assert scene.ears == {}
        scene.opens(ANNA), scene.opens(BINA)
        await asyncio.sleep(1)
        scene.closes(ANNA)
        await asyncio.sleep(0.1)
        assert [scene.ears[person][0].open for person in (ANNA, BINA)] == [False, True]

    scene = run(walk)
    assert [message.people for message in scene.of("hears")] == [[ANNA], [ANNA, BINA], [BINA]]


def test_a_remark_that_is_complete_as_the_microphone_closes_is_not_lost(run):
    async def walk(scene):
        scene.opens(ANNA)
        await scene.says(ANNA, LIKED)
        scene.closes(ANNA)
        await asyncio.sleep(3)

    assert run(walk, sarvam=Sarvam(of=FRIENDLY)).said == [(ANNA, "remark", LIKED)]


def test_half_a_question_is_let_go_with_the_microphone(run):
    async def walk(scene):
        scene.opens(ANNA)
        scene.presses(ANNA, "ask")
        await scene.says(ANNA, "Where is")
        scene.closes(ANNA)
        await asyncio.sleep(5)

    scene = run(walk)
    assert scene.said == [] and scene.of("asked")[-1].person is None and not scene.of("thinking")


def test_sixty_quiet_seconds_close_the_ear(run):
    async def walk(scene):
        scene.opens(ANNA), scene.opens(BINA)
        await asyncio.sleep(30)
        await scene.says(BINA, "ಬಾವಿ ಇಷ್ಟ.")
        await asyncio.sleep(31)
        assert [scene.ears[person][0].open for person in (ANNA, BINA)] == [False, True]

    scene = run(walk, sarvam=Sarvam(**HARMLESS))
    assert [(message.at, message.to) for message in scene.of("quiet")] == [(60.0, [ANNA])]
    assert scene.of("hears")[-1].people == [BINA]


def test_who_listens_to_svaram_is_not_quiet_meanwhile(run):
    async def walk(scene):
        scene.opens(ANNA), scene.opens(CHITRA)
        await asyncio.sleep(55)
        await scene.says(ANNA, HID)
        await asyncio.sleep(10)
        assert scene.of("says") and scene.ears[CHITRA][0].open

    run(walk, people=(ANNA, CHITRA))


def test_that_words_were_heard_is_written_at_most_every_few_seconds(run, monkeypatch):
    clock = {"now": 5000.0}
    monkeypatch.setattr("worker.discussion.record.time", lambda: clock["now"])
    seen = []

    async def walk(scene):
        scene.opens(ANNA)
        for clock["now"] in (5000.0, 5001.0, 5002.9, 5003.0):
            await scene.says(ANNA, LIKED)
            seen.append(scene.db.execute("SELECT heard_at FROM discussions").fetchone()[0])

    scene = run(walk, sarvam=Sarvam(of=FRIENDLY))
    assert seen == [5000.0, 5000.0, 5000.0, 5003.0] and len(scene.of("heard")) == 4


def test_whoever_comes_in_is_sent_what_was_told_last(run):
    async def walk(scene):
        await one_remark()(scene)
        scene.presses(ANNA, "ask")
        scene.told.clear()
        scene.lead.came(CHITRA)

    scene = run(walk)
    assert [(message.t, message.to) for message in scene.told] == [(t, [CHITRA]) for t in ("hears", "asked", "says", "spoken")]
    assert (scene.told[0].people, scene.told[1].person, scene.told[2].text) == ([ANNA], ANNA, THE_FACT)


def test_an_ear_that_is_lost_can_be_asked_for_again(run):
    async def walk(scene):
        scene.opens(ANNA)
        scene.presses(ANNA, "ask")
        scene.ears[ANNA][0].hearer.ear_lost()
        await asyncio.sleep(1)
        assert scene.kinds[-2:] == ["asked", "failed"] and scene.of("hears")[-1].people == []
        scene.presses(ANNA, "ask")
        scene.ears[ANNA][1].hearer.ear_open()
        await scene.says(ANNA, "Where is it?")
        await asyncio.sleep(5)

    assert run(walk).said[0] == (ANNA, "question", "Where is it?")


@pytest.mark.parametrize("button", ["done", "again", 7, None])
def test_a_message_that_makes_no_sense_changes_nothing(run, button):
    async def walk(scene):
        scene.opens(ANNA)
        scene.presses(ANNA, button)
        for data in (b"", b"[]", b"{", b"3", b'{"t": ["ask"]}'):
            scene.lead.page_says(ANNA, data)
        await asyncio.sleep(3)

    assert run(walk).kinds == ["hears"]


# The money.


def test_at_the_limit_everybody_is_told_once_and_nothing_is_heard_any_more(run, tmp_path):
    purse = purse_in(tmp_path, limit=0.0)

    async def walk(scene):
        scene.opens(ANNA), scene.opens(BINA)
        await scene.says(ANNA, HID)
        await asyncio.sleep(5)
        assert not scene.ears[ANNA][0].open and not scene.ears[BINA][0].open
        scene.closes(BINA)
        scene.opens(BINA)
        assert scene.microphones[BINA] is None
        scene.presses(ANNA, "ask")
        scene.lead.came(CHITRA)
        await asyncio.sleep(5)

    scene = run(walk, purse=purse)
    assert [message.to for message in scene.of("cannot")] == [None, [CHITRA]] and not scene.of("says")
    assert scene.of("asked") == [] or scene.of("asked")[-1].person is None


def test_an_ear_that_the_limit_closes_is_the_limit(run, tmp_path):
    async def walk(scene):
        scene.opens(ANNA)
        scene.ears[ANNA][0].hearer.ear_lost()
        await asyncio.sleep(1)

    assert len(run(walk, purse=purse_in(tmp_path, limit=0.0)).of("cannot")) == 1


def test_closing_ends_everything(run):
    async def walk(scene):
        scene.opens(ANNA), scene.opens(BINA)
        await scene.says(ANNA, HID)
        while not scene.of("says"):
            await asyncio.sleep(0.05)
        await scene.lead.close()
        spoken = len(scene.loudspeaker.played)
        await asyncio.sleep(10)
        assert not any(ear.open for ears in scene.ears.values() for ear in ears) and len(scene.loudspeaker.played) == spoken

    run(walk)
