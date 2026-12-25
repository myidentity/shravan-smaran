"""`run.py stop` closes the calls of this store's clubs, and no call of anybody else's."""

import time

import pytest_asyncio

from server.close import close_calls
from server.settings import club_room, own_room
from server.store import Store
from tests.server_livekit import MadeLiveKit


@pytest_asyncio.fixture
async def made_livekit():
    made = MadeLiveKit()
    made.address = await made.run()
    yield made
    await made.stop()


async def test_only_this_stores_rooms_are_closed(made_livekit, tmp_path):
    store = Store(tmp_path / "club.db")
    link, _ = store.make_club("Sunanda", "The well readers", None, 4, time.time())
    store.close()
    not_ours = [club_room("a-club-on-another-machine"), "another-apps-room", "entry-"]
    for name in [club_room(link), own_room(link, 1), *not_ours]:
        made_livekit.rooms[name] = []
    made_livekit.not_listed_yet = {club_room(link)}  # a call that was opened a moment ago
    assert await close_calls(made_livekit.address, tmp_path / "club.db") == 2
    assert sorted(made_livekit.rooms) == sorted(not_ours)


async def test_with_no_club_nobody_is_asked(made_livekit, tmp_path):
    assert await close_calls(made_livekit.address, tmp_path / "club.db") == 0
    assert made_livekit.asked == []


async def test_a_room_that_empties_itself_meanwhile_stops_nothing(made_livekit, tmp_path, monkeypatch):
    store = Store(tmp_path / "club.db")
    link, _ = store.make_club("Sunanda", "The well readers", None, 4, time.time())
    store.close()
    made_livekit.rooms = {club_room(link): [], own_room(link, 1): []}
    delete = made_livekit.DeleteRoom

    def gone_already(asked):
        made_livekit.rooms.pop(club_room(link), None)
        return delete(asked)

    monkeypatch.setattr(made_livekit, "DeleteRoom", gone_already)
    await close_calls(made_livekit.address, tmp_path / "club.db")
    assert made_livekit.rooms == {}
