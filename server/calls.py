"""LiveKit: passes for a call, sending the worker to a private room, and closing that room."""

import asyncio
import json
import time
from collections import defaultdict
from datetime import timedelta

import aiohttp
from livekit import api

from server.settings import club_room, identity, own_room

TO_COME_IN = timedelta(minutes=2)
AGENT = api.ParticipantInfo.Kind.AGENT
NAMES_AT_ONCE = 100
MOST_WAITING = aiohttp.ClientTimeout(total=5)  # for one answer of LiveKit's
ON_ITS_WAY = 10.0  # seconds a worker that was sent for is given until it is seen in the room


class Calls:
    """`agent`: the name the worker answers to."""

    def __init__(self, livekit, agent, on_its_way=ON_ITS_WAY):
        self.url = livekit.url
        self._livekit, self._agent, self._on_its_way = livekit, agent, on_its_way
        self._opened = None
        self._one_at_a_time = defaultdict(asyncio.Lock)  # for each room
        self._sent = {}  # room: when a worker was sent to it

    def make_pass(self, link, person, own):
        """The room's name and a token for this person: hear, and speak by a microphone. Data in the own room only."""
        room = own_room(link, person) if own else club_room(link)
        rights = api.VideoGrants(
            room_join=True,
            room=room,
            can_subscribe=True,
            can_publish=True,
            can_publish_sources=["microphone"],
            can_publish_data=own,
        )
        token = api.AccessToken(self._livekit.key, self._livekit.secret)
        return room, token.with_identity(identity(person)).with_ttl(TO_COME_IN).with_grants(rights).to_jwt()

    async def send_worker(self, link, person):
        """Sends the worker to the person's own room, unless one is there or on its way."""
        room = own_room(link, person)
        async with self._one_at_a_time[room]:
            if self._is_on_its_way(room) or await self._has_worker(room):
                return
            await self._api().agent_dispatch.create_dispatch(
                api.CreateAgentDispatchRequest(agent_name=self._agent, room=room, metadata=json.dumps({"person": person}))
            )
            self._sent[room] = time.monotonic()

    async def put_out(self, link, person):
        """Takes somebody out of the club's call who has left its room, and ends the passes they had for it."""
        there = {"room": club_room(link), "identity": identity(person)}
        try:
            await self._api().room.remove_participant(api.RoomParticipantIdentity(**there, revoke_token_ts=int(time.time())))
        except api.ServerError as problem:
            unless_missing(problem)

    async def close_own_room(self, link, person):
        await self._close_room(own_room(link, person))

    async def close_club_room(self, link):
        await self._close_room(club_room(link))

    async def _close_room(self, room):
        async with self._one_at_a_time[room]:
            self._sent.pop(room, None)
            try:
                await self._api().room.delete_room(api.DeleteRoomRequest(room=room))
            except api.ServerError as problem:
                unless_missing(problem)

    async def is_used(self, link, person=None):
        """Whether somebody's microphone is open in this person's own room, or in the club's, and somebody else is there to
        hear it. Svaram's own track does not count: it stays as long as Svaram does."""
        there = await self._people_in(club_room(link) if person is None else own_room(link, person))
        speak = [one for one in there if one.kind != AGENT and any(not track.muted for track in one.tracks)]
        return len(there) > 1 and bool(speak)

    async def close(self):
        if self._opened is not None:
            await self._opened.aclose()

    def _api(self):
        """Opened at the first need, for it belongs to the loop that runs then."""
        if self._opened is None:
            keys = self._livekit
            self._opened = api.LiveKitAPI(keys.url, keys.key, keys.secret, timeout=MOST_WAITING)
        return self._opened

    def _is_on_its_way(self, room):
        sent = self._sent.get(room)
        return sent is not None and time.monotonic() - sent < self._on_its_way

    async def crowd(self, rooms):
        """Who is in each of these rooms, by their identities, Svaram too, for LiveKit counts its minutes as well. Empty ones are
        left out, and nobody looks into a room of another app."""
        people = {name: [one.identity for one in await self._people_in(name)] for name in await open_among(self._api().room, rooms)}
        return {name: there for name, there in people.items() if there}

    async def _has_worker(self, room):
        return any(there.kind == AGENT for there in await self._people_in(room))

    async def _people_in(self, room):
        try:
            return (await self._api().room.list_participants(api.ListParticipantsRequest(room=room))).participants
        except api.ServerError as problem:
            unless_missing(problem)
            return []


async def open_among(service, rooms):
    """Which of these rooms are open now. They are asked for by their names: LiveKit's list of all rooms is some eight seconds
    old, and holds those of every other app."""
    names, found = sorted(rooms), []
    for start in range(0, len(names), NAMES_AT_ONCE):
        some = names[start : start + NAMES_AT_ONCE]
        found += [room.name for room in (await service.list_rooms(api.ListRoomsRequest(names=some))).rooms]
    return found


def unless_missing(problem):
    """A room that is not there has nobody in it and needs no closing, and nobody can be put out who is not there. Any other
    answer is an error."""
    if problem.code != "not_found":
        raise problem
