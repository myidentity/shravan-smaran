"""Closing every call that the clubs of one store still have open, once the server and the worker are stopped.

A page keeps its call when the server goes away; without this its minutes would run on with nobody to talk to.
"""

from livekit import api

from server.settings import is_room_of
from server.store import Store


async def close_calls(livekit, db_path):
    """Closes them; how many there were. A room of anybody else's in the same LiveKit project is not touched."""
    store = Store(db_path)
    links = [club.link for club in store.clubs()]
    store.close()
    if not links:
        return 0
    async with api.LiveKitAPI(livekit.url, livekit.key, livekit.secret) as rooms:
        open_now = [room.name for room in (await rooms.room.list_rooms(api.ListRoomsRequest())).rooms]
        ours = [name for name in open_now if any(is_room_of(name, link) for link in links)]
        for name in ours:
            await rooms.room.delete_room(api.DeleteRoomRequest(room=name))
    return len(ours)
