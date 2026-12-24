"""What the models are given for one question of one person: the lines up to hers, and the questions of this pause."""

import pytest

from tests.made_night import LINES, WHO
from tests.worker_stand_ins import ANNA, BINA, CHITRA, club_in, notebook_of, press
from worker.told import told_to

SECRET = "zibbledorf"


@pytest.fixture
def db(tmp_path):
    return club_in(tmp_path)


def told(db, night, person, question, line=7, **press_with):
    notebook = notebook_of(db, person)
    return told_to(notebook.ask(press(db, person, line=line, **press_with)), question, night, notebook)


def test_the_answer_is_asked_with_the_lines_up_to_hers_and_none_after(db, made_night):
    system = told(db, made_night, ANNA, "Who?", line=6).to_write[0]["content"]
    assert LINES["en"][1] in system and LINES["en"][6] in system
    assert not any(LINES["en"][n] in system for n in range(7, 14))
    assert system.rstrip().endswith(LINES["en"][6])


def test_the_lines_are_in_her_language_and_a_line_without_it_in_english_else_in_marathi(db, made_night):
    system = told(db, made_night, BINA, "ಯಾರು?", line=5).to_write[0]["content"]
    assert system.rstrip().endswith("\n".join([LINES["kn"][1], LINES["en"][2], LINES["mr"][3], LINES["kn"][4], LINES["kn"][5]]))
    assert "Answer in Kannada, every word in its own script" in system
    assert "ಪುಸ್ತಕ ಅದನ್ನು ಇನ್ನೂ ಹೇಳಿಲ್ಲ." in system and "ಬೇರೆಯವರು ಏನು ಹೇಳುತ್ತಾರೆ" in system
    assert f"Who is who: {WHO}" in system
    assert "{" not in system


def test_the_check_is_asked_in_english_whatever_her_language(db, made_night):
    given = told(db, made_night, BINA, "ಅವಳು ಯಾರು?", line=5)
    assert WHO in given.state and LINES["en"][5] in given.state
    assert LINES["kn"][5] not in given.state and LINES["en"][6] not in given.state
    assert set(given.questions) == {"later", "told", "about"}
    assert all("ಅವಳು ಯಾರು?" in question["instructions"] for question in given.questions.values())
    assert set(given.questions["about"]["criteria"]) == {"story", "world", "view", "friends"}
    assert set(given.questions["later"]["criteria"]) == {"true", "false"}


def test_a_question_with_braces_in_it_is_passed_on_as_it_is(db, made_night):
    given = told(db, made_night, ANNA, "Who is {who}?")
    assert given.to_write[-1] == {"role": "user", "content": "Who is {who}?"}
    assert "Who is {who}?" in given.questions["later"]["instructions"]


def test_the_questions_of_this_pause_go_with_it_and_of_no_other(db, made_night):
    notebook = notebook_of(db, ANNA)
    for stop, heard in ((1, "Earlier?"), (2, "And now?")):
        ask = notebook.ask(press(db, ANNA, stop=stop))
        notebook.write_answer(notebook.write_question(ask, heard), "answer", f"Answer to {heard}")
    given = told(db, made_night, ANNA, "Why?", stop=2)
    assert given.to_write[1:] == [
        {"role": "user", "content": "And now?"},
        {"role": "assistant", "content": "Answer to And now?"},
        {"role": "user", "content": "Why?"},
    ]


def test_what_one_person_asked_is_in_nothing_that_is_given_for_another(db, made_night):
    bina = notebook_of(db, BINA)
    ask = bina.ask(press(db, BINA, language="en"))
    bina.write_answer(bina.write_question(ask, f"Who is {SECRET}?"), "answer", f"{SECRET} is a well.")
    assert SECRET in repr(told(db, made_night, BINA, "And then?", language="en"))
    given = told(db, made_night, CHITRA, "And then?")
    assert SECRET not in repr(given) and SECRET not in repr(given.proof_of("She laughed."))


def test_the_proof_of_an_answer_names_the_question_and_the_answer(db, made_night):
    proof = told(db, made_night, ANNA, "Where was the key?").proof_of("Under the mat.")
    assert set(proof) == {"tells", "adds", "gives"}
    for question in proof.values():
        assert '"Where was the key?"' in question["instructions"] and '"Under the mat."' in question["instructions"]
