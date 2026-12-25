"""The LiveKit side of a discussion, with stand-ins: which microphones are heard, who said a message, whom one goes to."""

import asyncio
import json
from types import SimpleNamespace

import pytest

from livekit import rtc

from tests.test_worker_room import BUFFERED, Publication, RoomStandIn, Sound
from tests.worker_stand_ins import ANNA, BINA, play
from worker.discussion.room import ClubRoom

NUMBER = 88127


class LeadStandIn:
    def __init__(self, unheard=()):
        self.unheard, self.told, self.heard = unheard, [], {}

    def came(self, person):
        self.told.append(("came", person))

    def went(self, person):
        self.told.append(("went", person))

    def microphone_came(self, person):
        if person in self.unheard:
            return None
        self.heard[person] = frames = []
        return SimpleNamespace(person=person, hear=frames.append)

    def microphone_went(self, member):
        self.told.append(("closed", member.person))

    def page_says(self, person, data):
        self.told.append((person, data))


def somebody(person, tracks=()):
    return SimpleNamespace(identity=f"p-{person}", track_publications={track.sid: track for track in tracks})


class Scene:
    def __init__(self, unheard=(), before=()):
        self.room, self.lead, self.sounds, self.before = RoomStandIn(), LeadStandIn(unheard), {}, list(before)
        self.club = ClubRoom(self.room, self.lead, NUMBER, self._sound_of, self._from_before)

    def _sound_of(self, track):
        self.sounds[track.sid] = Sound([f"{track.sid} live"])
        return self.sounds[track.sid]

    async def _from_before(self, sid):
        return self.before

    def publishes(self, publication, person=ANNA):
        participant = somebody(person, tracks=[publication])
        self.room.emit("track_published", publication, participant)
        if publication.subscribed:
            self.room.emit("track_subscribed", SimpleNamespace(sid=publication.sid), publication, participant)
        return participant


def test_only_a_microphone_that_was_opened_in_this_discussion_is_heard():
    async def walk():
        scene = Scene()
        for publication in (
            Publication("talk"), Publication("talk-88128"), Publication("ask-88127"), Publication("talk-88127x"), Publication(""),
            Publication("talk-88127", kind=rtc.TrackKind.KIND_VIDEO),
        ):
            scene.publishes(publication)
            assert not publication.subscribed
        theirs = Publication("talk-88127")
        nobody = SimpleNamespace(identity="agent-7", track_publications={})
        scene.room.emit("track_published", theirs, nobody)
        assert not theirs.subscribed
        scene.publishes(theirs)
        await asyncio.sleep(1)
        assert theirs.subscribed and scene.lead.heard == {ANNA: ["TR_1 live"]}

    play(walk())


def test_two_microphones_are_heard_each_by_itself_and_let_go_each_by_itself():
    async def walk():
        scene = Scene()
        first, second = Publication("talk-88127", "TR_1"), Publication("talk-88127", "TR_2")
        anna = scene.publishes(first, ANNA)
        scene.publishes(second, BINA)
        await asyncio.sleep(1)
        assert scene.lead.heard == {ANNA: ["TR_1 live"], BINA: ["TR_2 live"]}
        scene.room.emit("track_unpublished", first, anna)
        await asyncio.sleep(1)
        assert scene.lead.told == [("closed", ANNA)] and scene.sounds["TR_1"].closed and not scene.sounds["TR_2"].closed

    play(walk())


def test_the_sound_from_before_the_track_stood_is_heard_first():
    async def walk():
        scene = Scene(before=["before"])
        scene.publishes(Publication("talk-88127", features=BUFFERED))
        await asyncio.sleep(1)
        assert scene.lead.heard == {ANNA: ["before", "TR_1 live"]}

    play(walk())


def test_somebody_who_is_not_of_the_club_is_not_listened_to():
    async def walk():
        scene = Scene(unheard=(BINA,))
        scene.publishes(Publication("talk-88127"), BINA)
        await asyncio.sleep(1)
        assert scene.sounds == {}

    play(walk())


def test_whoever_comes_is_told_as_they_come_and_once_they_are_quite_there():
    async def walk():
        scene, late = Scene(), somebody(BINA)
        scene.room.remote_participants = {"p-1": somebody(ANNA, tracks=[Publication("talk-88127")])}
        scene.club.look_around()
        assert scene.lead.told == [("came", ANNA)]
        assert scene.room.remote_participants["p-1"].track_publications["TR_1"].subscribed
        for event in ("participant_connected", "participant_active", "participant_disconnected"):
            scene.room.emit(event, late)
            scene.room.emit(event, SimpleNamespace(identity="agent-7", track_publications={}))
        assert scene.lead.told[1:] == [("came", BINA), ("came", BINA), ("went", BINA)]

    play(walk())


def test_a_message_counts_for_the_person_whose_connection_it_came_from():
    async def walk():
        scene = Scene()
        claims = b'{"t": "ask", "person": 1}'
        for participant, topic in ((somebody(BINA), "svaram"), (somebody(BINA), "chat"), (None, "svaram"), (SimpleNamespace(identity="x"), "svaram")):
            scene.room.emit("data_received", SimpleNamespace(data=claims, topic=topic, participant=participant))
        assert scene.lead.told == [(BINA, claims)]

    play(walk())


@pytest.mark.parametrize("people, to", [([ANNA, BINA], ["p-1", "p-2"]), (None, [])])
def test_a_message_goes_to_these_people_or_to_everybody(people, to):
    async def walk():
        scene = Scene()
        scene.club.tell({"t": "says", "text": "ಶ್ಯಾಮ"}, people)
        await asyncio.sleep(1)
        assert scene.room.sent == [({"t": "says", "text": "ಶ್ಯಾಮ"}, {"reliable": True, "topic": "svaram", "destination_identities": to})]
        await scene.club.close()

    play(walk())


def test_a_message_to_no_one_at_all_is_not_sent_to_everybody():
    async def walk():
        scene = Scene()
        scene.club.tell({"t": "says"}, [])
        await asyncio.sleep(1)
        assert scene.room.sent == []

    play(walk())


def test_messages_stay_in_order_also_to_different_people():
    async def walk():
        scene = Scene()
        for number in range(6):
            scene.club.tell({"t": "says", "q": number}, [ANNA] if number % 2 else None)
        await asyncio.sleep(1)
        assert [json.loads(json.dumps(message))["q"] for message, _ in scene.room.sent] == list(range(6))

    play(walk())
