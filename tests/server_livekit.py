"""A LiveKit on this machine that the real kit talks to: it keeps rooms, writes down each request, and is never paid."""

import asyncio
from types import SimpleNamespace

import jwt
from aiohttp import web
from livekit import api

from server.settings import LiveKit

KEY, SECRET = "a-key", "a-secret-that-is-long-enough-for-this-kind-of-signature"
REQUESTS = {
    "ListParticipants": api.ListParticipantsRequest,
    "DeleteRoom": api.DeleteRoomRequest,
    "ListRooms": api.ListRoomsRequest,
    "RemoveParticipant": api.RoomParticipantIdentity,
    "CreateDispatch": api.CreateAgentDispatchRequest,
}


class MadeLiveKit:
    def __init__(self):
        self.rooms = {}  # name: the participants in it
        self.asked = []
        self.not_listed_yet = set()  # the whole list of LiveKit's is some eight seconds old; asked by name, it knows a room at once
        self.agent_joins = True
        self.refuses = False
        self.slowness = 0.01

    async def answer(self, request):
        method = request.match_info["method"]
        asked = REQUESTS[method].FromString(await request.read())
        token = request.headers["Authorization"].removeprefix("Bearer ")
        grants = jwt.decode(token, SECRET, algorithms=["HS256"])["video"]
        self.asked.append(SimpleNamespace(method=method, request=asked, grants=grants))
        await asyncio.sleep(self.slowness)
        if self.refuses:
            return web.json_response({"code": "unauthenticated", "msg": "no"}, status=401)
        return getattr(self, method)(asked)

    def ListParticipants(self, asked):
        if asked.room not in self.rooms:
            return _not_found()
        return _protobuf(api.ListParticipantsResponse(participants=self.rooms[asked.room]))

    def ListRooms(self, asked):
        names = [name for name in self.rooms if name in asked.names or (not asked.names and name not in self.not_listed_yet)]
        return _protobuf(api.ListRoomsResponse(rooms=[api.Room(name=name) for name in names]))

    def DeleteRoom(self, asked):
        if self.rooms.pop(asked.room, None) is None:
            return _not_found()
        return _protobuf(api.DeleteRoomResponse())

    def RemoveParticipant(self, asked):
        there = self.rooms.get(asked.room, [])
        left = [one for one in there if one.identity != asked.identity]
        if len(left) == len(there):
            return _not_found()
        self.rooms[asked.room] = left
        return _protobuf(api.RemoveParticipantResponse())

    def CreateDispatch(self, asked):
        people = self.rooms.setdefault(asked.room, [])
        if self.agent_joins:
            people.append(api.ParticipantInfo(identity="agent-1", kind=api.ParticipantInfo.Kind.AGENT))
        return _protobuf(api.AgentDispatch(id="d", agent_name=asked.agent_name, room=asked.room))

    def methods(self):
        return [asked.method for asked in self.asked]

    async def run(self):
        app = web.Application()
        app.router.add_post("/twirp/{service}/{method}", self.answer)
        self._runner = web.AppRunner(app, access_log=None, shutdown_timeout=0.1)
        await self._runner.setup()
        site = web.TCPSite(self._runner, "127.0.0.1", 0)
        await site.start()
        port = site._server.sockets[0].getsockname()[1]
        return LiveKit(f"ws://127.0.0.1:{port}", KEY, SECRET)

    async def stop(self):
        await self._runner.cleanup()


def _protobuf(message):
    return web.Response(body=message.SerializeToString(), content_type="application/protobuf")


def _not_found():
    return web.json_response({"code": "not_found", "msg": "no such room"}, status=404)
