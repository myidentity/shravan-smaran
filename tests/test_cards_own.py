"""What somebody asked comes back as a card of theirs, alone and in a club: which answers make one, on which day, in which language, and for whom."""

import re
from pathlib import Path

import pytest

from book.cards import SIDES
from server.moves import Refused
from tests.made_night import LINES
from tests.server_cards import NIGHT, MadeCards, again, moment, stored_question
from worker.smaran.own import read_aloud

WHERE = "Where is the key?"


@pytest.fixture(params=["alone", "in a club"])
def made(request, tmp_path, made_night):
    return MadeCards(tmp_path, made_night, alone=request.param == "alone")


def own(made, person=None):
    return [card for card in made.shown(person)["cards"] if card["from"] == "own"]


def the_next_day(made, person=None):
    """The cards of the night go away; it is tomorrow, and the server looks."""
    person = person or made.her
    for number in made.numbers(person):
        made.cards.remembered(person, number)
    made.days_pass(1)
    made.cards.look(person)


# Which answers


def test_a_line_before_the_part_is_not_shown_and_where_it_was_all_there_is_no_card(made):
    """Lines 1 to 3 are the story so far: an answer may rest on one, and nobody has read them in the app."""
    made.ask("Where was the well?", answer="Behind the house.", line=1, way="eye")
    made.ask("Who drank from it?", answer="", kind="line", line=2, way="eye")
    made.finish()
    the_next_day(made)
    (card,) = own(made)
    assert (card["question"], card["answer"], card["quote"]) == ("Where was the well?", "Behind the house.", None)
    word = card["sounds"]["back"].split("/")[2]
    assert read_aloud(made.store.db, made.night, word, "back")[1] == "Behind the house."


@pytest.mark.parametrize("how", [{"way": "eye"}, {"way": "ear", "typed": 7}])
def test_what_was_answered_in_writing_comes_the_day_after_with_its_answer_and_the_books_sentence(made, how):
    number = made.ask(WHERE, answer="Under the mat.", line=5, **how)
    made.finish()
    assert own(made) == [] and made.questions() == ["Where did Shyam hide the key?", "What did the rain do that night?", "What was the key for?"]
    the_next_day(made)
    (card,) = own(made)
    word = stored_question(made.store.db, number).card_word
    assert card == {
        "number": card["number"], "from": "own", "book": "shyamchi_aai", "new": True, "drawing": "bird", "asked": {"days": 1, "weekday": 4}, "question": WHERE,
        "answer": "Under the mat.", "quote": LINES["en"][5], "back_in": 3, "sounds": {side: f"/said/{word}/{side}" for side in SIDES},
    }  # fmt: skip
    assert len(word) > 40 and card["number"] != number, "nothing that a page is told finds the question in the store"


def test_where_the_books_line_was_the_whole_answer_it_is_the_whole_card(made):
    made.ask(WHERE, kind="line", answer="", line=5)
    made.finish()
    the_next_day(made)
    (card,) = own(made)
    assert (card["answer"], card["quote"]) == ("", LINES["en"][5])


def test_an_answer_without_a_line_of_the_book_has_none_on_the_card(made):
    made.ask("What does brass mean?", answer="A metal.", line=None)
    made.finish()
    the_next_day(made)
    assert [(card["answer"], card["quote"]) for card in own(made)] == [("A metal.", None)]


@pytest.mark.parametrize("kind", ["not_told", "not_heard", "held", "no_check", None])
@pytest.mark.parametrize("way", ["ear", "eye"])
def test_a_fixed_sentence_makes_no_card_and_is_not_asked_again(made, kind, way):
    made.ask(WHERE, kind=kind, answer="The book hasn’t told that so far.", way=way)
    made.finish()
    made.cards.ask_again(made.her, print)
    the_next_day(made)
    assert own(made) == [] and len(made.rows()) == 3 and made.written.again == []


def test_what_was_asked_in_a_talk_makes_no_card(made):
    db = made.store.db
    db.execute("INSERT INTO discussions (id, number, club, asked_by, line, opened_at) VALUES (1, 11, 1, ?, 13, 0)", (made.her,))
    for kind, english in (("question", WHERE), ("answer", "Under the mat.")):
        db.execute("INSERT INTO said (discussion, person, kind, english, said_at) VALUES (1, ?, ?, ?, 0)", (made.her, kind, english))
    made.finish()
    the_next_day(made)
    assert own(made) == [] and len(made.rows()) == 3


# On which day


def test_it_never_comes_on_the_evening_of_the_three_also_when_it_was_asked_days_before(made):
    made.ask(WHERE)
    made.days_pass(5)
    made.finish()
    assert own(made) == [] and made.rows()[-1].due == made.day(1)
    for number in made.numbers():
        made.cards.remembered(made.her, number)
    assert made.shown()["next"] == 1, "tomorrow, and not in three days"
    made.days_pass(1)
    assert [card["asked"] for card in own(made)] == [{"days": 6, "weekday": 4}]


def test_what_is_asked_after_the_end_comes_the_day_after_it_was_asked(made):
    made.finish()
    made.days_pass(2)
    made.ask(WHERE)
    made.cards.look(made.her)
    assert own(made) == [] and made.rows()[-1].due == made.day(1)
    made.days_pass(1)
    assert [card["asked"] for card in own(made)] == [{"days": 1, "weekday": 6}]


@pytest.mark.parametrize(("asked", "days", "weekday"), [("2027-01-15T23:59", 1, 4), ("2027-01-16T00:00", 0, 5), ("2027-01-16T04:59", 0, 5)])
def test_the_day_it_was_asked_is_the_date_in_india(made, asked, days, weekday):
    made.clock.now = moment("2027-01-10T12:00")
    made.finish()
    made.clock.now = moment(asked)
    made.ask(WHERE)
    made.clock.now = moment("2027-01-16T12:00")
    made.cards.look(made.her)
    told = [card["asked"] for card in own(made)]
    assert told == ([{"days": days, "weekday": weekday}] if days else [])


def test_whoever_has_not_finished_has_no_card_of_a_question(made):
    made.ask(WHERE)
    made.days_pass(3)
    made.cards.look(made.her)
    made.cards.ask_again(made.her, print)
    assert made.rows() == [] and made.shown()["finished"] is False


def test_it_climbs_the_same_ladder(made):
    made.ask(WHERE)
    made.finish()
    the_next_day(made)
    for days in (3, 7, 16, 35, 35):
        (card,) = own(made)
        assert card["back_in"] == days
        made.cards.remembered(made.her, card["number"])
        assert own(made) == []
        made.days_pass(days)
        made.store.write("UPDATE my_cards SET due = '9999-01-01' WHERE card IS NOT NULL")
        made.again()


# In which language


def test_it_is_shown_only_while_they_read_in_the_language_of_its_answer(made):
    made.ask(WHERE)
    made.finish()
    the_next_day(made)
    number = own(made)[0]["number"]
    made.store.set_language(made.her, "kn")
    assert own(made) == [] and made.cards.summary(made.her) == {"has": True, "today": False}
    assert made.shown()["next"] == 2, "what they cannot be shown is not the next one"
    with pytest.raises(Refused):
        made.cards.remembered(made.her, number)
    made.store.set_language(made.her, "en")
    assert [card["number"] for card in own(made)] == [number]


def test_one_in_another_language_takes_no_place_of_the_five(made):
    for number in range(4):
        made.ask(f"ಪ್ರಶ್ನೆ {number}?", language="kn")
    for number in range(6):
        made.ask(f"Question {number}?")
    made.finish()
    the_next_day(made)
    assert made.questions() == [f"Question {number}?" for number in range(5)]


# The same words twice


@pytest.mark.parametrize("second", [WHERE, "where is the key", "  WHERE is  the key ??", "Where is the key!", "Where’s the key?"])
def test_the_same_words_but_for_spaces_marks_and_capitals_are_one_card_with_the_newer_answer(made, second):
    made.ask(WHERE, answer="Under the mat.")
    made.ask(second, answer="In the well.")
    made.finish()
    the_next_day(made)
    assert [card["answer"] for card in own(made)] == (["In the well."] if "’" not in second else ["Under the mat.", "In the well."])


def test_a_sign_of_a_kannada_letter_is_no_mark(made):
    for words in ("ಕೀಲಿ ಎಲ್ಲಿ?", "ಕಲ ಎಲ್ಲ?"):
        made.ask(words, language="kn")
    made.store.set_language(made.her, "kn")
    made.finish()
    the_next_day(made)
    assert len(own(made)) == 2


def test_the_same_words_in_two_languages_are_two_cards(made):
    made.ask("Shyam?", language="en")
    made.ask("Shyam?", language="kn")
    made.finish()
    assert len(made.rows()) == 5


def test_asked_anew_the_card_keeps_its_place_on_the_ladder_and_has_the_newer_answer_from_the_next_day_on(made):
    made.ask(WHERE, answer="Under the mat.")
    made.finish()
    the_next_day(made)
    number = own(made)[0]["number"]
    made.cards.remembered(made.her, number)
    made.days_pass(3)
    made.ask("where is the key", answer="In the well.")
    made.cards.look(made.her)
    (card,) = own(made)
    assert (card["number"], card["answer"], card["back_in"], card["asked"]["days"]) == (number, "Under the mat.", 7, 4), "asked a moment ago: not yet"
    made.cards.not_today(made.her)
    made.days_pass(1)
    made.cards.look(made.her)
    (card,) = own(made)
    assert (card["number"], card["answer"], card["back_in"], card["asked"]["days"]) == (number, "In the well.", 7, 1)
    assert card["sounds"]["front"] and card["new"] is False


def test_a_newer_one_without_an_answer_takes_nothing_away(made):
    made.ask(WHERE)
    made.ask(WHERE, kind="held", answer="We haven’t come to that yet.")
    made.finish()
    the_next_day(made)
    assert [card["answer"] for card in own(made)] == ["Under the mat."]


# Whose it is


def test_nobody_sees_or_presses_what_another_asked(made):
    other = made.somebody()
    made.ask(WHERE)
    made.finish()
    made.finish(other)
    the_next_day(made)
    made.cards.look(other)
    assert [card["question"] for card in own(made)] == [WHERE] and own(made, other) == []
    assert [row.card for row in made.rows(other)] == NIGHT
    with pytest.raises(Refused):
        made.cards.forgot(other, own(made)[0]["number"])


def test_none_of_her_words_stands_in_the_table_of_cards(made):
    made.ask("What is a zibbledorf?", answer="A zibbledorf is a well.")
    made.finish()
    the_next_day(made)
    assert "zibbledorf" in str(made.shown()) and "zibbledorf" not in str(made.rows())


def test_only_the_notebook_of_one_person_reads_the_table_of_questions():
    """That no code of the server's names it: `test_server_moves.py`."""
    names_it = re.compile(r"\b(?:FROM|JOIN|INTO|UPDATE)\s+questions\b", re.IGNORECASE)
    assert [str(path) for path in Path("worker").rglob("*.py") if names_it.search(path.read_text(encoding="utf-8"))] == ["worker/notebook.py"]


# Answered aloud


def test_an_answer_that_was_given_aloud_is_on_no_card(made):
    made.ask(WHERE, way="ear", answer="She had been clinging to her.")
    made.finish()
    the_next_day(made)
    assert own(made) == [] and len(made.rows()) == 3


def test_it_is_asked_again_after_the_end_and_the_card_shows_what_came_then(made):
    number = made.ask(WHERE, way="ear", answer="She had been clinging to her.")
    made.cards.ask_again(made.her, print)
    assert made.written.again == [], "not before the end"
    made.finish()
    made.cards.ask_again(made.her, print)
    assert made.written.again == [(made.her, [number])]
    again(made.store.db, number, again="answer", again_text="Under the mat.", again_line=5)
    the_next_day(made)
    assert [(card["question"], card["answer"], card["quote"]) for card in own(made)] == [(WHERE, "Under the mat.", LINES["en"][5])]


def test_one_whose_new_answer_comes_a_day_later_is_there_the_same_day(made):
    number = made.ask(WHERE, way="ear")
    made.finish()
    the_next_day(made)
    made.cards.ask_again(made.her, print)
    again(made.store.db, number, again="line", again_text="", again_line=5)
    made.cards.look(made.her)
    assert [(card["answer"], card["quote"], card["asked"]["days"]) for card in own(made)] == [("", LINES["en"][5], 1)]


@pytest.mark.parametrize("came", ["begun", "none"])
def test_where_nothing_came_there_is_no_card_and_it_is_never_asked_a_second_time(made, came):
    number = made.ask(WHERE, way="ear")
    made.finish()
    made.cards.ask_again(made.her, print)
    again(made.store.db, number, again=came)
    for _ in range(3):
        the_next_day(made)
        made.again()
        made.cards.ask_again(made.her, print)
        assert own(made) == []
    assert len(made.written.again) == 1


def test_five_are_asked_again_in_a_day_at_most_also_when_the_server_starts_anew(made):
    asked = [made.ask(f"Question {number}?", way="ear") for number in range(12)]
    made.finish()
    for first in (0, 5, 10):
        for _ in range(3):
            made.again()
            made.cards.look(made.her)
            made.cards.ask_again(made.her, print)
            for number in made.written.again[-1][1]:
                again(made.store.db, number, again="none")
        assert [number for _, numbers in made.written.again for number in numbers] == asked[: first + 5]
        made.days_pass(1)


def test_what_had_not_been_begun_when_the_server_stopped_is_asked_after_it_and_counts_once(made):
    asked = [made.ask(f"Question {number}?", way="ear") for number in range(7)]
    made.finish()
    made.cards.ask_again(made.her, print)
    again(made.store.db, asked[0], again="answer", again_text="Yes.")
    made.again()
    made.cards.ask_again(made.her, print)
    assert made.written.again[-1] == (made.her, asked[1:5])
    made.days_pass(1)
    made.cards.ask_again(made.her, print)
    assert made.written.again[-1] == (made.her, asked[1:6])


def test_of_the_same_words_only_the_newest_is_asked_again(made):
    made.ask(WHERE, way="ear")
    newer = made.ask("where is the key", way="ear")
    made.ask("Who hid it?", way="ear")
    made.ask("Who hid it?", way="eye")
    made.finish()
    made.cards.ask_again(made.her, print)
    assert made.written.again == [(made.her, [newer])]


def test_what_is_asked_again_does_not_take_a_second_card_for_the_same_words(made):
    made.ask(WHERE, answer="Under the mat.")
    made.finish()
    the_next_day(made)
    number = own(made)[0]["number"]
    made.cards.remembered(made.her, number)
    aloud = made.ask(WHERE, way="ear")
    made.cards.ask_again(made.her, print)
    again(made.store.db, aloud, again="answer", again_text="In a pocket.", again_line=None)
    made.days_pass(3)
    made.cards.look(made.her)
    assert [(card["number"], card["answer"], card["back_in"]) for card in own(made)] == [(number, "In a pocket.", 7)]


# Read aloud


def test_when_the_reading_aloud_of_the_day_is_used_up_only_the_sound_of_her_own_ends(made):
    made.ask(WHERE)
    made.finish()
    made.days_pass(1)
    made.written.used_up = "talk"
    told = made.shown()
    assert told["aloud"] is False
    assert [card["sounds"]["front"] for card in told["cards"]] == ["/card-sound/en/1/front.m4a", None, None, None]
    assert [card["question"] for card in own(made)] == [WHERE] and own(made)[0]["sounds"] == {"front": None, "back": None}
    assert own(made)[0]["answer"] == "Under the mat."


def test_it_is_asked_for_whom_the_reading_aloud_is_paid(made):
    asked = []
    made.written.over = lambda whose: asked.append(whose)
    made.finish()
    made.shown()
    (whose,) = asked
    assert whose.room.endswith(f"-own-{made.her}") and (whose.club is None) == made.alone
