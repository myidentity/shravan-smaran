"""The other languages of a card, put back into English by a machine and held against the English they were made from."""

from dataclasses import replace

import pytest

from book.cards import Card
from book.sarvam import NotBilled
from tests.smaran_stand_ins import CardModels, a_card
from tests.stand_in import refused, written
from tests.worker_stand_ins import purse_in
from worker.smaran.given import for_the_part
from worker.smaran.read_back import read_back

WHOLE = a_card(0)
CARD = Card(1, 5, WHOLE["question"], WHOLE["title"], WHOLE["points"])
TITLE = "ಶ್ಯಾಮ ಅ"


@pytest.fixture
def back(tmp_path, made_night):
    async def _back(card=CARD, **answers):
        _back.models = CardModels(**answers)
        return await read_back(card, for_the_part(made_night), made_night, _back.models, purse_in(tmp_path))

    return _back


async def test_every_text_goes_back_into_english_and_is_held_against_the_english_it_was_made_from(back):
    rows = await back()
    assert [(row["part"], row["text"], row["back"]) for row in rows] == [
        ("question", "ಶ್ಯಾಮ ಏನು ಮಾಡಿದ ಅ?", "What did Shyam do at one?"),
        ("title", TITLE, "Shyam at one"),
        ("point", "ಶ್ಯಾಮ ಬಚ್ಚಿಟ್ಟ 1 ಅ.", "Shyam hid key 1 at one."),
        ("point", "ಶ್ಯಾಮ ಬಚ್ಚಿಟ್ಟ 2 ಅ.", "Shyam hid key 2 at one."),
    ]
    assert all((row["language"], row["same"], row["found"]) == ("kn", 1.0, False) for row in rows)


async def test_what_comes_back_in_other_words_is_asked_about_a_question_as_a_question(back):
    await back(backs={"ಶ್ಯಾಮ ಏನು ಮಾಡಿದ ಅ?": "At one, what did Shyam do?", TITLE: "At one, Shyam"})
    assert back.models.questions[0].endswith('In English: "At one, what did Shyam do?" Do both ask the same thing, about the same person?')
    assert 'In English: "Shyam at one" In English: "At one, Shyam" Do both say the same' in back.models.questions[1]


async def test_its_meaning_is_asked_for_in_english_and_not_its_sound_in_english_letters(back):
    """Asked to write every word in the Latin script, the model gave "Shyamana tayi avana seveyannu hege nodidalu?" """
    await back()
    asked = back.models.asked_to_read_back[0]
    assert asked["model"] == "sarvam-105b" and asked["messages"][1] == {"role": "user", "content": "ಶ್ಯಾಮ ಏನು ಮಾಡಿದ ಅ?"}
    task = asked["messages"][0]["content"]
    assert "in Kannada" in task and "Say in English what it means" in task and "Latin" not in task
    assert task.endswith("The words in it: ಶ್ಯಾಮ್ = Shyam.")


async def test_the_books_words_in_it_are_told_so_that_a_sin_is_no_poor_man(back):
    sin = {"en": "One should be ashamed to commit sin.", "kn": "ಪಾಪ ಮಾಡಲು ನಾಚಿಕೆಪಡಬೇಕು."}
    await back(replace(CARD, points=[sin]), backs={sin["kn"]: sin["en"]})
    assert back.models.asked_to_read_back[2]["messages"][0]["content"].endswith("The words in it: ನಾಚಿಕೆ = shame, ನಾಚಿಕೆಪಡು = ashamed, ಪಾಪ ಮಾಡು = commit sin.")


@pytest.mark.parametrize("sure, found", [(0.25, False), (0.24, True)])
async def test_a_question_is_found_from_another_number_on_which_was_measured_for_questions(back, sure, found):
    rows = await back(backs={"ಶ್ಯಾಮ ಏನು ಮಾಡಿದ ಅ?": "What did Shyam's mother do?"}, doubts={"What did Shyam's mother do?": sure})
    assert [row["found"] for row in rows] == [found, False, False, False]


@pytest.mark.parametrize("sure, found", [(0.5, False), (0.49, True)])
async def test_what_says_something_else_when_it_comes_back_is_found(back, sure, found):
    rows = await back(backs={TITLE: "Shyam wins a prize"}, doubts={"Shyam wins a prize": sure})
    assert [row["found"] for row in rows] == [False, found, False, False] and rows[1]["back"] == "Shyam wins a prize"


async def test_what_comes_back_word_for_word_is_the_same_and_no_model_is_asked(back):
    """Of "Banyan tree rounds" and "Banyan tree rounds" the check said 0.29: it is made for sentences about people."""
    rows = await back(backs={TITLE: "shyam at one."}, doubts={"Shyam at one": 0.29, "shyam at one": 0.29})
    assert (rows[1]["same"], rows[1]["found"]) == (1.0, False)
    assert not [asked for asked in back.models.questions if "hyam at one" in asked]
    rows = await back(backs={TITLE: "Shyam at two"}, doubts={"Shyam at two": 0.29})
    assert rows[1]["found"], "another word is another title"


@pytest.mark.parametrize("bad", [refused(500), written(""), written("ಶ್ಯಾಮ"), written("Shyam at", finish="length")])
async def test_what_does_not_come_back_twice_is_found_too(back, bad):
    rows = await back(backs={TITLE: [bad, bad]})
    assert rows[1] == {"language": "kn", "part": "title", "text": TITLE, "back": None, "same": None, "found": True}
    assert not (await back(backs={TITLE: [bad, "Shyam at one"]}))[1]["found"]


async def test_a_refusal_ends_it(back):
    with pytest.raises(NotBilled):
        await back(backs={TITLE: refused(401)})
