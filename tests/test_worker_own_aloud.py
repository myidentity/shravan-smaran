"""A card of what somebody asked, read aloud: its front is the question, its back the answer and the book's sentence. As "Hear it" does it: made at the
press, kept for an hour, paid as theirs."""

import asyncio
import json

import pytest

from book.ledger import Ledger
from book.prices import speech_cost
from server.settings import club_room
from tests.made_night import LINES
from tests.server_cards import again, asked
from tests.test_worker_said import Synthesis, heard
from tests.test_worker_written import NOW, Desk, spent_by
from tests.worker_stand_ins import ANNA, BINA, LINK, play
from worker.asking import OutOfMoney
from worker.voice import VoiceFailed

WORD, WHERE = "a-long-random-word-of-a-card", "Where is the key?"


@pytest.fixture
def run(tmp_path, made_night):
    def run(walk, synthesis=None, **with_it):
        desk = Desk(tmp_path, made_night, synthesize=synthesis or Synthesis(), **with_it)
        desk.synthesis = desk.answers._synthesis

        async def whole():
            await walk(desk, desk.answers)
            await desk.answers.close()

        play(whole())
        return desk

    return run


def a_card(desk, person=ANNA, question=WHERE, word=WORD, **about):
    number = asked(desk.db, person, question, NOW, **about)
    again(desk.db, number, card_word=word)
    return number


async def said(answers, side, word=WORD):
    await heard(await answers.sound(f"{word}/{side}"))


def test_the_front_is_the_question_and_the_back_the_answer_with_the_books_sentence_in_her_language(run):
    async def walk(desk, answers):
        a_card(desk, BINA, "ಅದು ಎಲ್ಲಿದೆ?", answer="ಚಾಪೆಯ ಕೆಳಗೆ.")
        await said(answers, "front")
        await said(answers, "back")

    assert run(walk).synthesis.asked == [("ಅದು ಎಲ್ಲಿದೆ?", "kn"), (f"ಚಾಪೆಯ ಕೆಳಗೆ. {LINES['kn'][5]}", "kn")]


@pytest.mark.parametrize(
    ("about", "back"),
    [
        ({"kind": "line", "answer": ""}, LINES["en"][5]),
        ({"line": None}, "Under the mat."),
    ],
)
def test_the_back_says_only_what_stands_there(run, about, back):
    async def walk(desk, answers):
        a_card(desk, **about)
        await said(answers, "back")

    assert run(walk).synthesis.asked == [(back, "en")]


def test_of_an_answer_that_was_given_aloud_the_one_is_said_that_was_proved_since(run):
    async def walk(desk, answers):
        again(desk.db, a_card(desk, way="ear", answer="Not proved."), again="answer", again_text="Proved.", again_line=6)
        await said(answers, "back")

    assert run(walk).synthesis.asked == [(f"Proved. {LINES['en'][6]}", "en")]


def test_each_side_is_made_once_and_kept_for_one_hour(run, tmp_path):
    async def walk(desk, answers):
        a_card(desk)
        before = Ledger(tmp_path / "ledger.jsonl").spent()
        await asyncio.gather(said(answers, "front"), said(answers, "front"), said(answers, "back"))
        await said(answers, "front")
        paid = speech_cost(len(WHERE)) + speech_cost(len(f"Under the mat. {LINES['en'][5]}"))
        assert Ledger(tmp_path / "ledger.jsonl").spent() - before == pytest.approx(paid) and len(desk.synthesis.asked) == 2
        await asyncio.sleep(3500)
        await said(answers, "front")
        assert len(desk.synthesis.asked) == 2
        await asyncio.sleep(100)
        await said(answers, "front")
        assert len(desk.synthesis.asked) == 3

    run(walk)


def test_it_is_paid_as_hers_whose_card_it_is_and_in_a_club_by_the_club(run, tmp_path):
    async def walk(desk, answers):
        a_card(desk, BINA)
        desk.db.execute("INSERT INTO seen (person, at, mark) VALUES (?, 0, 'mark-7')", (BINA,))
        await said(answers, "front")
        desk.db.execute("UPDATE clubs SET alone = 0")
        await said(answers, "back")

    run(walk)
    hers, clubs = ([json.loads(row) for row in (tmp_path / "ledger.jsonl").read_text().splitlines()])[1::2]
    assert hers["product"] == "bulbul:v4-flash" and hers["whose"].endswith(f"-own-{BINA}") and (hers["mark"], hers["club"]) == ("mark-7", None)
    assert clubs["club"] == club_room(LINK)


def test_used_up_nothing_is_said(run, tmp_path):
    async def walk(desk, answers):
        a_card(desk)
        for person in range(10, 16):
            spent_by(tmp_path, person, 5.0, mark=f"mark-{person}")
        for side in ("front", "back"):
            with pytest.raises(OutOfMoney):
                await said(answers, side)

    assert run(walk).synthesis.asked == []


@pytest.mark.parametrize("path", [f"{WORD}/side", f"{WORD}/", WORD, f"{WORD}/front/back", "another-word/front", "/front", "' OR 1=1 --/front"])
def test_whatever_is_no_side_of_a_card_has_no_sound(run, path):
    async def walk(desk, answers):
        a_card(desk)
        assert await answers.sound(path) is None

    assert run(walk).synthesis.asked == []


def test_a_voice_that_breaks_off_is_no_whole_one_and_is_made_anew_at_the_next_press(run):
    async def walk(desk, answers):
        a_card(desk)
        for _ in range(2):
            with pytest.raises(VoiceFailed):
                await said(answers, "front")

    assert len(run(walk, Synthesis(breaks_after=2)).synthesis.asked) == 2
