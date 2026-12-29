"""Before anything is said, code decides what may be said: the order of the checks, and what happens when one fails."""

import asyncio
import json

import httpx
import pytest

from tests.stand_in import refused, written
from tests.worker_stand_ins import (
    ANNA, BINA, NO_LINE_ANSWERS_IT, Sarvam, club_in, looks, notebook_of, now, play, press, proof, purse_in, spend_everything, stands_on,
)
from worker.asking import OutOfMoney
from worker.judge import Judge
from worker.writer import first_sentence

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
    db, found = club_in(tmp_path), []

    def ask(sarvam, person=ANNA, question="Where is it?", purse=None, way="ear"):
        notebook = notebook_of(db, person)
        judge = Judge(sarvam, purse or purse_in(tmp_path), made_night, notebook)

        async def walk():
            began = now()
            answer = await judge.answer(notebook.ask(press(db, person, way=way)), question)
            took = now() - began
            await asyncio.sleep(60)
            found.append(answer.rests_on)
            return answer.kind, answer.text, took

        return play(walk())

    ask.found = found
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
        (f"{TAIL} {PLAIN_ANSWER}", "answer", PLAIN_ANSWER),
        (f"{PLAIN_ANSWER} {TAIL} It rained.", "answer", f"{PLAIN_ANSWER} It rained."),
        (f"{PLAIN_ANSWER}\n{EN['not_told']} {TAIL}\nIt rained. {TAIL}", "answer", f"{PLAIN_ANSWER}\nIt rained."),
        (f"{TAIL} {TAIL} {PLAIN_ANSWER}", "answer", PLAIN_ANSWER),
        (f"She said, {TAIL} It rained.", "answer", f"She said, {TAIL} It rained."),  # a part of another sentence
    ],
)
@pytest.mark.parametrize("way", ["ear", "eye"])
def test_the_fixed_sentence_is_taken_out_of_an_answer_wherever_it_stands(ask_judge, writing, kind, text, way):
    assert ask_judge(Sarvam(writings=[written(writing)]), way=way)[:2] == (kind, text)


@pytest.mark.parametrize("after", ["", " ಮಳೆ ಬಂತು."])
def test_it_is_taken_out_in_kannada_too_and_before_the_proof(ask_judge, after):
    sarvam = Sarvam(checks=[looks(told=0.5), proof()], writings=[written(f"ಚಾಪೆಯ ಕೆಳಗೆ. ಪುಸ್ತಕ ಅದನ್ನು ಇನ್ನೂ ಹೇಳಿಲ್ಲ.{after}")])
    assert ask_judge(sarvam, person=BINA)[:2] == ("answer", f"ಚಾಪೆಯ ಕೆಳಗೆ.{after}")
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


# An answer in writing is always proved. If it says more than the lines, less is said.

TWO = f"{PLAIN_ANSWER} He was afraid of his mother."
NOT_PROVED = proof(tells=0.1)


def proved_texts(sarvam):
    """The answers that were given to be proved, one after the other."""
    asked = [check["questions"]["tells"]["instructions"] for check in sarvam.asked_to_check if "tells" in check["questions"]]
    return [text for instructions in asked for text in (TWO, PLAIN_ANSWER) if f'"{text}"' in instructions]


@pytest.mark.parametrize("check", [looks(), looks(about="view"), looks(told=0.5), looks(later=0.9, told=0.95)])
def test_in_writing_every_answer_is_proved_also_one_that_the_lines_surely_tell(ask_judge, check):
    sarvam = Sarvam(checks=[check, proof()], writings=[written(TWO)])
    assert ask_judge(sarvam, way="eye")[:2] == ("answer", TWO)
    assert proved_texts(sarvam) == [TWO] and len(sarvam.asked_to_check) == 2


def test_if_only_the_first_sentence_is_told_by_the_lines_it_is_the_answer(ask_judge):
    sarvam = Sarvam(checks=[looks(), NOT_PROVED, proof()], writings=[written(TWO)])
    assert ask_judge(sarvam, way="eye")[:2] == ("answer", PLAIN_ANSWER)
    assert proved_texts(sarvam) == [TWO, PLAIN_ANSWER]


def test_if_not_even_that_is_told_the_books_line_alone_is_the_answer(ask_judge):
    sarvam = Sarvam(checks=[looks(), NOT_PROVED, NOT_PROVED, stands_on({5: 0.8})], writings=[written(TWO)])
    assert ask_judge(sarvam, way="eye")[:2] == ("line", "") and ask_judge.found[-1].line == 5
    assert f'is told: "{PLAIN_ANSWER}"' in sarvam.asked_to_check[-1]["questions"]["line"]["instructions"]


def test_one_sentence_is_not_proved_twice(ask_judge):
    sarvam = Sarvam(checks=[looks(), NOT_PROVED, stands_on({5: 0.8})])
    assert ask_judge(sarvam, way="eye")[:2] == ("line", "")
    assert proved_texts(sarvam) == [PLAIN_ANSWER] and len(sarvam.asked_to_check) == 3


@pytest.mark.parametrize("line", [stands_on({5: 0.69}), stands_on({5: 0.3}, none=0.6), refused(500)])
def test_if_no_line_tells_it_either_the_book_has_not_told_it_yet(ask_judge, line):
    sarvam = Sarvam(checks=[looks(), NOT_PROVED, NOT_PROVED, line], writings=[written(TWO)])
    assert ask_judge(sarvam, way="eye")[:2] == ("not_told", EN["not_told"])


# Before "The book hasn't told us that yet." is shown, the lines are asked once more: "Why is his mother ill?" got that sentence at the very line that names the illness.

UNTOLD = looks(told=0.14)


def asked_for_a_line(sarvam):
    return [check["questions"]["line"]["instructions"] for check in sarvam.asked_to_check if "line" in check["questions"]]


@pytest.mark.parametrize(
    ("checks", "text"),
    [([UNTOLD], TWO), ([looks()], EN["not_told"]), ([looks(), NOT_PROVED, NOT_PROVED, NO_LINE_ANSWERS_IT], TWO)],
    ids=["no line seemed to tell it", "the writer did not find it", "its answer was not proved"],
)
def test_in_writing_a_line_that_answers_the_question_itself_stands_in_the_place_of_not_told(ask_judge, checks, text):
    sarvam = Sarvam(checks=[*checks, stands_on({5: 0.9})], writings=[written(text)])
    assert ask_judge(sarvam, way="eye")[:2] == ("line", "") and ask_judge.found[-1].line == 5
    assert asked_for_a_line(sarvam)[-1] == 'A reader asked: "Where is it?" Which one line answers this most plainly?'


@pytest.mark.parametrize("person", [ANNA, BINA])
@pytest.mark.parametrize("line", [stands_on({5: 0.89}), NO_LINE_ANSWERS_IT, stands_on({1: 0.99}, none=0.0), stands_on({8: 0.99}, none=0.0), refused(500)])
def test_only_a_sure_one_that_she_can_have_heard(ask_judge, person, line):
    sarvam = Sarvam(checks=[UNTOLD, line])
    assert ask_judge(sarvam, person=person, way="eye")[0] == "not_told" and len(asked_for_a_line(sarvam)) == 1


def test_for_what_comes_later_for_the_friends_and_aloud_no_line_is_looked_for(ask_judge):
    for check, way, kind in ((looks(told=0.14, later=0.4), "eye", "held"), (looks(about="friends"), "eye", "not_heard"), (UNTOLD, "ear", "not_told")):
        sarvam = Sarvam(checks=[check])
        assert ask_judge(sarvam, way=way)[0] == kind and len(sarvam.asked_to_check) == 1


# What a word or a custom is, in writing. It needs no line; what it says of the book or of somebody in it does.

OF_THE_WORLD = looks(told=0.0, about="world")
A_VOW = "A vow is a solemn promise to do something for a sacred purpose."
IN_THE_STORY = "Shyam's mother took one so that his father would come home."  # told by the opening alone
OF_THE_BOOK = "The book says that a vow brings good fortune."


def test_in_writing_too_an_answer_about_the_world_needs_a_proof_only_if_it_names_somebody(ask_judge):
    plain = Sarvam(checks=[OF_THE_WORLD], writings=[written("A key opens a lock. It is made of brass.")])
    assert ask_judge(plain, way="eye")[0] == "answer" and len(plain.asked_to_check) == 1
    names = Sarvam(checks=[OF_THE_WORLD, NOT_PROVED, NOT_PROVED], writings=[written("Shyam had one."), written("Shyam had two.")])
    assert ask_judge(names, way="eye")[0] == "not_told"


def test_whoever_asks_what_a_word_means_is_told_it_though_the_rest_of_the_answer_is_not_proved(ask_judge):
    sarvam = Sarvam(checks=[OF_THE_WORLD, NOT_PROVED], writings=[written(f"{A_VOW} {IN_THE_STORY}")])
    assert ask_judge(sarvam, way="eye")[:2] == ("answer", A_VOW) and len(sarvam.asked_to_check) == 2 and len(sarvam.asked_to_write) == 1


@pytest.mark.parametrize("text", [OF_THE_BOOK, f"{OF_THE_BOOK} {A_VOW}", "In this story it is a promise.", "In the story one keeps it for three days."])
def test_what_it_says_of_the_book_is_proved_like_everything_else(ask_judge, text):
    sarvam = Sarvam(checks=[OF_THE_WORLD, proof()], writings=[written(text)])
    assert ask_judge(sarvam, way="eye")[:2] == ("answer", text) and len(sarvam.asked_to_check) == 2


def test_an_old_story_is_not_this_one(ask_judge):
    sarvam = Sarvam(checks=[OF_THE_WORLD], writings=[written("In an old story she won her husband back from the god of death.")])
    assert ask_judge(sarvam, way="eye")[0] == "answer" and len(sarvam.asked_to_check) == 1


def test_where_nothing_of_it_is_proved_it_is_asked_for_once_more_without_the_book(ask_judge):
    sarvam = Sarvam(checks=[OF_THE_WORLD, NOT_PROVED, NOT_PROVED], writings=[written(f"{OF_THE_BOOK} {IN_THE_STORY}"), written(A_VOW)])
    assert ask_judge(sarvam, way="eye")[:2] == ("answer", A_VOW)
    *_, before, fault = sarvam.asked_to_write[1]["messages"]
    assert before["content"] == f"{OF_THE_BOOK} {IN_THE_STORY}" and "in general" in fault["content"] and "in English" in fault["content"]


@pytest.mark.parametrize("again", [OF_THE_BOOK, IN_THE_STORY, EN["not_told"], "", "Sane Guruji kept one all his life.", "ಅದು ಒಂದು ಪ್ರತಿಜ್ಞೆ."])
def test_and_what_still_speaks_of_the_book_or_of_its_writer_or_is_in_other_letters_is_not_shown(ask_judge, again):
    sarvam = Sarvam(checks=[OF_THE_WORLD, NOT_PROVED, NOT_PROVED], writings=[written(OF_THE_BOOK), written(again)])
    assert ask_judge(sarvam, way="eye")[:2] == ("not_told", EN["not_told"]) and len(sarvam.asked_to_write) == 2


def test_nor_what_makes_her_mother_ours(ask_judge):
    ours = "My mother keeps one every year."
    sarvam = Sarvam(checks=[OF_THE_WORLD, NOT_PROVED, NOT_PROVED], writings=[written(OF_THE_BOOK), written(ours), written(ours)])
    assert ask_judge(sarvam, way="eye")[:2] == ("not_told", EN["not_told"]) and len(sarvam.asked_to_write) == 3


def test_a_question_about_the_story_is_not_asked_for_once_more_in_general(ask_judge):
    sarvam = Sarvam(checks=[looks(), NOT_PROVED, NOT_PROVED], writings=[written(TWO)])
    ask_judge(sarvam, way="eye")
    assert len(sarvam.asked_to_write) == 1


@pytest.mark.parametrize("proofs", [[refused(500)], [refused(429)] * 2, [(4.5, proof())], [NOT_PROVED, refused(500)]])
def test_in_writing_an_answer_whose_proof_cannot_be_asked_is_not_given(ask_judge, proofs):
    sarvam = Sarvam(checks=[looks(), *proofs], writings=[written(TWO)])
    assert ask_judge(sarvam, way="eye")[:2] == ("no_check", EN["no_check"])


def test_aloud_nothing_new_is_asked(ask_judge):
    sure, doubt = Sarvam(writings=[written(TWO)]), Sarvam(checks=[looks(told=0.5), NOT_PROVED], writings=[written(TWO)])
    assert ask_judge(sure)[:2] == ("answer", TWO) and len(sure.asked_to_check) == 1
    assert ask_judge(doubt)[:2] == ("not_told", EN["not_told"]) and len(doubt.asked_to_check) == 2


@pytest.mark.parametrize(
    ("text", "first"),
    [
        ("He hid it. She saw.", "He hid it."),
        ("Was it hidden? Yes! It was.", "Was it hidden?"),
        ("He hid it.\nShe saw.", "He hid it."),
        ("ಅವನು ಬಚ್ಚಿಟ್ಟ. ಅವಳು ನೋಡಿದಳು.", "ಅವನು ಬಚ್ಚಿಟ್ಟ."),
        ("ಅವನು ಬಚ್ಚಿಟ್ಟ। ಅವಳು ನೋಡಿದಳು।", "ಅವನು ಬಚ್ಚಿಟ್ಟ।"),
        ("Mr. Sane wrote it. He was a teacher.", "Mr. Sane wrote it."),
        ("P. S. Sane wrote it. He was a teacher.", "P. S. Sane wrote it."),
        ("ಡಾ. ಸಾನೆ ಬರೆದರು. ಅವರು ಗುರು.", "ಡಾ. ಸಾನೆ ಬರೆದರು."),
        ("It has 1.5 rounds. It is long.", "It has 1.5 rounds."),
        ("“Come. Sit,” she said. He sat.", "“Come. Sit,” she said."),
        ("“ಎಲ್ಲಿದೆ?” ಎಂದು ಕೇಳಿದ. ಅವಳು ನಕ್ಕಳು.", "“ಎಲ್ಲಿದೆ?” ಎಂದು ಕೇಳಿದ."),
        ("उसने उसे छिपाया। माँ ने देखा।", "उसने उसे छिपाया।"),
        ("उसने उसे छिपाया है. माँ ने देखा.", "उसने उसे छिपाया है."),
        ("डॉ. साने ने लिखा। वे शिक्षक थे।", "डॉ. साने ने लिखा।"),
        ("पी. के. अत्रे ने बनाई. वह 1953 की है.", "पी. के. अत्रे ने बनाई."),
        ("He hid it.", None),
        ("He hid it under the mat", None),
    ],
)
def test_where_the_first_sentence_ends(text, first):
    assert first_sentence(text) == (first or text)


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
