"""The writing of cards: the shape that is asked for, what counts as whole, and what is asked for once more."""

import json

import pytest

from book.sarvam import NotBilled, Plain
from tests.smaran_stand_ins import CardModels, a_card, cards
from tests.stand_in import refused, written
from tests.worker_stand_ins import ANNA, BINA, club_in, purse_in, spend_everything
from worker.asking import OutOfMoney
from worker.notebook import Notebook
from worker.smaran.given import for_a_night
from worker.smaran.written import cards_for


@pytest.fixture
def write(tmp_path, made_night):
    """Writes the cards of a night with these stand-ins, and gives the cards."""
    db = club_in(tmp_path)

    async def _write(*writings, language="kn", purse=None):
        models, person = CardModels(writings), BINA if language == "kn" else ANNA
        given = for_a_night(Notebook(db, person), language, 13, made_night)
        _write.models = models
        return await cards_for(given, models, purse or purse_in(tmp_path))

    return _write


FOUR = [a_card(n) for n in range(4)]


def otherwise(**other):
    """Four cards, of which the third is otherwise in these parts."""
    return cards(*FOUR[:2], FOUR[2] | other, FOUR[3])


async def test_cards_are_asked_for_in_their_shape_and_read(write):
    made = await write(cards(*FOUR))
    [asked] = write.models.asked_to_write
    shape = asked["response_format"]["json_schema"]["schema"]["properties"]["cards"]
    assert (shape["minItems"], shape["maxItems"], asked["max_tokens"]) == (4, 4, 2600)
    parts = shape["items"]["properties"]
    assert list(parts) == ["question", "title", "points", "quote"] and list(parts["title"]["properties"]) == ["en", "kn"]
    assert (parts["points"]["minItems"], parts["points"]["maxItems"]) == (2, 3)
    assert {name: one["type"] for name, one in parts["quote"]["properties"].items()} == {"line": "integer", "words": "string"}
    assert asked["reasoning_effort"] is None and asked["model"] == "sarvam-105b-conversations"
    assert [card.question["en"] for card in made] == [card["question"]["en"] for card in FOUR]
    assert (made[1].line, made[1].title["kn"], len(made[1].points)) == (6, "ಶ್ಯಾಮ ಆ", 2)


KANNADA_IN_ENGLISH = {"en": "ಶ್ಯಾಮ", "kn": "ಶ್ಯಾಮ"}
MISSING = [
    written("Here are the cards."),
    written("[]"),
    written('{"cards": [1, 2, 3, 4]}'),
    written("{}", finish="length"),
    cards(*FOUR[:3]),
    otherwise(title={"en": "A key"}),
    otherwise(title={"en": "A key", "kn": " "}),
    otherwise(title={"en": "A key", "kn": "A key"}),
    otherwise(title={"en": "A key", "kn": "कील"}),
    otherwise(question=KANNADA_IN_ENGLISH),
    otherwise(points=[{"en": "Shyam hid it.", "kn": "ಶ್ಯಾಮ ಬಚ್ಚಿಟ್ಟ."}]),
    otherwise(points=[{"en": "Shyam hid it.", "kn": "ಶ್ಯಾಮ ಬಚ್ಚಿಟ್ಟ."}, KANNADA_IN_ENGLISH]),
    otherwise(points="Shyam hid it."),
    otherwise(quote={"line": "5", "words": "ओळ 5"}),
    otherwise(quote={"line": 5}),
]


@pytest.mark.parametrize("first", MISSING)
async def test_what_is_missing_or_not_in_its_script_is_asked_for_once_more(write, first):
    assert len(await write(first, cards(*FOUR))) == 4
    assert len(write.models.asked_to_write) == 2
    assert write.models.asked_to_write[0] == write.models.asked_to_write[1]


async def test_missing_twice_the_making_has_failed(write):
    with pytest.raises(Plain):
        await write(MISSING[0], MISSING[7], cards(*FOUR))
    assert len(write.models.asked_to_write) == 2


async def test_a_request_that_broke_off_is_sent_once_more_and_a_refused_one_is_not(write):
    assert len(await write(refused(500))) == 4
    with pytest.raises(NotBilled):
        await write(refused(429), refused(429))
    assert len(write.models.asked_to_write) == 2


async def test_nothing_is_asked_when_the_money_is_spent(write, tmp_path):
    with pytest.raises(OutOfMoney):
        await write(purse=spend_everything(tmp_path))
    assert write.models.asked_to_write == []


async def test_a_line_break_or_a_run_of_spaces_in_a_text_is_one_space(write):
    made = await write(otherwise(points=[{"en": "Shyam\nhid  it.", "kn": "ಶ್ಯಾಮ\nಬಚ್ಚಿಟ್ಟ."}] * 2))
    assert made[2].points[0] == {"en": "Shyam hid it.", "kn": "ಶ್ಯಾಮ ಬಚ್ಚಿಟ್ಟ."}


YOURS = {"en": "A key for your mother", "kn": "ಕೀಲಿ"}


async def test_a_mother_who_is_ours_or_the_readers_is_written_once_more(write):
    assert len(await write(otherwise(title=YOURS), cards(*FOUR))) == 4
    first, second = write.models.asked_to_write
    *before, answer, fault = second["messages"]
    assert before == first["messages"] and json.loads(answer["content"])["cards"][2]["title"] == YOURS
    assert 'You wrote "your mother"' in fault["content"] and "in English and Kannada" in fault["content"]


async def test_a_card_that_still_calls_her_so_is_left_out_and_the_others_stay(write):
    made = await write(otherwise(title=YOURS), otherwise(points=[{"en": "Shyam hid it.", "kn": "ನಿನ್ನ ತಾಯಿ ನಕ್ಕಳು."}] * 2))
    assert [card.line for card in made] == [5, 6, 8] and len(write.models.asked_to_write) == 2


async def test_cards_in_english_alone_need_no_other_language(write):
    made = await write(cards(*(a_card(n, ("en",)) for n in range(4))), language="en")
    assert made[0].title == {"en": "Shyam at one"}
