"""What the models are given for one question of one person: the lines up to hers, and the questions of this pause."""

import pytest

from tests.made_night import LINES, WHO
from tests.worker_stand_ins import ANNA, BINA, CHITRA, club_in, notebook_of, press
from worker.told import HOW_RELATED, HOW_RELATED_IN_HINDI, told_to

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
    assert set(given.questions) == {"later", "told", "about", "itself"}
    assert all("ಅವಳು ಯಾರು?" in question["instructions"] for question in given.questions.values())
    assert set(given.questions["about"]["criteria"]) == {"story", "world", "view", "friends"}
    assert set(given.questions["later"]["criteria"]) == {"true", "false"}


@pytest.mark.parametrize("way", ["ear", "eye"])
def test_whoever_asks_what_a_word_means_is_told_it_and_not_sent_elsewhere(db, made_night, way):
    """"What is malaria?" once brought: "You can learn its meaning from general knowledge outside this story."""
    system = told(db, made_night, ANNA, "What is malaria?", way=way).to_write[0]["content"]
    told_of_words = next(part for part in system.split("\n\n") if part.startswith("What a word means"))
    assert "Say what it is, in one plain sentence" in told_of_words and "never send anybody elsewhere for it" in told_of_words


@pytest.mark.parametrize("way", ["ear", "eye"])
def test_a_question_how_two_are_related_is_not_taken_word_for_word(db, made_night, way):
    """"ಅವಳು ಶ್ಯಾಮನಿಗೆ ಏನಾಗಬೇಕು?" says "what must she become to Shyam?" and asks what she is to him; the answer was "She becomes the mother of ...", twice over."""
    for question in ("ಅವಳು ಯಾರು? ಶ್ಯಾಮನಿಗೆ ಅವಳು ಏನಾಗಬೇಕು?", "ಶ್ಯಾಮನಿಗೆ ಅವಳು ಏನಾಗಬೇಕು"):
        assert told(db, made_night, BINA, question, way=way).to_write[0]["content"].endswith(HOW_RELATED)
    for question in ("ಅವಳು ಯಾರು?", "Who is she?", "ಶ್ಯಾಮನಿಗೆ ದೊಡ್ಡವನಾದ ಮೇಲೆ ಏನಾಗಬೇಕು ಅಂತ ಆಸೆ?", "ಅವನಿಗೆ ಏನಾಗುತ್ತದೆ?"):
        assert "ಏನಾಗಬೇಕು" not in told(db, made_night, BINA, question, way=way).to_write[0]["content"], question


@pytest.mark.parametrize("way", ["ear", "eye"])
def test_nor_is_one_in_hindi(db, made_night, way):
    """"देयी उनकी क्या लगती है?" says "what does she seem of theirs?"; "उसे क्या लगता है?" does ask what somebody thinks."""
    for question in ("वह श्याम की क्या लगती है?", "वह श्याम का कौन लगता है", "भिका इस घर के क्या लगते थे?"):
        assert told(db, made_night, BINA, question, way=way).to_write[0]["content"].endswith(HOW_RELATED_IN_HINDI), question
    for question in ("श्याम को क्या लगता है?", "वह कौन है?", "उसे कैसा लगता है?", "माँ की बात उसे क्यों बुरी लगती है?"):
        assert "लगना" not in told(db, made_night, BINA, question, way=way).to_write[0]["content"], question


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


def test_an_answer_that_was_only_a_line_of_the_book_goes_with_it_in_the_words_of_the_line(db, made_night):
    notebook = notebook_of(db, BINA)
    ask = notebook.ask(press(db, BINA, way="eye"))
    notebook.write_answer(notebook.write_question(ask, "ಎಲ್ಲಿ?"), "line", "", rests_on=5)
    given = told(db, made_night, BINA, "ಏಕೆ?", way="eye")
    assert given.to_write[2] == {"role": "assistant", "content": LINES["kn"][5]}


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


# Somebody who reads alone, and an answer that is read.


def reads_alone(db):
    db.execute("UPDATE clubs SET alone = 1")


def test_whoever_reads_alone_is_never_told_of_others(db, made_night):
    assert "I don’t hear what the others say or do" in told(db, made_night, ANNA, "Who?").to_write[0]["content"]
    reads_alone(db)
    system = told(db, made_night, ANNA, "Who?").to_write[0]["content"]
    assert "Here it is only you and the book." in system and "the others say or do" not in system


@pytest.mark.parametrize("written", [{"way": "eye"}, {"typed": 77}])
def test_an_answer_in_writing_is_asked_for_in_three_other_places_and_the_rest_is_the_measured_instruction(db, made_night, written):
    aloud = told(db, made_night, ANNA, "Who?").to_write[0]["content"]
    system = told(db, made_night, ANNA, "Who?", **written).to_write[0]["content"]
    paragraphs, before = system.split("\n\n"), aloud.split("\n\n")
    assert len(paragraphs) == len(before)
    other = [place for place, (one, two) in enumerate(zip(paragraphs, before)) if one != two]
    assert other == [0, len(before) - 2, len(before) - 1]
    assert paragraphs[0].startswith("You are Svaram, a warm and plain voice that knows this book. One reader is reading it")
    assert "letters the question is in" in paragraphs[0] and "Answer in English" in paragraphs[0]
    assert 'Speak of "the book", never of "the lines" or "the text".' in paragraphs[0]
    assert "You talk with this one reader only. If you are asked what other readers say, ask or do, your whole answer is" in system
    assert "\nThe lines the reader has read, the last one being as far as the reader has come:\n" in system
    assert "listener" not in system and "{" not in system


def test_the_checks_are_the_measured_ones_also_in_writing(db, made_night):
    aloud, written = told(db, made_night, ANNA, "Who?"), told(db, made_night, ANNA, "Who?", way="eye")
    assert (written.state, written.questions, written.proof_of("She.")) == (aloud.state, aloud.questions, aloud.proof_of("She."))


# Lines 1 to 3 of the made-up night come before the part that the app reads: they are given to the models, and nobody hears them.


@pytest.mark.parametrize("written", [{"way": "eye"}, {"typed": 77}])
def test_what_proves_an_answer_in_writing_begins_with_the_first_line_that_the_app_reads(db, made_night, written):
    given = told(db, made_night, BINA, "Where was the well?", line=6, **written)
    assert made_night.first == 4 and [LINES["en"][n] in given.proves for n in (1, 2, 4, 5, 6, 7)] == [False, False, True, True, True, False]
    assert given.proves.startswith(f"Who is who: {WHO}") and list(given.lines) == [4, 5, 6]
    assert LINES["en"][1] in given.state and LINES["en"][1] in told(db, made_night, ANNA, "Where?", line=6, **written).to_write[0]["content"], "whoever writes keeps all of them, and so do the three questions before an answer"


def test_a_question_asked_aloud_is_given_the_same_lines_as_ever(db, made_night):
    given = told(db, made_night, ANNA, "Where was the well?", line=6)
    assert given.proves == given.state and list(given.lines) == [1, 2, 3, 4, 5, 6]
    assert all(LINES["en"][n] in given.state and LINES["en"][n] in given.to_write[0]["content"] for n in (1, 2, 4, 5, 6))


def test_whoever_has_not_begun_has_nothing_that_proves_an_answer(db, made_night):
    given = told(db, made_night, ANNA, "Where was the well?", line=3, way="eye")
    assert given.proves.endswith("The lines:\n\n") and given.lines == {} and list(given.rests_on("Behind the house.")) == []


def test_the_line_an_answer_rests_on_is_chosen_among_hers_and_no_later_one(db, made_night, monkeypatch):
    monkeypatch.setattr("worker.told.LINES_AT_ONCE", 4)
    given = told(db, made_night, BINA, "ಯಾರು?", line=9, way="eye")
    asked = list(given.rests_on("ಅವಳು."))
    assert [list(questions["line"]["criteria"]) for _, questions in asked] == [["004", "005", "006", "007", "none"], ["008", "009", "none"]]
    (first, questions), (second, _) = asked
    assert first.startswith(f"Who is who: {WHO}") and f"004\t{LINES['en'][4]}" in first and f"009\t{LINES['en'][9]}" in second
    assert questions["line"]["instructions"] == 'A reader asked: "ಯಾರು?" and is told: "ಅವಳು." Which one line tells this most plainly?'
    assert LINES["en"][10] not in repr(asked) and LINES["en"][1] not in repr(asked)
