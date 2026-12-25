"""The voice of one side of a card: made at the first press, kept in a file for the app's own user only."""

import asyncio
import json
import logging
import stat

import pytest

from book.ledger import Ledger
from book.sound import decode
from server.db import open_db
from server.smaran.sound import file_of
from tests.server_web import running
from tests.smaran_cards import ENGLISH, card_in, set_in
from tests.smaran_stand_ins import CardModels, want_night
from tests.stand_in import refused, spoken, wav_bytes
from tests.test_smaran_shown import QUICK, sound_of
from tests.worker_stand_ins import ANNA, BINA, club_in, purse_in, spend_everything
from worker.smaran import maker
from worker.smaran.voices import Voices


@pytest.fixture
def db(tmp_path):
    db = club_in(tmp_path)
    card_in(db, set_in(db, ANNA), (ANNA,))
    return db


def want(db, side="idea", language="en", word="a-long-word"):
    sql = "INSERT INTO card_sounds (card, side, language, word) VALUES (1, ?, ?, ?)"
    db.execute(sql, (side, language, word))


def states(db):
    return [row["state"] for row in db.execute("SELECT state FROM card_sounds ORDER BY rowid")]


@pytest.fixture
def make(db, tmp_path):
    async def _make(*voices, purse=None):
        models = CardModels(voices=voices)
        assert await Voices(db, models, purse or purse_in(tmp_path)).next()
        return models

    return _make


@pytest.mark.parametrize(
    "side, language, said, code",
    [
        ("question", "en", "Where did Shyam hide the key?", "en-IN"),
        ("idea", "en", "A hidden key. Shyam hid the key. The mat lay over the key.", "en-IN"),
        ("idea", "kn", "ಬಚ್ಚಿಟ್ಟ ಕೀಲಿ. ಶ್ಯಾಮ ಕೀಲಿಯನ್ನು ಬಚ್ಚಿಟ್ಟ. ಚಾಪೆ ಕೀಲಿಯ ಮೇಲಿತ್ತು.", "kn-IN"),
    ],
)
async def test_svaram_says_the_question_or_the_title_and_the_short_lines(db, make, side, language, said, code):
    want(db, side, language)
    [asked] = (await make()).asked_to_say
    assert (asked["text"], asked["language_code"]) == (said, code)
    assert (asked["model"], asked["speaker"]) == ("bulbul:v4-flash", "aparna_en_companion")
    assert states(db) == ["made"]


async def test_the_file_can_be_played_and_only_the_apps_own_user_can_read_it(db, make):
    want(db)
    await make(spoken(wav_bytes(seconds=1.5)))
    file = file_of(db, "a-long-word")
    assert 1.4 < len(decode(file)) / 24_000 < 1.7
    assert (stat.S_IMODE(file.stat().st_mode), stat.S_IMODE(file.parent.stat().st_mode)) == (0o600, 0o700)
    assert [path.name for path in file.parent.iterdir()] == ["a-long-word.m4a"]


async def test_it_costs_what_its_letters_cost_and_nothing_is_made_twice(db, make, tmp_path):
    want(db, "question")
    await make()
    assert Ledger(tmp_path / "ledger.jsonl").spent() == pytest.approx(len(ENGLISH["question"]) * 2 / 1000)
    assert not await Voices(db, CardModels(), purse_in(tmp_path)).next()


@pytest.mark.parametrize("answer", [refused(400), refused(500), spoken(b"no sound"), spoken(b"")])
async def test_a_voice_that_does_not_come_has_failed_and_leaves_no_file(db, make, answer):
    want(db)
    await make(answer)
    assert states(db) == ["failed"] and not file_of(db, "a-long-word").exists()


async def test_at_the_limit_nothing_is_said(db, make, tmp_path):
    want(db)
    assert (await make(purse=spend_everything(tmp_path))).asked_to_say == [] and states(db) == ["failed"]


async def test_no_word_of_a_card_is_in_a_log(db, make, caplog):
    caplog.set_level(logging.DEBUG)
    want(db)
    want(db, "question", word="another-word")
    await make(refused(500))
    await make()
    logged = "".join(record.getMessage() for record in caplog.records if record.name != "asyncio")
    assert "card" in logged and not any(word in logged for word in ("Shyam", "key", "a-long-word", "another-word"))


async def test_a_voice_does_not_wait_for_the_cards_of_somebody_else(db, tmp_path, made_night, monkeypatch):
    class NeverDone(CardModels):
        async def _write(self, **request):
            await asyncio.Event().wait()

    monkeypatch.setattr(maker, "LOOKS_EVERY", 0.02)
    want_night(db, BINA)
    making = asyncio.create_task(maker.keep_making(db, made_night, NeverDone(), purse_in(tmp_path)))
    await asyncio.sleep(0.05)
    want(db)
    async with asyncio.timeout(3):
        while states(db) == ["wanted"]:
            await asyncio.sleep(0.02)
    assert states(db) == ["made"]
    assert tuple(db.execute("SELECT state, tries FROM card_sets WHERE person = ?", (BINA,)).fetchone()) == ("wanted", 1)
    making.cancel()


async def test_from_the_press_to_the_sound_on_the_page(tmp_path, made_night):
    """The real server, and the making beside it: two programs that know only the store."""
    async with running(tmp_path, made_night, times=QUICK) as server:
        one = await server.browser()
        await one.hello()
        await one.press("language", code="en")
        db, models = open_db(server.db_path), CardModels()
        _, copies = card_in(db, set_in(db, one.id), (one.id,))
        making = asyncio.create_task(maker.keep_making(db, made_night, models, purse_in(tmp_path)))
        await one.press("cards")
        await one.press("read_card", card=copies[one.id], side="idea")
        async with server.http.get(server.address + await sound_of(one)) as answer:
            assert answer.status == 200 and b"ftyp" in (await answer.read())[:16]
        making.cancel()
        assert len(models.asked_to_say) == 1 and json.dumps(one.told).count("/card-sound/") >= 1
