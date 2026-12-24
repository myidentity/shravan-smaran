"""The LiveKit side of a private room, with stand-ins: which tracks are heard, the sound from before, the messages."""

import asyncio
import json
from types import SimpleNamespace

import pytest

from livekit import rtc
from livekit.rtc._proto.track_pb2 import AudioTrackFeature

from tests.worker_stand_ins import ANNA, BINA, play
from worker.room import PrivateRoom

BUFFERED = [AudioTrackFeature.TF_PRECONNECT_BUFFER]


class Publication:
    def __init__(self, name, sid="TR_1", kind=rtc.TrackKind.KIND_AUDIO, features=()):
        self.name, self.sid, self.kind, self.audio_features, self.subscribed = name, sid, kind, list(features), False

    def set_subscribed(self, subscribed):
        self.subscribed = subscribed


class RoomStandIn(rtc.EventEmitter):
    def __init__(self):
        super().__init__()
        self.remote_participants, self.sent = {}, []
        self.local_participant = SimpleNamespace(publish_data=self._publish_data)

    async def _publish_data(self, payload, **how):
        await asyncio.sleep(0.05 if len(self.sent) == 0 else 0.0)
        self.sent.append((json.loads(payload), how))


class DeskStandIn:
    def __init__(self, hers=("ask-7", "ask-8")):
        self.hers, self.told, self.heard, self.said = hers, [], {}, []

    def press_of(self, track):
        return track if track in self.hers else None

    def microphone_came(self, track):
        self.heard[track] = frames = []
        return SimpleNamespace(name=track, hear=frames.append)

    def microphone_went(self, talk):
        self.told.append(("went", talk.name))

    def page_says(self, data):
        self.said.append(data)

    def she_came(self):
        self.told.append("she came")

    def she_went(self):
        self.told.append("she went")


class Sound:
    """The frames of a live track: `live` at once, then nothing until the track ends."""

    def __init__(self, live):
        self.live, self.closed = live, False

    async def __aiter__(self):
        for frame in self.live:
            yield SimpleNamespace(frame=frame)
        await asyncio.sleep(1000)

    async def aclose(self):
        self.closed = True


class Scene:
    def __init__(self, before=None):
        self.room, self.desk, self.sounds, self.before = RoomStandIn(), DeskStandIn(), {}, before or {}
        self.private = PrivateRoom(self.room, self.desk, ANNA, self._sound_of, self._from_before)

    def _sound_of(self, track):
        self.sounds[track.sid] = Sound([f"{track.sid} live 1", f"{track.sid} live 2"])
        return self.sounds[track.sid]

    async def _from_before(self, sid):
        seconds, frames = self.before[sid]
        await asyncio.sleep(seconds)
        if isinstance(frames, Exception):
            raise frames
        return frames

    def comes(self, publication, person=ANNA):
        """Somebody publishes a track, and LiveKit brings its sound if it was asked to."""
        participant = SimpleNamespace(identity=f"p-{person}", track_publications={publication.sid: publication})
        self.room.emit("track_published", publication, participant)
        if publication.subscribed:
            self.room.emit("track_subscribed", SimpleNamespace(sid=publication.sid), publication, participant)
        return participant


def test_only_a_press_of_hers_is_subscribed_to():
    async def walk():
        scene = Scene()
        others = [
            (Publication("ask-7"), BINA), (Publication("microphone"), ANNA), (Publication("ask-9"), ANNA),
            (Publication("ask-7", kind=rtc.TrackKind.KIND_VIDEO), ANNA),
        ]
        for publication, person in others:
            scene.comes(publication, person)
            assert not publication.subscribed
        hers = Publication("ask-7")
        scene.comes(hers)
        await asyncio.sleep(1)
        assert hers.subscribed and list(scene.desk.heard) == ["ask-7"]

    play(walk())


def test_the_sound_from_before_comes_first_and_no_piece_twice_or_lost():
    async def walk():
        scene = Scene(before={"TR_1": (1.0, ["before 1", "before 2"])})
        scene.comes(Publication("ask-7", features=BUFFERED))
        await asyncio.sleep(0.5)
        assert scene.desk.heard["ask-7"] == []
        await asyncio.sleep(1)
        assert scene.desk.heard["ask-7"] == ["before 1", "before 2", "TR_1 live 1", "TR_1 live 2"]

    play(walk())


@pytest.mark.parametrize(
    "features, before",
    [((), {}), (BUFFERED, {"TR_1": (3.0, TimeoutError())}), (BUFFERED, {"TR_1": (0.1, ValueError("x"))})],
)
def test_a_track_whose_sound_from_before_does_not_come_is_heard_all_the_same(features, before):
    async def walk():
        scene = Scene(before)
        scene.comes(Publication("ask-7", features=features))
        await asyncio.sleep(5)
        assert scene.desk.heard["ask-7"] == ["TR_1 live 1", "TR_1 live 2"]

    play(walk())


@pytest.mark.parametrize("event", ["track_unsubscribed", "track_unpublished"])
def test_when_the_track_goes_the_talk_is_told_and_the_sound_is_let_go(event):
    async def walk():
        scene, publication = Scene(), Publication("ask-7")
        participant = scene.comes(publication)
        await asyncio.sleep(1)
        given = (SimpleNamespace(sid="TR_1"), publication, participant)
        scene.room.emit(event, *(given if event == "track_unsubscribed" else given[1:]))
        scene.room.emit("track_unpublished", publication, participant)
        await asyncio.sleep(1)
        assert scene.desk.told.count(("went", "ask-7")) == 1 and scene.sounds["TR_1"].closed

    play(walk())


def test_the_going_of_an_older_track_does_not_end_the_newer_talk():
    async def walk():
        scene, old, new = Scene(), Publication("ask-7", "TR_1"), Publication("ask-8", "TR_2")
        participant = scene.comes(old)
        scene.comes(new)
        await asyncio.sleep(1)
        scene.room.emit("track_unpublished", old, participant)
        await asyncio.sleep(1)
        assert scene.desk.told == [("went", "ask-7")] and not scene.sounds["TR_2"].closed

    play(walk())


def test_who_is_in_the_room_already_is_seen_as_well():
    async def walk():
        scene, publication = Scene(), Publication("ask-7")
        scene.room.remote_participants = {
            "p-1": SimpleNamespace(identity="p-1", track_publications={"TR_1": publication}),
            "agent": SimpleNamespace(identity="agent", track_publications={}),
        }
        scene.private.look_around()
        assert scene.desk.told == ["she came"] and publication.subscribed

    play(walk())


def test_only_her_own_coming_and_going_counts():
    async def walk():
        scene = Scene()
        for event in ("participant_connected", "participant_disconnected"):
            for person in (BINA, ANNA):
                scene.room.emit(event, SimpleNamespace(identity=f"p-{person}", track_publications={}))
        assert scene.desk.told == ["she came", "she went"]

    play(walk())


def test_only_her_own_messages_on_the_right_topic_are_read():
    async def walk():
        scene = Scene()
        her, other = SimpleNamespace(identity="p-1"), SimpleNamespace(identity="p-2")
        for participant, topic in ((her, "svaram"), (other, "svaram"), (her, "chat"), (None, "svaram")):
            data = repr((participant, topic)).encode()
            scene.room.emit("data_received", SimpleNamespace(data=data, topic=topic, participant=participant))
        assert scene.desk.said == [repr((her, "svaram")).encode()]

    play(walk())


def test_messages_go_to_her_alone_reliably_and_in_order():
    async def walk():
        scene = Scene()
        for number in range(5):
            scene.private.tell({"t": "heard", "ask": 7, "text": f"ಯಾರು {number}"})
        await asyncio.sleep(1)
        assert [message["text"] for message, _ in scene.room.sent] == [f"ಯಾರು {number}" for number in range(5)]
        to_her = {"reliable": True, "topic": "svaram", "destination_identities": ["p-1"]}
        assert all(how == to_her for _, how in scene.room.sent)
        await scene.private.close()

    play(walk())


def test_a_message_that_cannot_be_sent_does_not_stop_the_next(caplog):
    async def walk():
        scene = Scene()
        send, failing = scene.room.local_participant.publish_data, [True]

        async def publish(payload, **how):
            if failing:
                failing.pop()
                raise ConnectionError(payload)
            await send(payload, **how)

        scene.room.local_participant.publish_data = publish
        for text in ("zibbledorf", "next"):
            scene.private.tell({"t": "heard", "ask": 7, "text": text})
        await asyncio.sleep(1)
        assert [message["text"] for message, _ in scene.room.sent] == ["next"]

    play(walk())
    assert "zibbledorf" not in caplog.text and "ConnectionError" in caplog.text


@pytest.mark.parametrize("name, there", [("AGENT", True), ("STANDARD", False)])
def test_a_worker_that_is_there_already_is_seen(name, there):
    async def walk():
        kind = getattr(rtc.ParticipantKind, f"PARTICIPANT_KIND_{name}")
        scene = Scene()
        scene.room.remote_participants = {"x": SimpleNamespace(identity="x", kind=kind, track_publications={})}
        assert scene.private.has_another_worker() is there

    play(walk())
