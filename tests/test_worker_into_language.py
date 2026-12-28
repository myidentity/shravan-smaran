"""Whoever does not read English: the answer in writing is written and proved in English, and only what is proved is put into her language."""

from types import SimpleNamespace

import pytest

from tests.made_night import LINES
from tests.stand_in import refused, written
from tests.worker_stand_ins import ANNA, BINA, Sarvam, club_in, looks, notebook_of, play, press, proof, purse_in, same, stands_on
from worker.in_writing import answer_in_writing
from worker.judge import Judge

ENGLISH = "Shyam hid it under the mat."
KANNADA = "ಶ್ಯಾಮ್ ಅದನ್ನು ಚಾಪೆಯ ಕೆಳಗೆ ಬಚ್ಚಿಟ್ಟ."
HELD = "ಕಥೆ ಇನ್ನೂ ಅಲ್ಲಿಗೆ ಬಂದಿಲ್ಲ. ಮುಂದೆ ಕೇಳುತ್ತಾ ಒಟ್ಟಿಗೆ ತಿಳಿಯೋಣವೇ?"


@pytest.fixture
def ask(tmp_path, made_night):
    """Ask one question in writing; gives what the page is told of it."""
    db = club_in(tmp_path)

    def one(sarvam, person=BINA, way="eye", only_the_book_in=()):
        notebook = notebook_of(db, person)
        judge = Judge(sarvam, purse_in(tmp_path), made_night, notebook, only_the_book_in)
        pressed = notebook.ask(press(db, person, way=way))

        async def walk():
            question = notebook.write_question(pressed, "ಅದು ಎಲ್ಲಿದೆ?")
            return SimpleNamespace(**await answer_in_writing(judge, made_night, notebook, pressed, question, "ಅದು ಎಲ್ಲಿದೆ?"))

        return play(walk())

    return one


def sarvam(*writings, checks=()):
    return Sarvam(checks=[looks(), proof(), *checks], writings=[written(one) for one in writings])


def test_it_is_written_and_proved_in_english_and_then_put_into_her_language(ask):
    model = sarvam(ENGLISH, KANNADA, checks=[same(0.9), stands_on({5: 0.9})])
    told = ask(model)
    assert (told.kind, told.text, told.book) == ("answer", KANNADA, LINES["kn"][5])
    first, second = (request["messages"][0]["content"] for request in model.asked_to_write)
    given = model.asked_to_write[1]["messages"]
    assert "Answer in English" in first and LINES["en"][5] in first and LINES["kn"][5] not in first
    assert ENGLISH in repr(model.asked_to_check[1]), "the English is what is proved"
    assert "from English into Kannada" in second and "These are written so: Shyam = ಶ್ಯಾಮ್." in second
    assert given[-1] == {"role": "user", "content": ENGLISH} and [one["role"] for one in given[1:3]] == ["user", "assistant"]
    assert ENGLISH in repr(model.asked_to_check[2]) and KANNADA in repr(model.asked_to_check[2])
    assert ENGLISH in repr(model.asked_to_check[3]), "and the English is what the line is looked for with"


def test_what_the_proof_takes_away_is_not_put_into_her_language(ask):
    model = sarvam(f"{ENGLISH} He was angry with her.", KANNADA, checks=[])
    model.checks[1:] = [proof(tells=0.2), proof(), same(0.9), stands_on({5: 0.9})]
    assert ask(model).text == KANNADA
    assert "angry" not in model.asked_to_write[1]["messages"][0]["content"]


@pytest.mark.parametrize(
    "wrong, says_the_same",
    [
        (KANNADA, 0.2),  # somebody else does it now
        ("ಅವನು ಅದನ್ನು ಚಾಪೆಯ ಕೆಳಗೆ ಬಚ್ಚಿಟ್ಟ.", 0.9),  # his name is gone
        ("ಶ್ಯಾಮ್ ಮತ್ತು ಯಶೋದಾ ಅದನ್ನು ಬಚ್ಚಿಟ್ಟರು.", 0.9),  # somebody has come in
        ("ಶ್ಯಾಮ್ ನನ್ನ ತಾಯಿಯ ಚಾಪೆಯ ಕೆಳಗೆ ಬಚ್ಚಿಟ್ಟ.", 0.9),  # my mother's
        ("Shyam ಅದನ್ನು ಬಚ್ಚಿಟ್ಟ.", 0.9),  # another script
        (f"ಉತ್ತರ: {KANNADA}", 0.9),  # a heading that nobody asked for
    ],
)
def test_one_that_does_not_come_right_is_tried_once_more_and_then_the_books_line_stands_alone(ask, wrong, says_the_same):
    looked = [same(says_the_same)] if says_the_same < 0.5 else []
    told = ask(sarvam(ENGLISH, wrong, KANNADA, checks=[*looked, same(0.9), stands_on({5: 0.9})]))
    assert (told.kind, told.text) == ("answer", KANNADA)
    told = ask(sarvam(ENGLISH, wrong, wrong, checks=[*looked, *looked, stands_on({5: 0.9})]))
    assert (told.kind, told.text, told.book, told.sound) == ("line", "", LINES["kn"][5], None)


def test_a_word_of_the_book_must_be_the_books_word(ask):
    """A model has made a neem tree and a peepal of the banyan."""
    english, neem, banyan = "Shyam walked round the banyan tree.", "ಶ್ಯಾಮ್ ಬೇವಿನ ಮರವನ್ನು ಸುತ್ತಿದ.", "ಶ್ಯಾಮ್ ಆಲದ ಮರವನ್ನು ಸುತ್ತಿದ."
    model = sarvam(english, neem, banyan, checks=[same(), stands_on({5: 0.9})])
    assert ask(model).text == banyan
    assert "banyan = ಆಲದ ಮರ" in model.asked_to_write[1]["messages"][0]["content"]


def test_a_name_beside_a_longer_one_that_begins_like_it_is_missed_when_it_is_gone(ask):
    english, both_the_same = "They called him Bhau, and others Bhaurao.", "ಅವರು ಅವನನ್ನು ಭೌರಾವ್ ಎಂದರು, ಇತರರು ಭೌರಾವ್ ಎಂದರು."
    right = "ಅವರು ಅವನನ್ನು ಭೌ ಎಂದರು, ಇತರರು ಭೌರಾವ್ ಎಂದರು."
    assert ask(sarvam(english, both_the_same, right, checks=[same(), stands_on({5: 0.9})])).text == right


def test_without_a_line_either_she_is_asked_to_ask_again_and_not_told_that_the_book_is_silent(ask):
    told = ask(sarvam(ENGLISH, "He", "He", checks=[stands_on({5: 0.1}, none=0.8)]))
    assert told.kind == "no_check" and told.text.startswith("ಅದನ್ನು ಈಗ ನೋಡಲು")


def test_a_fixed_sentence_is_the_apps_own_in_her_language(ask):
    told = ask(Sarvam(checks=[looks(later=0.9, told=0.1), refused(500)], writings=[written(ENGLISH)]))  # nobody could look where the book tells it
    assert (told.kind, told.text) == ("held", HELD)


def test_whoever_reads_english_gets_the_english_and_nothing_more_is_asked(ask):
    model = sarvam(ENGLISH, checks=[stands_on({5: 0.9})])
    assert ask(model, person=ANNA).text == ENGLISH
    assert len(model.asked_to_write) == 1 and len(model.asked_to_check) == 3


def test_where_only_the_book_may_speak_nothing_that_a_model_wrote_is_shown(ask):
    model = sarvam(ENGLISH, checks=[stands_on({5: 0.9})])
    told = ask(model, only_the_book_in=("kn",))
    assert (told.kind, told.text, told.book) == ("line", "", LINES["kn"][5]) and len(model.asked_to_write) == 1
    told = ask(sarvam(ENGLISH, checks=[stands_on({5: 0.1}, none=0.8)]), only_the_book_in=("kn",))
    assert told.kind == "not_told"
    assert ask(sarvam(ENGLISH, checks=[stands_on({5: 0.9})]), person=ANNA, only_the_book_in=("kn",)).text == ENGLISH
