"""One side of a card, said aloud and kept as a file: whole, or not at all."""

import logging

import pytest

from book.ledger import Ledger
from book.sound import decode
from tests.smaran_stand_ins import CardModels
from tests.stand_in import refused, spoken, wav_bytes
from tests.worker_stand_ins import purse_in, spend_everything
from worker.asking import OutOfMoney
from worker.smaran.voices import say_into

FRONT = {"en": "Where did Shyam hide the key?", "kn": "ಶ್ಯಾಮ ಕೀಲಿಯನ್ನು ಎಲ್ಲಿ ಬಚ್ಚಿಟ್ಟ?"}


@pytest.fixture
def say(tmp_path):
    async def _say(*voices, language="en", purse=None):
        _say.models, _say.path = CardModels(voices=voices), tmp_path / "sounds" / language / "card-1-front.m4a"
        await say_into(_say.path, FRONT[language], language, _say.models, purse or purse_in(tmp_path))
        return _say.path

    return _say


@pytest.mark.parametrize("language", FRONT)
async def test_svaram_says_it_in_the_voice_of_the_book_and_the_file_can_be_played(say, language):
    path = await say(spoken(wav_bytes(seconds=1.5)), language=language)
    [asked] = say.models.asked_to_say
    assert (asked["text"], asked["language_code"]) == (FRONT[language], f"{language}-IN")
    assert (asked["model"], asked["speaker"]) == ("bulbul:v4-flash", "aparna_en_companion")
    assert 1.4 < len(decode(path)) / 24_000 < 1.7 and [one.name for one in path.parent.iterdir()] == [path.name]


async def test_it_costs_what_its_letters_cost(say, tmp_path):
    await say()
    assert Ledger(tmp_path / "ledger.jsonl").spent() == pytest.approx(len(FRONT["en"]) * 2 / 1000)


@pytest.mark.parametrize("answer", [refused(400), refused(500), spoken(b"no sound"), spoken(b"")])
async def test_a_voice_that_does_not_come_leaves_no_file(say, answer):
    with pytest.raises(Exception):  # noqa: B017  whatever it is: the command says that this one is missing
        await say(answer)
    assert not say.path.exists() and not list(say.path.parent.glob("half-*"))


async def test_at_the_limit_nothing_is_said(say, tmp_path):
    with pytest.raises(OutOfMoney):
        await say(purse=spend_everything(tmp_path))
    assert say.models.asked_to_say == [] and not say.path.exists()


async def test_no_word_of_it_is_in_a_log(say, caplog):
    caplog.set_level(logging.DEBUG)
    await say()
    assert not any("Shyam" in record.getMessage() for record in caplog.records)
