"""A question to Svaram that is typed in a talk: no microphone has to be there, and from then on it goes the way of a spoken one."""

import asyncio
import logging

import pytest

from tests.stand_in import refused
from tests.test_worker_discussion_lead import THE_ANSWER, THE_ANSWER_KN
from tests.worker_discussion_sarvam import HID, Sarvam
from tests.worker_discussion_scene import run  # noqa: F401 (a fixture)
from tests.worker_evening_scene import evening  # noqa: F401 (a fixture)
from tests.worker_stand_ins import ANNA, BINA, CHITRA, purse_in

WHERE, WHERE_KN = "Where is the key?", "ಕೀಲಿ ಎಲ್ಲಿದೆ?"


def types(text=WHERE, person=ANNA, then=20.0):
    async def walk(scene):
        scene.types(person, text)
        await asyncio.sleep(then)

    return walk


def test_without_a_microphone_it_is_answered_to_everybody_as_a_spoken_one_is(run):  # noqa: F811
    scene = run(types())
    assert scene.ears == {} and scene.microphones == {}
    assert scene.said == [(ANNA, "question", WHERE), (None, "answer", THE_ANSWER)]
    english, kannada = scene.of("says")
    assert (english.to, english.text, kannada.to, kannada.text) == ([ANNA], THE_ANSWER, [BINA], THE_ANSWER_KN)
    assert scene.loudspeaker.text == THE_ANSWER, "and it is said aloud"
    assert scene.kinds == ["taken", "asked", "thinking", "asked", "says", "says", "spoken"]
    assert [one.person for one in scene.of("asked")] == [ANNA, None], "the others see who asks"
    assert (scene.of("taken")[0].to, scene.of("taken")[0].q) == ([ANNA], 71)


def test_it_goes_through_the_check_and_what_the_check_stops_is_not_said(run):  # noqa: F811
    scene = run(types(), sarvam=Sarvam(told=0.1))
    (asked,) = scene.sarvam.asked("question")
    assert WHERE in repr(asked["questions"]) and scene.of("says")[0].kind == "not_told"


def test_nobody_is_told_a_word_of_it_and_none_stands_in_a_log(run, caplog):  # noqa: F811
    caplog.set_level(logging.DEBUG)
    scene = run(types("Where is the quonkwick?"), sarvam=Sarvam(goes_wrong={"answer": ValueError("quonkwick")}))
    assert "quonkwick" in scene.sarvam.everything_asked
    assert "quonkwick" not in repr([{name: what for name, what in vars(one).items() if name != "stored"} for one in scene.told])
    assert "quonkwick" not in caplog.text


# Whose language


@pytest.mark.parametrize("person", [ANNA, BINA])
def test_its_letters_say_what_it_is_put_into_english_from_and_the_answer_is_in_the_language_of_the_page(run, person):  # noqa: F811
    scene = run(types(WHERE_KN, person), sarvam=Sarvam(english={WHERE_KN: WHERE}))
    (asked,) = scene.sarvam.asked("english")
    assert "in Kannada" in asked["messages"][0]["content"]
    assert scene.said[0] == (person, "question", WHERE)
    assert scene.loudspeaker.text == {ANNA: THE_ANSWER, BINA: THE_ANSWER_KN}[person]


def test_english_on_an_english_page_is_put_into_nothing(run):  # noqa: F811
    assert run(types()).sarvam.asked("english") == []


# How much, and how many


@pytest.mark.parametrize("text", ["w" * 301, "  \n ", "", 7, None, ["Where?"]])
def test_what_is_empty_or_longer_than_300_letters_reaches_no_model_and_is_not_taken(run, text):  # noqa: F811
    scene = run(types(text))
    assert scene.told == [] and scene.said == [] and scene.sarvam.names() == []


def test_three_hundred_letters_are_taken(run):  # noqa: F811
    question = f"{'Where ' * 49}is it?"
    assert len(question) == 300
    assert run(types(question)).said[0] == (ANNA, "question", question)


@pytest.mark.parametrize("q", [None, "71", 7.1, True])
def test_without_a_number_it_is_not_understood_and_is_no_spoken_one_either(run, q):  # noqa: F811
    async def walk(scene):
        scene.types(ANNA, WHERE, q)
        await asyncio.sleep(20)

    assert run(walk).told == []


def test_one_at_a_time_from_each_person(run):  # noqa: F811
    async def walk(scene):
        scene.types(ANNA, WHERE, 71)
        scene.types(ANNA, "Who hid it?", 72)
        scene.types(CHITRA, "Why?", 73)
        await asyncio.sleep(1)
        scene.types(ANNA, "Who hid it?", 74)
        await asyncio.sleep(20)

    scene = run(walk, sarvam=Sarvam(goes_wrong={"answer": 3.0}), people=(ANNA, CHITRA))
    assert [one.q for one in scene.of("taken")] == [71, 73]
    assert [english for _, kind, english in scene.said if kind == "question"] == [WHERE, "Why?"]


def test_the_next_one_is_taken_as_soon_as_the_first_is_answered_and_stops_the_voice(run):  # noqa: F811
    async def walk(scene):
        scene.types(ANNA, WHERE, 71)
        while not scene.of("says"):
            await asyncio.sleep(0.05)
        scene.types(ANNA, "Who hid it?", 72)
        await asyncio.sleep(20)

    scene = run(walk)
    assert [one.q for one in scene.of("taken")] == [71, 72] and len([one for one in scene.said if one[1] == "answer"]) == 2
    assert scene.of("spoken")[0].at == pytest.approx(scene.of("taken")[1].at, abs=0.05)


@pytest.mark.parametrize("goes_wrong", [{"answer": refused(500), "question": refused(500)}, {"english": refused(500)}])
def test_after_one_that_failed_another_is_taken(run, goes_wrong):  # noqa: F811
    async def walk(scene):
        scene.types(BINA, WHERE_KN, 71)
        await asyncio.sleep(15)
        scene.types(BINA, WHERE_KN, 72)
        await asyncio.sleep(15)

    scene = run(walk, sarvam=Sarvam(goes_wrong=goes_wrong))
    assert [one.q for one in scene.of("taken")] == [71, 72]


def test_who_pressed_for_the_microphone_first_and_then_types_is_told_of_no_silence(run):  # noqa: F811
    async def walk(scene):
        scene.presses(ANNA, "ask")
        await asyncio.sleep(2)
        scene.types(ANNA, WHERE)
        await asyncio.sleep(20)

    scene = run(walk)
    assert not scene.of("nothing") and [kind for _, kind, _ in scene.said] == ["question", "answer"]
    assert [one.person for one in scene.of("asked")] == [ANNA, None]


# The money


def test_it_is_paid_from_the_purse_of_the_talk_and_that_purse_stops_it(run, tmp_path):  # noqa: F811
    scene = run(types(), purse=purse_in(tmp_path, limit=0.000001))
    assert scene.of("says") == [] and scene.kinds[-1] == "cannot" and scene.loudspeaker.text == ""


def test_after_the_money_has_ended_none_is_taken(run, tmp_path):  # noqa: F811
    async def walk(scene):
        scene.types(ANNA, WHERE, 71)
        await asyncio.sleep(10)
        assert scene.kinds[-1] == "cannot"
        scene.types(BINA, WHERE, 72)
        await asyncio.sleep(10)

    scene = run(walk, purse=purse_in(tmp_path, limit=0.000001))
    assert [one.q for one in scene.of("taken")] == [71] and not scene.sarvam.asked("english")


def test_it_is_a_sign_of_life_for_the_server(run):  # noqa: F811
    scene = run(types(then=0.1))
    assert scene.db.execute("SELECT heard_at FROM discussions").fetchone()[0] is not None


# At the open evening


def types_there(scene, on):
    scene.played.page_says(scene.visitor, b'{"t": "types", "on": %s}' % (b"true" if on else b"false"))


def test_while_she_types_the_three_are_silent_and_what_was_stopped_is_said_anew(evening):  # noqa: F811
    async def walk(scene):
        scene.comes()
        while not scene.turns:
            await asyncio.sleep(0.05)
        types_there(scene, True)
        await asyncio.sleep(20)
        types_there(scene, True)
        await asyncio.sleep(29)
        assert scene.turns == [1]
        types_there(scene, False)
        await asyncio.sleep(1)
        assert scene.turns == [1, 1]

    evening(walk)


def test_a_page_that_says_no_more_that_she_types_does_not_silence_them_for_ever(evening):  # noqa: F811
    async def walk(scene):
        scene.comes()
        types_there(scene, True)
        await asyncio.sleep(31)
        assert scene.turns[0] == 1

    evening(walk)


def test_her_typed_question_stops_the_one_who_speaks_and_is_answered_first(evening):  # noqa: F811
    async def walk(scene):
        scene.comes()
        while not scene.turns:
            await asyncio.sleep(0.05)
        scene.played.page_says(scene.visitor, b'{"t": "ask", "q": 5, "text": "Where is the key?"}')
        await asyncio.sleep(20)

    scene = evening(walk)
    kinds = [kind for _, kind, _ in scene.said]
    assert kinds[:2] == ["question", "answer"] and scene.turns[:2] == [1, 1] and HID in repr(scene.said)
