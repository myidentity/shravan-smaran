"""The worker calls nobody: it writes into the store, and the server tells the pages on which it shows."""

import asyncio

from server.db import new_number, open_db
from server.live import Times
from tests.made_night import LAST
from tests.server_web import running

QUICK = Times(count=0.05, leaves_room=60, left_out=60, look_at_store=0.05)


async def finished(server, **about):
    """Somebody who has heard the night to its end."""
    one = await server.guest(**about)
    await one.press("start")
    await one.until_place("reading")
    await one.send(t="at", line=LAST)
    assert (await one.press("ended"))["t"] == "ok"
    return one


async def test_the_page_learns_what_became_of_the_cards_of_her_night(tmp_path, made_night):
    async with running(tmp_path, made_night, times=QUICK) as server:
        one, other = await finished(server), await server.guest()
        assert one.state["cards"] == {"has": False, "night": "wanted"}
        assert other.state["cards"] == {"has": False, "night": None}
        await other.heard_since(0)
        told = len(other.told)
        worker = open_db(server.db_path)
        worker.execute("UPDATE card_sets SET state = 'none'")
        await one.until(lambda state: state["cards"]["night"] == "none")
        assert await other.heard_since(told) == [], "it is nobody else's"
        card = worker.execute("INSERT INTO cards (card_set, line) VALUES (1, 5)").lastrowid
        worker.execute("INSERT INTO held_cards (number, person, card) VALUES (?, ?, ?)", (new_number(), one.id, card))
        await one.until(lambda state: state["cards"]["has"])


async def test_what_shows_nowhere_is_told_to_nobody(tmp_path, made_night):
    async with running(tmp_path, made_night, times=QUICK) as server:
        one = await server.guest()
        await one.heard_since(0)
        told = len(one.told)
        open_db(server.db_path).execute("UPDATE clubs SET made_at = made_at + 1")
        await asyncio.sleep(0.2)
        assert await one.heard_since(told) == []


async def test_a_page_that_asks_for_its_cards_is_told_them_once_and_others_never(tmp_path, made_night):
    async with running(tmp_path, made_night, times=QUICK) as server:
        one, other = await finished(server), await server.guest()
        assert (await one.press("cards"))["t"] == "ok"
        assert [message["cards"] for message in one.told if message["t"] == "cards"] == [[]]
        open_db(server.db_path).execute("UPDATE card_sets SET state = 'late'")
        await one.until(lambda state: state["cards"]["night"] == "late")
        assert len([message for message in one.told if message["t"] == "cards"]) == 1
        assert "cards" not in [message["t"] for message in other.told]
        assert (await (await server.browser()).press("cards"))["t"] == "sorry"
