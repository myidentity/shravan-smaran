"""Passes for a call, and what LiveKit is asked for: the real kit, against a LiveKit made up on this machine."""

import asyncio
import json
import time

import jwt
import pytest
from livekit import api

from server.calls import Calls
from server.settings import club_room, own_room
from tests.server_livekit import KEY, SECRET, MadeLiveKit
from tests.server_web import running

LINK = "a-link"
ROOM = own_room(LINK, 2)


@pytest.fixture
async def livekit():
    made = MadeLiveKit()
    made.settings = await made.run()
    yield made
    await made.stop()


@pytest.fixture
async def calls(livekit):
    calls = Calls(livekit.settings, "entry-test")
    yield calls
    await calls.close()


@pytest.mark.parametrize("own", [False, True])
async def test_a_pass_is_for_one_person_one_room_and_two_minutes(calls, own):
    name, token = calls.make_pass(LINK, 2, own=own)
    held = jwt.decode(token, SECRET, algorithms=["HS256"])
    assert name == (own_room(LINK, 2) if own else club_room(LINK))
    assert (held["iss"], held["sub"]) == (KEY, "p-2")
    assert held["video"] == {
        "roomJoin": True, "room": name, "canPublish": True, "canPublishSources": ["microphone"], "canSubscribe": True,
        "canPublishData": own,
    }
    assert 110 < held["exp"] - time.time() <= 120


async def test_the_worker_is_sent_by_its_name_for_one_person(calls, livekit):
    await calls.send_worker(LINK, 2)
    asked = livekit.asked[-1]
    assert (asked.method, asked.request.agent_name, asked.request.room) == ("CreateDispatch", "entry-test", ROOM)
    assert json.loads(asked.request.metadata) == {"person": 2}
    assert asked.grants["room"] == ROOM


async def test_no_second_worker_is_sent_to_a_room_that_has_one(calls, livekit):
    livekit.rooms[ROOM] = [api.ParticipantInfo(identity="agent-1", kind=api.ParticipantInfo.Kind.AGENT)]
    await calls.send_worker(LINK, 2)
    assert livekit.methods() == ["ListParticipants"]


async def test_a_person_in_the_room_is_not_a_worker(calls, livekit):
    livekit.rooms[ROOM] = [api.ParticipantInfo(identity="p-2")]
    await calls.send_worker(LINK, 2)
    assert livekit.methods() == ["ListParticipants", "CreateDispatch"]


async def test_two_calls_at_once_send_one_worker(calls, livekit):
    livekit.agent_joins = False  # it is on its way, and nobody sees it yet
    await asyncio.gather(calls.send_worker(LINK, 2), calls.send_worker(LINK, 2))
    await calls.send_worker(LINK, 2)
    assert livekit.methods().count("CreateDispatch") == 1
    await calls.send_worker(LINK, 3)
    assert livekit.methods().count("CreateDispatch") == 2


async def test_a_worker_that_never_came_is_sent_for_again(livekit):
    calls = Calls(livekit.settings, "entry-test", on_its_way=0.05)
    livekit.agent_joins = False
    await calls.send_worker(LINK, 2)
    await asyncio.sleep(0.06)
    await calls.send_worker(LINK, 2)
    assert livekit.methods().count("CreateDispatch") == 2
    await calls.close()


async def test_a_worker_that_was_refused_is_sent_for_again(calls, livekit):
    livekit.refuses = True
    with pytest.raises(api.ServerError):
        await calls.send_worker(LINK, 2)
    livekit.refuses = False
    await calls.send_worker(LINK, 2)
    assert livekit.methods()[-1] == "CreateDispatch"


async def test_the_own_room_is_closed_and_a_new_start_sends_a_new_worker(calls, livekit):
    await calls.close_own_room(LINK, 2)  # there is none: nothing to do
    await calls.send_worker(LINK, 2)
    await calls.close_own_room(LINK, 2)
    assert livekit.asked[-1].request.room == ROOM and livekit.rooms == {}
    await calls.send_worker(LINK, 2)
    assert livekit.methods()[-1] == "CreateDispatch"


async def test_a_pass_is_given_for_the_room_of_ones_place_only(tmp_path, made_night, livekit, calls):
    async with running(tmp_path, made_night, calls=calls) as server:
        one = await server.guest()

        async def allowed():
            asked = ("club", "own", "entry-x", None, 5, ["own"])
            answers = [(room, await one.press("pass", room=room)) for room in asked]
            for room, answer in answers:
                assert answer["t"] == "sorry" or answer["room"] == room
            return {answer["room"]: answer for _, answer in answers if answer["t"] == "pass"}

        given = await allowed()
        assert list(given) == ["club"]
        held = jwt.decode(given["club"]["token"], SECRET, algorithms=["HS256"])
        assert held["video"]["room"] == given["club"]["name"] == club_room(server.link)
        assert held["sub"] == f"p-{one.id}" and given["club"]["url"] == livekit.settings.url
        await one.press("start")
        await one.until_place("reading")
        for t in ("pause", "ask", "go_on"):
            await one.press(t)
            given = await allowed()
            assert list(given) == ["own"] and given["own"]["name"] == own_room(server.link, one.id)
        await one.press("leave")
        assert await allowed() == {}
