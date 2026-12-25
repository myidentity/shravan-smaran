"""What the models are given for cards, and the wall: a person's night and a discussion never meet in it."""

import inspect

import pytest

from tests.made_night import LINES, WHO
from tests.made_talk import talk_in
from tests.smaran_stand_ins import asks
from tests.worker_stand_ins import ANNA, BINA, CLUB, club_in
from worker.handover import read_talk
from worker.notebook import Notebook
from worker.smaran import given
from worker.smaran.given import for_a_discussion, for_a_night


@pytest.fixture
def db(tmp_path):
    return club_in(tmp_path)


def text_of(one):
    [message] = one.to_write
    assert message["role"] == "user"
    return message["content"]


def test_a_night_is_given_the_lines_read_aloud_to_her_each_in_english_and_in_marathi(db, made_night):
    one = for_a_night(Notebook(db, BINA), "kn", 7, made_night)
    text = text_of(one)
    rows = "\n".join(f"{n:03d}\t{LINES['en'][n]}\t{LINES['mr'][n]}" for n in (4, 5, 6, 7))
    assert f"in the author's Marathi:\n{rows}\n\n" in text
    assert LINES["en"][8] not in text and LINES["en"][1] not in text
    assert text.startswith("A reader has just heard a part of a story to its end. What we hear") and "Make 4 small cards" in text
    assert "each of these languages, the same in each: en (English), kn (Kannada). Write rows" in text and WHO in text
    assert "If the reader asked about something in the story, one card is about that." in text
    assert (one.count, one.languages, one.author) == (4, ("en", "kn"), {n: LINES["mr"][n] for n in (4, 5, 6, 7)})


def test_the_check_is_given_the_same_lines_in_english(db, made_night):
    one = for_a_night(Notebook(db, BINA), "kn", 7, made_night)
    assert WHO in one.state and one.state.strip().endswith("\n".join(LINES["en"][n] for n in (4, 5, 6, 7)))
    assert LINES["en"][1] not in one.state and LINES["en"][8] not in one.state


def test_somebody_who_reads_english_is_written_to_in_english_alone(db, made_night):
    one = for_a_night(Notebook(db, ANNA), "en", 13, made_night)
    assert one.languages == ("en",) and "the same in each: en (English). Write rows" in text_of(one)


def test_a_night_ends_with_her_answered_questions_in_her_language_and_with_nobody_elses(db, made_night):
    asks(db, BINA, "ಕೀಲಿ ಎಲ್ಲಿದೆ?", "ಚಾಪೆಯ\nಕೆಳಗೆ.")
    asks(db, BINA, "ಮುಂದೆ ಏನಾಗುತ್ತದೆ?", "ಮುಂದೆ ಕೇಳೋಣ.", kind="held")
    asks(db, BINA, "ಬಾವಿ ಎಂದರೇನು?", None, kind=None)
    asks(db, BINA, "ಅವಳು ನಕ್ಕಳೇ?", "ಹೌದು, ನಕ್ಕಳು.", stop=2)
    asks(db, ANNA, "What is a zibbledorf?", "A word.")
    text = text_of(for_a_night(Notebook(db, BINA), "kn", 13, made_night))
    end = "What the reader asked on the way, and was told:\nಕೀಲಿ ಎಲ್ಲಿದೆ?\nಚಾಪೆಯ ಕೆಳಗೆ.\nಅವಳು ನಕ್ಕಳೇ?\nಹೌದು, ನಕ್ಕಳು."
    assert text.rstrip().endswith(end) and "zibbledorf" not in text


def test_a_discussion_is_given_what_was_said_without_a_name(db, made_night):
    db.execute("UPDATE people SET name = 'Annapurna' WHERE id = ?", (ANNA,))
    talk = read_talk(db, talk_in(db, CLUB, (ANNA, BINA), line=9))
    one = for_a_discussion(talk, ("en", "kn"), made_night)
    text = text_of(one)
    assert text.rstrip().endswith(
        "What was said:\n"
        "A friend: I think his mother knew it all along.\n"
        "A friend: Shyam hid the key in the well.\n"
        "Svaram: The book has it as under the mat. Shyam found a brass key.\n"
        "A friend: What was the key made of?\n"
        "Svaram: It was made of brass.\n"
        "A friend: My grandmother had a well like that behind her house."
    )
    assert "Annapurna" not in text and "Make 2 small cards" in text and one.count == 2
    assert text.startswith("A few friends have heard a part of a story and talked about it.") and "nor who said what" in text
    assert LINES["en"][9] in text and LINES["en"][10] not in text + one.state and max(one.author) == 9


def test_no_function_takes_a_persons_night_and_a_discussion():
    """The two that build what a model is given, and what they share, which takes neither."""
    takes = {name: set(inspect.signature(what).parameters) for name, what in vars(given).items() if inspect.isfunction(what)}
    assert "notebook" in takes["for_a_night"] and "talk" in takes["for_a_discussion"]
    assert [name for name, taken in takes.items() if {"notebook", "talk"} <= taken] == []


def test_neither_context_reaches_the_other(db, made_night):
    asks(db, ANNA, "What is a zibbledorf?", "A plonkwort of old.")
    talk = read_talk(db, talk_in(db, CLUB, (ANNA, BINA), said=[(0, "remark", "I fear the quagglewump.")]))
    night, discussion = for_a_night(Notebook(db, ANNA), "en", 13, made_night), for_a_discussion(talk, ("en",), made_night)
    assert "zibbledorf" in repr(night) and "plonkwort" in repr(night) and "quagglewump" not in repr(night)
    assert "quagglewump" in repr(discussion) and "zibbledorf" not in repr(discussion) and "plonkwort" not in repr(discussion)


@pytest.mark.xfail(reason="worker/notebook.py must have `answered`; until then tests/smaran_stand_ins.py stands in for it")
def test_the_notebook_itself_knows_every_answered_question():
    assert Notebook.answered.__module__ == Notebook.__module__
