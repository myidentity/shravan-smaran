"""The worker calls nobody: it writes into the store, and the server tells the pages on which it shows."""

import asyncio

from server.db import open_db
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


async def test_a_page_learns_what_another_program_has_written_and_only_the_page_on_which_it_shows(tmp_path, made_night):
    async with running(tmp_path, made_night, times=QUICK) as server:
        one, other = await server.guest(name="Asha"), await server.browser()
        await other.hello()
        await other.heard_since(0)
        told = len(other.told)
        open_db(server.db_path).execute("UPDATE people SET name = 'Nisha' WHERE id = ?", (one.id,))
        await one.until(lambda state: state["you"]["name"] == "Nisha")
        assert await other.heard_since(told) == [], "at the door nobody is named"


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
        await one.heard_since(0)
        assert len([message for message in one.told if message["t"] == "cards"]) == 1
        assert "cards" not in [message["t"] for message in other.told]
        assert (await (await server.browser()).press("cards"))["t"] == "sorry"
