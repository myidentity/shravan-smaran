"""Passes for a call, and what LiveKit is asked for: the real kit, against a LiveKit made up on this machine."""

import asyncio
import json
import time

import jwt
import pytest
from livekit import api

from server.calls import Calls
from server.live import Times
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
        "canPublishData": True,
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


TALK = club_room(LINK)


async def test_svaram_is_sent_to_the_clubs_room_for_one_discussion(calls, livekit):
    livekit.rooms[TALK] = [somebody("p-1")]
    await calls.send_to_discussion(LINK, 77)
    asked = livekit.asked[-1]
    assert (asked.method, asked.request.agent_name, asked.request.room) == ("CreateDispatch", "entry-test", TALK)
    assert json.loads(asked.request.metadata) == {"discussion": 77}


async def test_svaram_is_not_sent_twice_to_a_discussion(calls, livekit):
    livekit.agent_joins = False  # on the way, and nobody sees it yet
    await asyncio.gather(*(calls.send_to_discussion(LINK, 77) for _ in range(3)))
    assert livekit.methods().count("CreateDispatch") == 1
    livekit.rooms[TALK] = [somebody("agent-1", agent=True)]
    await calls.send_to_discussion(LINK, 77)
    assert livekit.methods().count("CreateDispatch") == 1


async def test_a_server_that_has_just_started_finds_svaram_there(calls, livekit):
    livekit.rooms[TALK] = [somebody("agent-1", agent=True)]
    await calls.send_to_discussion(LINK, 77)
    assert livekit.methods() == ["ListParticipants"]


async def test_svaram_who_is_missing_is_sent_again(livekit):
    calls = Calls(livekit.settings, "entry-test", on_its_way=0.05)
    await calls.send_to_discussion(LINK, 77)
    livekit.rooms[TALK] = [somebody("p-1")]
    await asyncio.sleep(0.06)
    await calls.send_to_discussion(LINK, 77)
    assert livekit.methods().count("CreateDispatch") == 2
    await calls.close()


async def test_the_next_discussion_waits_for_the_svaram_of_the_last_to_go_and_gets_its_own(calls, livekit):
    await calls.send_to_discussion(LINK, 77)
    next_one = asyncio.create_task(calls.send_to_discussion(LINK, 78))
    await asyncio.sleep(0.1)
    assert livekit.methods().count("CreateDispatch") == 1, "two of them would be in the room at once"
    livekit.rooms[TALK] = []
    await next_one
    assert json.loads(livekit.asked[-1].request.metadata) == {"discussion": 78}


async def test_an_old_svaram_who_does_not_go_keeps_nobody_from_getting_one(livekit):
    calls = Calls(livekit.settings, "entry-test", to_leave=0.1)
    await calls.send_to_discussion(LINK, 77)
    await calls.send_to_discussion(LINK, 78)
    assert json.loads(livekit.asked[-1].request.metadata) == {"discussion": 78}
    await calls.close()


def somebody(identity, *muted, agent=False):
    """Somebody in a call, with a microphone for each of `muted`."""
    kind = api.ParticipantInfo.Kind.AGENT if agent else api.ParticipantInfo.Kind.STANDARD
    return api.ParticipantInfo(identity=identity, kind=kind, tracks=[api.TrackInfo(muted=one) for one in muted])


@pytest.mark.parametrize(
    ("there", "in_the_club", "alone"),
    [
        ([], False, False),
        ([somebody("p-2", False)], False, False),  # she talks to nobody
        ([somebody("p-1"), somebody("p-2")], False, False),
        ([somebody("p-1"), somebody("p-2", True)], False, False),
        ([somebody("p-1"), somebody("p-2", False)], True, True),
        ([somebody("agent-1", False, agent=True), somebody("p-2")], False, False),  # Svaram's track stays open
        ([somebody("agent-1", False, agent=True), somebody("p-2", False)], False, True),  # in the club's room Svaram is nobody
        ([somebody("agent-1", False, agent=True), somebody("p-1"), somebody("p-2", False)], True, True),
    ],
)
async def test_a_call_is_used_when_somebody_hears_an_open_microphone(calls, livekit, there, in_the_club, alone):
    livekit.rooms[club_room(LINK)] = livekit.rooms[ROOM] = there
    assert await calls.is_used(LINK) is in_the_club
    assert await calls.is_used(LINK, 2) is alone
    assert [asked.request.room for asked in livekit.asked] == [club_room(LINK), ROOM]


async def test_a_call_that_is_not_there_is_not_used_and_needs_no_closing(calls, livekit):
    assert await calls.is_used(LINK) is False
    await calls.close_club_room(LINK)


async def test_somebody_is_put_out_of_the_clubs_call_and_their_passes_for_it_end(calls, livekit):
    livekit.rooms = {club_room(LINK): [somebody("p-1"), somebody("p-2", False)], ROOM: [somebody("p-2")]}
    _, before = calls.make_pass(LINK, 2, own=False)
    await calls.put_out(LINK, 2)
    asked = livekit.asked[-1].request
    assert [one.identity for one in livekit.rooms[club_room(LINK)]] == ["p-1"] and len(livekit.rooms[ROOM]) == 1
    assert jwt.decode(before, SECRET, algorithms=["HS256"])["nbf"] <= asked.revoke_token_ts <= time.time()
    await calls.put_out(LINK, 2)  # gone already: nothing to do


async def test_who_is_in_ones_own_rooms_is_told_and_svaram_with_them(calls, livekit):
    livekit.rooms = {
        club_room(LINK): [somebody("p-1"), somebody("p-2", False)], ROOM: [somebody("p-2"), somebody("agent-1", False, agent=True)],
        own_room(LINK, 3): [], "another-apps-room": [somebody("p-1")], own_room("another", 2): [somebody("p-2")],
    }  # fmt: skip
    livekit.not_listed_yet = {club_room(LINK), ROOM}
    asked = {club_room(LINK), ROOM, own_room(LINK, 3), own_room(LINK, 4)}
    assert await calls.crowd(asked) == {club_room(LINK): ["p-1", "p-2"], ROOM: ["p-2", "agent-1"]}
    assert {one.request.room for one in livekit.asked if one.method == "ListParticipants"} <= asked, "nobody else's is looked into"
    many = {own_room(LINK, person) for person in range(1000)}
    assert await calls.crowd(many) == {ROOM: ["p-2", "agent-1"]}
    assert max(len(one.request.names) for one in livekit.asked if one.method == "ListRooms") <= 100
    livekit.asked.clear()
    assert await calls.crowd(set()) == {} and livekit.asked == [], "a list without names would be everybody's"


async def test_the_clubs_room_is_closed_and_no_other(calls, livekit):
    livekit.rooms = {club_room(LINK): [somebody("p-1")], ROOM: [], club_room("another"): []}
    await calls.close_club_room(LINK)
    assert set(livekit.rooms) == {ROOM, club_room("another")}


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


async def test_whoever_asks_in_the_name_of_another_gets_a_pass_of_their_own(tmp_path, made_night, livekit, calls):
    """The person is whose page it is, never one that the message names."""
    async with running(tmp_path, made_night, calls=calls) as server:
        one, two = await server.guest(), await server.guest()

        async def held(room):
            names = ("id", "person", "you", "identity", "name", "secret", "link", "club", "page", "own", "for", "metadata", "sub")
            for who in (two.id, f"p-{two.id}", own_room(server.link, two.id), {"id": two.id, "place": "reading"}):
                answer = await one.press("pass", room=room, **dict.fromkeys(names, who))
                yield answer, jwt.decode(answer["token"], SECRET, algorithms=["HS256"])

        async for answer, token in held("club"):
            assert token["sub"] == f"p-{one.id}" and token["video"]["room"] == club_room(server.link)
        await one.press("start")
        await one.until_place("reading")
        async for answer, token in held("own"):
            assert token["sub"] == f"p-{one.id}" and token["video"]["room"] == answer["name"] == own_room(server.link, one.id)


async def test_a_discussion_in_which_nobody_speaks_leaves_nobody_at_livekit_and_svaram_neither(tmp_path, made_night, livekit, calls):
    """Svaram's own track is open all the time, and one microphone, for a page that nobody hears any more."""
    times = Times(count=0.05, leaves_room=60, left_out=60, rest=0.3, look_again=0.1)
    async with running(tmp_path, made_night, times=times, calls=calls) as server:
        one, two = await server.guest(), await server.guest()
        await one.press("start")
        for page in (one, two):
            await page.until_place("reading")
        talk = club_room(server.link)
        await one.press("discuss")
        async with asyncio.timeout(3):
            while talk not in livekit.rooms:
                await asyncio.sleep(0.01)
        await two.press("join")
        livekit.rooms[talk] = [somebody("agent-1", False, agent=True), somebody(f"p-{one.id}", False)]
        assert (await one.until(lambda state: state["over"]))["over"] == "quiet"
        async with asyncio.timeout(3):
            while talk in livekit.rooms:
                await asyncio.sleep(0.02)
        assert [asked.request.room for asked in livekit.asked if asked.method == "CreateDispatch"].count(talk) == 1
