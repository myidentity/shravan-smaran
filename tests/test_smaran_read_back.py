"""The other languages of a card, put back into English by a machine and held against the English they were made from."""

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
    async def _back(**answers):
        _back.models = CardModels(**answers)
        return await read_back(CARD, for_the_part(made_night), _back.models, purse_in(tmp_path))

    return _back


async def test_every_text_goes_back_into_english_and_is_held_against_the_english_it_was_made_from(back):
    rows = await back()
    assert [(row["part"], row["text"], row["back"]) for row in rows] == [
        ("question", "ಶ್ಯಾಮ ಏನು ಮಾಡಿದ ಅ?", "What did Shyam do at one?"),
        ("title", TITLE, "Shyam at one"),
        ("point", "ಶ್ಯಾಮ ಬಚ್ಚಿಟ್ಟ 1 ಅ.", "Shyam hid key 1 at one."),
        ("point", "ಶ್ಯಾಮ ಬಚ್ಚಿಟ್ಟ 2 ಅ.", "Shyam hid key 2 at one."),
    ]
    assert all((row["language"], row["same"], row["found"]) == ("kn", 0.9, False) for row in rows)
    asked = back.models.asked_to_read_back[0]
    assert asked["model"] == "sarvam-105b" and "Put the sentence you are given into English" in asked["messages"][0]["content"]
    assert 'In English: "Shyam at one" In English: "Shyam at one" Do both say the same' in back.models.questions[1]


@pytest.mark.parametrize("sure, found", [(0.5, False), (0.49, True)])
async def test_what_says_something_else_when_it_comes_back_is_found(back, sure, found):
    rows = await back(backs={TITLE: "Shyam wins a prize"}, doubts={"Shyam wins a prize": sure})
    assert [row["found"] for row in rows] == [False, found, False, False] and rows[1]["back"] == "Shyam wins a prize"


@pytest.mark.parametrize("bad", [refused(500), written(""), written("ಶ್ಯಾಮ"), written("Shyam at", finish="length")])
async def test_what_does_not_come_back_twice_is_found_too(back, bad):
    rows = await back(backs={TITLE: [bad, bad]})
    assert rows[1] == {"language": "kn", "part": "title", "text": TITLE, "back": None, "same": None, "found": True}
    assert not (await back(backs={TITLE: [bad, "Shyam at one"]}))[1]["found"]


async def test_a_refusal_ends_it(back):
    with pytest.raises(NotBilled):
        await back(backs={TITLE: refused(401)})
