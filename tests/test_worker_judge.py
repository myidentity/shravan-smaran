"""Before anything is said, code decides what may be said: the order of the checks, and what happens when one fails."""

import asyncio
import json

import httpx
import pytest

from tests.stand_in import refused, written
from tests.worker_stand_ins import (
    ANNA, BINA, Sarvam, club_in, looks, notebook_of, now, play, press, proof, purse_in, spend_everything,
)
from worker.asking import OutOfMoney
from worker.judge import Judge

EN = {
    "not_told": "The book hasn’t told us that yet.",
    "not_heard": "From here I don’t hear what the others say or do.",
    "held": "We haven’t come to that yet. Shall we read on, and find out together?",
    "no_check": "I couldn’t look that up just now. Please ask me again.",
}
PLAIN_ANSWER = "He hid it under the mat."


@pytest.fixture
def ask_judge(tmp_path, made_night):
    """Ask one question; gives back (kind, text, seconds it took)."""
    db = club_in(tmp_path)

    def ask(sarvam, person=ANNA, question="Where is it?", purse=None):
        notebook = notebook_of(db, person)
        judge = Judge(sarvam, purse or purse_in(tmp_path), made_night, notebook)

        async def walk():
            began = now()
            answer = await judge.answer(notebook.ask(press(db, person)), question)
            took = now() - began
            await asyncio.sleep(60)
            return answer.kind, answer.text, took

        return play(walk())

    return ask


@pytest.mark.parametrize(
    "check, kind",
    [
        (looks(), "answer"),
        (looks(about="friends", sure=0.5, later=0.9), "not_heard"),
        (looks(about="friends", sure=0.49, later=0.0), "answer"),
        (looks(later=0.4, told=0.39), "held"),
        (looks(later=0.39, told=0.71), "answer"),
        (looks(later=0.95, told=0.9), "held"),
        (looks(later=0.95, told=0.9, about="view"), "held"),
        (looks(told=0.29), "not_told"),
        (looks(told=0.29, about="world"), "answer"),
        (looks(told=0.29, about="view"), "answer"),
        (looks(later=0.9, told=0.0), "held"),
    ],
)
def test_the_order_in_which_code_decides(ask_judge, check, kind):
    sarvam = Sarvam(checks=[check])
    assert ask_judge(sarvam)[:2] == (kind, EN.get(kind, PLAIN_ANSWER))
    assert len(sarvam.asked_to_check) == 1


@pytest.mark.parametrize(
    "check",
    [
        looks(later=0.4, told=0.4), looks(later=0.8, told=0.9), looks(later=0.4, told=0.9, about="view"),
        looks(later=0.9, told=0.1, about="world"),
    ],
)
@pytest.mark.parametrize(("second", "kind"), [(proof(), "answer"), (proof(gives=0.1), "not_told")])
def test_a_question_that_may_be_about_later_but_is_told_already_is_answered_after_a_proof(ask_judge, check, second, kind):
    """Holding all of them left many questions unanswered whose answer she had just heard."""
    sarvam = Sarvam(checks=[check, second])
    assert ask_judge(sarvam)[:2] == (kind, EN.get(kind, PLAIN_ANSWER))
    assert len(sarvam.asked_to_check) == 2


TAIL = "The book hasn't told us that yet."  # the model writes it with a straight sign


@pytest.mark.parametrize(
    ("writing", "kind", "text"),
    [
        (f"{PLAIN_ANSWER} {TAIL}", "answer", PLAIN_ANSWER),
        (f"{PLAIN_ANSWER} {EN['not_told']} {TAIL}", "answer", PLAIN_ANSWER),
        (f"{PLAIN_ANSWER}\n{TAIL}  ", "answer", PLAIN_ANSWER),
        (TAIL, "not_told", EN["not_told"]),
        (f"{TAIL} {TAIL} {TAIL}", "not_told", EN["not_told"]),
        (f"{TAIL} {PLAIN_ANSWER}", "answer", f"{TAIL} {PLAIN_ANSWER}"),
    ],
)
def test_the_fixed_sentence_is_cut_off_the_end_of_an_answer(ask_judge, writing, kind, text):
    assert ask_judge(Sarvam(writings=[written(writing)]))[:2] == (kind, text)


def test_it_is_cut_off_in_kannada_too_and_before_the_proof(ask_judge):
    sarvam = Sarvam(checks=[looks(told=0.5), proof()], writings=[written("ಚಾಪೆಯ ಕೆಳಗೆ. ಪುಸ್ತಕ ಅದನ್ನು ಇನ್ನೂ ಹೇಳಿಲ್ಲ.")])
    assert ask_judge(sarvam, person=BINA)[:2] == ("answer", "ಚಾಪೆಯ ಕೆಳಗೆ.")
    assert "ಹೇಳಿಲ್ಲ" not in sarvam.asked_to_check[1]["questions"]["tells"]["instructions"]


@pytest.mark.parametrize("told", [0.3, 0.5, 0.7])
@pytest.mark.parametrize(
    "second, kind",
    [
        (proof(), "answer"),
        (proof(tells=0.5, adds=0.49, gives=0.5), "answer"),
        (proof(tells=0.49), "not_told"),
        (proof(adds=0.5), "not_told"),
        (proof(gives=0.49), "not_told"),
        (refused(500), "no_check"),
    ],
)
def test_an_answer_that_may_be_a_guess_is_proved_first(ask_judge, told, second, kind):
    sarvam = Sarvam(checks=[looks(told=told), second])
    assert ask_judge(sarvam)[:2] == (kind, EN.get(kind, PLAIN_ANSWER))
    first, proving = sarvam.asked_to_check
    assert proving["state"] == first["state"]
    assert PLAIN_ANSWER in proving["questions"]["tells"]["instructions"]


def test_a_doubt_about_a_word_needs_no_proof(ask_judge):
    sarvam = Sarvam(checks=[looks(told=0.5, about="world")])
    assert ask_judge(sarvam)[0] == "answer"
    assert len(sarvam.asked_to_check) == 1


@pytest.mark.parametrize(
    ("answer", "second", "kind"),
    [
        ("Shyam’s friends called her that.", proof(), "answer"),
        ("Shyam’s friends called her that.", proof(tells=0.49), "not_told"),
        ("A key opens a lock.", None, "answer"),
        ("Savitri is a wife in an old legend.", None, "answer"),  # nobody of the story: no line needs to tell it
    ],
)
def test_an_answer_about_the_world_that_names_somebody_of_the_story_is_proved(ask_judge, answer, second, kind):
    sarvam = Sarvam(checks=[looks(told=0.0, about="world"), *([second] if second else [])], writings=[written(answer)])
    assert ask_judge(sarvam)[:2] == (kind, answer if kind == "answer" else EN[kind])
    assert len(sarvam.asked_to_check) == (2 if second else 1)


def test_a_name_with_a_kannada_ending_is_found_too(ask_judge):
    sarvam = Sarvam(checks=[looks(about="world"), proof(tells=0.1)], writings=[written("ಅದು ಶ್ಯಾಮನ ಮಾತು.")])
    assert ask_judge(sarvam, person=BINA)[0] == "not_told"


def test_both_are_asked_at_the_same_moment_and_the_quicker_answer_waits_for_the_check(ask_judge):
    sarvam = Sarvam(checks=[(2.0, looks(later=0.9, told=0.5))], writings=[(0.1, written(PLAIN_ANSWER))])
    kind, text, took = ask_judge(sarvam)
    assert (kind, text) == ("held", EN["held"]) and took == pytest.approx(2.0)
    quick_check = Sarvam(checks=[(0.7, looks())], writings=[(1.0, written(PLAIN_ANSWER))])
    assert ask_judge(quick_check)[2] == pytest.approx(1.0)


def test_a_check_refused_once_is_asked_once_more(ask_judge):
    sarvam = Sarvam(checks=[(0.0, refused(429)), (0.0, looks())])
    kind, _, took = ask_judge(sarvam)
    assert kind == "answer" and took == pytest.approx(0.6)


@pytest.mark.parametrize(
    "checks",
    [
        [refused(429), refused(429)], [refused(500)], [refused(422)], [httpx.ReadTimeout("x")], [(4.5, looks())],
        [ValueError("x")],
    ],
)
def test_without_a_check_the_answer_is_never_said(ask_judge, checks):
    kind, text, took = ask_judge(Sarvam(checks=checks))
    assert (kind, text) == ("no_check", EN["no_check"]) and took <= 4.01


@pytest.mark.parametrize("writing", ["", "   ", None, "ಅದು ಚಾಪೆಯ ಕೆಳಗೆ ಇತ್ತು.", "Under the ಚಾಪೆ.", "..."])
def test_an_english_answer_that_is_empty_or_in_another_script_is_not_said(ask_judge, writing):
    assert ask_judge(Sarvam(writings=[written(writing)]))[:2] == ("no_check", EN["no_check"])


@pytest.mark.parametrize("writing", ["ಚಾಪೆಯ ಕೆಳಗೆ under the mat.", "ಚಾಪೆಯ ಕೆಳಗೆ, चटाई.", "Under the mat."])
def test_a_kannada_answer_with_a_latin_or_a_devanagari_letter_is_not_said(ask_judge, writing):
    kind, text, _ = ask_judge(Sarvam(writings=[written(writing)]), person=BINA)
    assert kind == "no_check" and text.startswith("ಅದನ್ನು ಈಗ ನೋಡಲು")


def test_a_kannada_answer_in_its_own_script_is_said(ask_judge):
    assert ask_judge(Sarvam(writings=[written("ಚಾಪೆಯ ಕೆಳಗೆ।")]), person=BINA)[:2] == ("answer", "ಚಾಪೆಯ ಕೆಳಗೆ।")


@pytest.mark.parametrize(
    "writings",
    [
        [refused(500)], [refused(429), refused(429)], [(25, written(PLAIN_ANSWER))],
        [written(PLAIN_ANSWER, finish="length")],
    ],
)
def test_an_answer_that_did_not_come_whole_is_not_said(ask_judge, writings):
    assert ask_judge(Sarvam(writings=writings))[0] == "no_check"


def test_a_fixed_sentence_written_by_the_model_goes_by_its_own_name(ask_judge):
    assert ask_judge(Sarvam(writings=[written(EN["not_told"])]))[0] == "not_told"
    assert ask_judge(Sarvam(checks=[looks(told=0.5)], writings=[written(EN["not_told"])]))[0] == "not_told"


def test_the_requests_are_asked_without_thinking_and_without_retries_by_the_kit(ask_judge):
    sarvam = Sarvam()
    ask_judge(sarvam)
    writing, check = sarvam.asked_to_write[0], sarvam.asked_to_check[0]
    assert writing["model"] == "sarvam-105b-conversations" and writing["reasoning_effort"] is None
    assert check["model"] == "sarvam-prism"
    assert writing["request_options"] == check["request_options"] == {"max_retries": 0}


def test_nothing_is_asked_when_the_money_is_spent(ask_judge, tmp_path):
    sarvam = Sarvam()
    with pytest.raises(OutOfMoney):
        ask_judge(sarvam, purse=spend_everything(tmp_path))
    assert sarvam.asked_to_check == sarvam.asked_to_write == []


def rows_of(folder):
    rows = [json.loads(row) for row in (folder / "ledger.jsonl").read_text().splitlines()]
    return {row["request"]: row for row in rows}.values()


def test_every_request_is_in_the_ledger_also_one_nobody_waited_for(ask_judge, tmp_path):
    ask_judge(Sarvam(checks=[looks(later=0.9, told=0.5)], writings=[(3.0, written(PLAIN_ANSWER, 2000, 20))]))
    rows = {row["product"]: row for row in rows_of(tmp_path)}
    assert rows["sarvam-prism"]["rupees"] == pytest.approx(1000 * 4 / 1e6)
    assert rows["sarvam-105b-conversations"]["rupees"] == pytest.approx((2000 * 10 + 20 * 25) / 1e6)


def test_a_request_that_failed_after_it_was_sent_stays_at_its_most_and_a_refused_one_costs_nothing(ask_judge, tmp_path):
    ask_judge(Sarvam(checks=[refused(500)], writings=[refused(422)]))
    rows = {row["product"]: row for row in rows_of(tmp_path)}
    assert rows["sarvam-prism"]["amount"] == "on its way" and rows["sarvam-prism"]["rupees"] > 0
    assert rows["sarvam-105b-conversations"]["rupees"] == 0
