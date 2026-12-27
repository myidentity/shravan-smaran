"""The worker's half of the store: a person's own presses, questions and answers, and nobody else's."""

import pytest

from tests.worker_stand_ins import ANNA, BINA, LINK, club_in, notebook_of, press


@pytest.fixture
def db(tmp_path):
    return club_in(tmp_path)


def test_a_press_is_read_with_its_line_language_and_stop(db):
    number = press(db, BINA, line=9, stop=3)
    ask = notebook_of(db, BINA).ask(number)
    assert (ask.number, ask.person, ask.line, ask.language, ask.stop) == (number, BINA, 9, "kn", 3)


def test_the_press_of_somebody_else_is_not_read(db):
    number = press(db, ANNA)
    assert notebook_of(db, BINA).ask(number) is None
    assert notebook_of(db, BINA).ask(999) is None


def test_where_they_stand_now_is_said_of_the_book_that_they_asked_about(db):
    """They have gone back in each, and the press goes by how far they had come."""
    db.execute("UPDATE people SET line = 5 WHERE id = ?", (ANNA,))
    db.execute("INSERT INTO places (person, book, line, furthest) VALUES (?, 2, 10003, 10060)", (ANNA,))
    notebook = notebook_of(db, ANNA)
    stands = {line: notebook.stands_at(notebook.ask(press(db, ANNA, line=line))) for line in (12, 10060, 20040)}
    assert stands == {12: 5, 10060: 10003, 20040: 20040}, "in a third, where they have no place, it is the line of the press"


def test_the_line_stays_the_one_of_the_press(db):
    number = press(db, ANNA, line=5)
    db.execute("UPDATE people SET line = 12 WHERE id = ?", (ANNA,))
    assert notebook_of(db, ANNA).ask(number).line == 5


def test_a_question_stands_without_an_answer_until_the_first_one_is_written(db):
    notebook = notebook_of(db, ANNA)
    question = notebook.write_question(notebook.ask(press(db, ANNA)), "Who?")
    assert notebook.answer(question) is None
    assert notebook.write_answer(question, "answer", "His mother.") is True
    assert notebook.write_answer(question, "answer", "Somebody else.") is False
    assert notebook.answer(question) == ("answer", "His mother.")


def test_only_the_answered_questions_of_this_stop_are_read_back(db):
    notebook = notebook_of(db, ANNA)
    before, first, second = (notebook.ask(press(db, ANNA, stop=stop)) for stop in (1, 2, 2))
    for ask, heard in ((before, "earlier"), (first, "one"), (second, "two")):
        notebook.write_answer(notebook.write_question(ask, heard), "answer", heard + "!")
    notebook.write_question(second, "still open")
    assert notebook.exchanges(second) == [("one", "one!", None), ("two", "two!", None)]


def test_an_answer_that_is_only_a_line_of_the_book_is_read_back_by_its_number(db):
    notebook = notebook_of(db, ANNA)
    ask = notebook.ask(press(db, ANNA, way="eye"))
    notebook.write_answer(notebook.write_question(ask, "one"), "line", "", rests_on=5)
    assert notebook.exchanges(ask) == [("one", "", 5)]


def test_the_questions_of_somebody_else_are_never_read(db):
    anna, bina = notebook_of(db, ANNA), notebook_of(db, BINA)
    question = anna.write_question(anna.ask(press(db, ANNA)), "Who?")
    anna.write_answer(question, "answer", "His mother.")
    assert bina.exchanges(bina.ask(press(db, BINA))) == []
    assert bina.answer(question) is None
    assert bina.write_answer(question, "answer", "x") is False


def test_the_link_of_a_persons_club(db):
    assert notebook_of(db, ANNA).link() == LINK
    assert notebook_of(db, 99).link() is None


def test_the_number_of_a_question_tells_nothing_of_what_others_asked(db):
    anna, bina = notebook_of(db, ANNA), notebook_of(db, BINA)
    his, hers = anna.ask(press(db, ANNA)), bina.ask(press(db, BINA))
    first = bina.write_question(hers, "Who?")
    for _ in range(3):
        anna.write_question(his, "Where?")
    second = bina.write_question(hers, "When?")
    assert first not in range(1000) and second not in range(1000) and abs(second - first) > 1000
    assert max(first, second) < 2**48
    assert bina.write_answer(second, "answer", "Then.") and bina.answer(second) == ("answer", "Then.")
    assert bina.answer(first) is None


def test_words_heard_leave_their_moment_and_nothing_else(db, monkeypatch):
    moment = [100.0]
    monkeypatch.setattr("worker.notebook.time.time", lambda: moment[0])
    anna = notebook_of(db, ANNA)

    def stands():
        return {row["person"]: row["heard_at"] for row in db.execute("SELECT person, heard_at FROM seen")}

    anna.heard()
    assert stands() == {ANNA: 100.0}
    moment[0] = 102.0
    anna.heard()
    assert stands() == {ANNA: 100.0}, "not at every word"
    moment[0] = 104.0
    anna.heard()
    assert stands() == {ANNA: 104.0}
