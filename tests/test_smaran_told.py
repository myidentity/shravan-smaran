"""When a page is told its cards: at each press of hers, and when something on them has changed. Never because of others."""

import asyncio

import pytest

from server.app import CARDS
from server.db import open_db
from tests.server_club import Clock
from tests.server_web import running
from tests.smaran_cards import card_in, set_in
from tests.test_server_watch import QUICK, finished

UNTIL_LIVE_KNOWS = pytest.mark.xfail(reason="server/live.py must compare the cards without the clock, and ask from where she presses")


@UNTIL_LIVE_KNOWS
async def test_what_the_worker_writes_about_others_is_no_news_on_a_page_whose_card_waits(tmp_path, made_night):
    async with running(tmp_path, made_night, times=QUICK) as server:
        one, db = await finished(server), open_db(server.db_path)
        db.execute("UPDATE card_sets SET state = 'made'")
        _, copies = card_in(db, 1, (one.id,))
        await one.until(lambda state: state["cards"]["has"])
        await one.press("cards")
        await one.press("got_it", card=copies[one.id])
        told = len(one.told)
        for _ in range(3):
            db.execute("UPDATE clubs SET made_at = made_at + 1")
            await asyncio.sleep(0.15)
        assert await one.heard_since(told) == []


async def test_a_press_is_always_answered_with_the_cards_as_they_are_now(tmp_path, made_night):
    async with running(tmp_path, made_night, times=QUICK) as server:
        clock = server.app[CARDS].clock = Clock()
        one, db = await finished(server), open_db(server.db_path)
        _, copies = card_in(db, 1, (one.id,))
        for press in ("got_it", "forgot", "remembered"):
            assert (await one.press(press, card=copies[one.id]))["t"] == "ok"
            [card] = [message["cards"] for message in one.told if message["t"] == "cards"][-1]
            assert card["state"] == "waiting" and card["in_ms"] > 0
            clock.now += card["in_ms"] / 1000
        assert len([message for message in one.told if message["t"] == "cards"]) == 3


@UNTIL_LIVE_KNOWS
async def test_the_cards_are_asked_for_at_the_door_or_at_the_nights_end(tmp_path, made_night):
    async with running(tmp_path, made_night, times=QUICK) as server:
        one = await server.guest()
        assert (await one.press("cards"))["t"] == "sorry"
        await one.press("leave")
        assert (await one.press("cards"))["t"] == "ok"
