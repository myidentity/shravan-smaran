"""What the models are given for a night's cards: the part's lines and who is who, and nothing of anybody."""

import inspect

from tests.made_night import LINES, WHO
from worker.smaran import given
from worker.smaran.given import for_the_part
from worker.smaran.texts import CARDS


def test_the_model_that_writes_gets_every_line_of_the_part_in_english_and_in_marathi(made_night):
    [message] = for_the_part(made_night).to_write
    lines = [line for line in message["content"].splitlines() if "\t" in line]
    assert lines == [f"{n:03d}\t{LINES['en'][n]}\t{LINES['mr'][n]}" for n in range(4, 14)]
    assert WHO in message["content"] and "Once there was a well" not in message["content"], "nor a line from before the part"


def test_the_model_that_checks_gets_the_same_lines_in_english(made_night):
    given = for_the_part(made_night)
    assert [line for line in LINES["en"].values() if line in given.state] == [LINES["en"][n] for n in range(4, 14)]
    assert WHO in given.state and list(given.author) == list(range(4, 14))


def test_six_cards_are_asked_for_in_english_alone(made_night):
    given = for_the_part(made_night)
    text = given.to_write[0]["content"]
    assert given.count == 6 and "Make 6 small cards" in text and "each of these languages, the same in each: en (English)." in text
    assert given.languages == ("en",) and "Kannada" not in text and "{" not in text


def test_a_question_is_asked_for_that_has_room():
    assert "question: one question that these lines answer, twelve words at most" in CARDS


def test_no_function_takes_a_person_what_they_asked_or_a_store():
    own = [(name, one) for name, one in inspect.getmembers(given, inspect.isfunction) if one.__module__ == given.__name__]
    assert own
    for name, function in own:
        assert set(inspect.signature(function).parameters) <= {"night", "languages"}, name
