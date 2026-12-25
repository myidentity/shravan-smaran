"""Before the start: can LiveKit be reached? After the stop: closing every call that the people of one store still have open.

A page keeps its call when the server goes away; without this its minutes would run on with nobody to talk to.
"""

import time
from contextlib import asynccontextmanager

import aiohttp
from livekit import api

from book.sarvam import Plain
from server.calls import MOST_WAITING, open_among, unless_missing
from server.rooms import rooms_of
from server.store import Store


@asynccontextmanager
async def _rooms(livekit):
    """LiveKit's rooms; whatever goes wrong there is said in one plain sentence."""
    try:
        async with api.LiveKitAPI(livekit.url, livekit.key, livekit.secret, timeout=MOST_WAITING) as kit:
            yield kit.room
    except api.ServerError as refusal:
        raise Plain(f"LiveKit refused ({refusal.code}): look at LIVEKIT_API_KEY and LIVEKIT_API_SECRET.") from None
    except (aiohttp.ClientError, TimeoutError, OSError):
        raise Plain("LiveKit could not be reached: look at the network and at LIVEKIT_URL.") from None


async def must_answer(livekit):
    async with _rooms(livekit) as rooms:
        await rooms.list_rooms(api.ListRoomsRequest())


async def close_calls(livekit, db_path):
    """Closes them; how many there were. A room of anybody else's in the same LiveKit project is not touched."""
    store = Store(db_path)
    names = rooms_of(store, time.time())
    store.close()
    if not names:
        return 0
    async with _rooms(livekit) as rooms:
        ours = await open_among(rooms, names)
        for name in ours:
            try:
                await rooms.delete_room(api.DeleteRoomRequest(room=name))
            except api.ServerError as problem:  # the last one there may have left meanwhile
                unless_missing(problem)
    return len(ours)
