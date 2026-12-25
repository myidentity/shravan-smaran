"""The making of cards by the worker's program: what is wanted is made once, whole or not at all, three tries at most."""

import asyncio
import json
import logging
import sqlite3

import pytest

from server.limits import Limits
from tests.made_talk import talk_in
from tests.smaran_stand_ins import CardModels, a_card, asks, cards, want_night
from tests.stand_in import refused, written
from tests.worker_stand_ins import ANNA, BINA, CHITRA, CLUB, club_in, play, purse_in, spend_everything
from worker.smaran import maker
from worker.smaran.maker import keep_making

NOT_CARDS = written("no cards")


@pytest.fixture
def db(tmp_path):
    return club_in(tmp_path)


@pytest.fixture
def work(tmp_path, made_night, db):
    """The worker's program from its start until `seconds` of the made-up clock are over. Gives the models."""

    def _work(models=None, seconds=30, purse=None):
        models = models or CardModels()

        async def _for_a_while():
            making = asyncio.create_task(keep_making(db, made_night, models, purse or purse_in(tmp_path)))
            await asyncio.sleep(seconds)
            assert not making.done()
            making.cancel()
            await asyncio.gather(making, return_exceptions=True)

        play(_for_a_while())
        return models

    return _work


def sets(db):
    return [tuple(row) for row in db.execute("SELECT state, tries FROM card_sets ORDER BY id")]


def held(db):
    """[(who, the card's line, its question in English, days, due)] of every copy."""
    sql = """SELECT person, line, question, days, due_at FROM held_cards JOIN cards ON cards.id = held_cards.card
             JOIN card_texts ON card_texts.card = cards.id AND language = 'en' ORDER BY held_cards.id"""
    return [tuple(row) for row in db.execute(sql)]


def test_the_cards_of_a_night_are_made_for_her_alone(db, work):
    want_night(db, BINA)
    models = work()
    assert sets(db) == [("made", 1)] and len(models.asked_to_write) == 1 and len(models.asked_to_check) == 4
    words = ("one", "two", "three", "four")
    assert held(db) == [(BINA, 5 + n, f"What did Shyam do at {word}?", None, None) for n, word in enumerate(words)]
    texts = db.execute("SELECT language, question, title, points FROM card_texts WHERE card = 1 ORDER BY language").fetchall()
    assert [row["language"] for row in texts] == ["en", "kn"]
    assert tuple(texts[0])[1:] == ("What did Shyam do at one?", "Shyam at one", "Shyam hid key 1 at one.\nShyam hid key 2 at one.")
    assert texts[1]["title"] == "ಶ್ಯಾಮ ಅ"


def test_the_cards_of_a_discussion_go_to_everybody_who_was_in_it(db, work):
    discussion = talk_in(db, CLUB, (ANNA, BINA))
    db.execute("INSERT INTO attendances VALUES (?, ?, 150, 151)", (discussion, CHITRA))
    models = work()
    assert [(who, line) for who, line, *_ in held(db)] == [(ANNA, 5), (BINA, 5), (CHITRA, 5), (ANNA, 6), (BINA, 6), (CHITRA, 6)]
    assert db.execute("SELECT count(*) FROM cards").fetchone()[0] == 2 and len(models.asked_to_write) == 1
    assert db.execute("SELECT count(DISTINCT number) FROM held_cards").fetchone()[0] == 6
    assert {row["language"] for row in db.execute("SELECT language FROM card_texts")} == {"en", "kn"}


def test_the_oldest_comes_first_and_one_at_a_time(db, work):
    for person, wanted_at in ((ANNA, 300), (BINA, 100), (CHITRA, 200)):
        want_night(db, person, wanted_at=wanted_at)
    under_way = []

    class Watched(CardModels):
        async def _write(self, **request):
            under_way.append(sets(db))
            await asyncio.sleep(5)
            return await super()._write(**request)

    work(Watched(), seconds=60)
    assert under_way == [
        [("wanted", 0), ("wanted", 1), ("wanted", 0)],  # and a try is counted before anything is asked
        [("wanted", 0), ("made", 1), ("wanted", 1)],
        [("wanted", 1), ("made", 1), ("made", 1)],
    ]
    assert [who for who, *_ in held(db)] == [BINA] * 4 + [CHITRA] * 4 + [ANNA] * 4


def test_what_is_wanted_while_the_worker_runs_is_seen_within_a_second(db, tmp_path, made_night):
    async def _walk():
        making = asyncio.create_task(keep_making(db, made_night, CardModels(), purse_in(tmp_path)))
        await asyncio.sleep(10)
        want_night(db, ANNA)
        await asyncio.sleep(1.1)
        assert sets(db) == [("made", 1)]
        making.cancel()

    play(_walk())


def test_one_that_fails_waits_for_the_next_start_and_the_third_time_was_the_last(db, work):
    want_night(db, ANNA)
    for tries, state in ((1, "late"), (2, "late"), (3, "failed")):
        models = work(CardModels([NOT_CARDS] * 4), seconds=300)
        assert sets(db) == [(state, tries)] and len(models.asked_to_write) == 2
    assert work().asked_to_write == [] and sets(db) == [("failed", 3)] and held(db) == []


def test_one_that_was_late_is_made_at_the_next_start(db, work):
    want_night(db, ANNA)
    work(CardModels(checks=[refused(429)] * 2))
    assert sets(db) == [("late", 1)] and held(db) == [], "of three good cards and a check that did not come, none is there"
    work()
    assert sets(db) == [("made", 2)] and len(held(db)) == 4


def test_at_the_limit_nothing_is_asked_and_it_is_tried_again_at_the_next_start(db, work, tmp_path):
    want_night(db, ANNA)
    assert work(purse=spend_everything(tmp_path)).everything_asked == "[][][]"
    assert sets(db) == [("late", 1)]


def test_when_all_are_dropped_none_came_and_that_is_no_failure(db, work):
    want_night(db, ANNA)
    work(CardModels(doubts={"Does that answer": 0.2}))
    assert sets(db) == [("none", 1)] and held(db) == []
    assert work().asked_to_write == []


def test_some_are_dropped_and_the_others_are_there(db, work):
    want_night(db, ANNA)
    work(CardModels([cards(*(a_card(n, words="another line" if n % 2 else None) for n in range(4)))]))
    assert [line for _, line, *_ in held(db)] == [5, 7] and sets(db) == [("made", 1)]


def test_the_cards_of_one_who_reads_english_are_there_in_kannada_too(db, work):
    """Whoever chooses another language at the door later finds their cards in it."""
    want_night(db, ANNA)
    work()
    assert {row["language"] for row in db.execute("SELECT language FROM card_texts")} == {"en", "kn"}


def test_a_program_that_is_killed_in_a_making_makes_it_at_the_next_start_and_once(db, work):
    class Slow(CardModels):
        async def _check(self, **request):
            if len(self.asked_to_check) == 3:
                await asyncio.sleep(1000)
            return await super()._check(**request)

    want_night(db, ANNA)
    work(Slow(), seconds=10)
    assert sets(db) == [("wanted", 1)] and held(db) == [] and db.execute("SELECT count(*) FROM cards").fetchone()[0] == 0
    work()
    work()
    assert sets(db) == [("made", 2)] and len(held(db)) == 4


def test_a_making_in_which_the_program_dies_three_times_has_failed(db, work):
    want_night(db, ANNA, tries=3)
    assert work().asked_to_write == [] and sets(db) == [("failed", 3)]


def test_nothing_is_there_twice_when_another_program_was_quicker(db, tmp_path, made_night):
    want_night(db, ANNA)

    class Overtaken(CardModels):
        async def _write(self, **request):
            db.execute("UPDATE card_sets SET tries = tries + 1")  # what another program does that begins the same
            return await super()._write(**request)

    play(maker.Sets(db, made_night, Overtaken(), purse_in(tmp_path)).next())
    assert held(db) == [] and sets(db) == [("wanted", 2)]


def test_a_set_is_written_whole_or_not_at_all(db, work):
    want_night(db, ANNA)
    db.execute("CREATE TRIGGER full BEFORE INSERT ON held_cards WHEN (SELECT count(*) FROM held_cards) = 2 BEGIN SELECT RAISE(ABORT, 'x'); END")
    work()
    assert sets(db) == [("late", 1)] and [db.execute(f"SELECT count(*) FROM {t}").fetchone()[0] for t in ("cards", "card_texts", "held_cards")] == [0, 0, 0]


def test_whoever_has_heard_no_line_has_nothing_to_remember(db, work):
    talk_in(db, CLUB, (ANNA, BINA), line=3)
    assert work().everything_asked == "[][][]" and sets(db) == [("none", 1)]


def test_a_private_question_and_a_remark_reach_neither_the_other_cards_nor_a_log(db, work, caplog):
    caplog.set_level(logging.DEBUG)
    asks(db, ANNA, "What is a zibbledorf?", "A plonkwort of old.")
    want_night(db, ANNA, wanted_at=1)
    talk_in(db, CLUB, (ANNA, BINA), said=[(0, "remark", "I fear the quagglewump.")])
    models = work(CardModels(checks=[refused(500)]))
    assert [state for state, _ in sets(db)] == ["made", "made"]
    night, discussion = (repr(asked) for asked in models.asked_to_write)
    assert "zibbledorf" in night and "plonkwort" in night and "quagglewump" not in night
    assert "quagglewump" in discussion and "zibbledorf" not in discussion and "plonkwort" not in discussion
    assert not any(word in repr(models.asked_to_check) for word in ("zibbledorf", "plonkwort", "quagglewump"))
    logged = [record.getMessage() for record in caplog.records]
    assert logged and not any(word in text for text in logged for word in ("zibbledorf", "plonkwort", "quagglewump", "Shyam"))


def test_nothing_that_goes_wrong_ends_the_making(db, work, monkeypatch, caplog):
    want_night(db, ANNA)
    whole, failures = maker.Shelf.next_set, [sqlite3.OperationalError("locked: zibbledorf")] * 3

    def broken(self):
        if failures:
            raise failures.pop()
        return whole(self)

    monkeypatch.setattr(maker.Shelf, "next_set", broken)
    work()
    assert sets(db) == [("made", 1)] and "OperationalError" in caplog.text and "zibbledorf" not in caplog.text


async def test_without_a_key_it_says_so_and_ends_alone(tmp_path, monkeypatch, caplog):
    monkeypatch.delenv("SARVAM_API_KEY", raising=False)
    await maker.make_cards(tmp_path / "club.db", 5.0, Limits())
    assert "could not begin" in caplog.text and not (tmp_path / "club.db").exists()


@pytest.mark.parametrize(("limits", "ends"), [(Limits(), "made"), (Limits(rupees_a_day=10, rupees_for_typing=10), "late")])
async def test_as_the_worker_starts_it_cards_are_paid_from_what_everybody_has_in_a_day(tmp_path, made_night, monkeypatch, db, limits, ends):
    want_night(db, BINA)
    monkeypatch.setenv("SARVAM_API_KEY", "a-made-up-key")
    monkeypatch.setattr(maker, "LEDGER", tmp_path / "ledger.jsonl")
    monkeypatch.setattr(maker, "Night", lambda: made_night)
    monkeypatch.setattr(maker, "AsyncSarvamAI", lambda api_subscription_key: CardModels())
    making = asyncio.create_task(maker.make_cards(tmp_path / "club.db", 5.0, limits))
    for _ in range(100):
        await asyncio.sleep(0.02)
        if sets(db)[0][0] != "wanted":
            break
    making.cancel()
    await asyncio.gather(making, return_exceptions=True)
    assert sets(db) == [(ends, 1)]
    rows = [json.loads(row) for row in (tmp_path / "ledger.jsonl").read_text().splitlines()] if ends == "made" else []
    assert {(row["whose"], row["mark"]) for row in rows} == ({("cards", None)} if rows else set())


async def test_as_the_worker_starts_it_nothing_is_asked_while_nothing_is_wanted(tmp_path, monkeypatch, caplog):
    monkeypatch.setenv("SARVAM_API_KEY", "a-made-up-key")
    monkeypatch.setattr(maker, "LEDGER", tmp_path / "ledger.jsonl")
    making = asyncio.create_task(maker.make_cards(tmp_path / "club.db", 5.0, Limits()))
    await asyncio.sleep(0.2)
    assert not making.done() and (tmp_path / "club.db").exists() and not (tmp_path / "ledger.jsonl").exists()
    making.cancel()
    await asyncio.gather(making, return_exceptions=True)
    assert making.cancelled() and caplog.text == ""
