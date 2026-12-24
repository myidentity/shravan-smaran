"""One whole visit: a dispatch, her microphone, a question, the answer in the room, and the end. LiveKit's room is a
stand-in, Sarvam is made up on this machine; everything in between is the real thing."""

import asyncio
import json
from types import SimpleNamespace

import pytest
from livekit.rtc._proto.track_pb2 import AudioTrackFeature

from livekit import rtc

from tests.stand_in import written
from tests.worker_made_up_sarvam import SECRET, SILENCE, made_up, until  # noqa: F401 (made_up is a fixture)
from tests.worker_stand_ins import ANNA, CLUB, Sarvam, club_in, press
from worker import visit


class Room(rtc.EventEmitter):
    def __init__(self):
        super().__init__()
        self.remote_participants, self.told, self.published, self.streams = {}, [], [], {}
        self.local_participant = SimpleNamespace(publish_data=self._data, publish_track=self._track)

    def isconnected(self):
        return False

    def register_byte_stream_handler(self, topic, handler):
        self.streams[topic] = handler

    def unregister_byte_stream_handler(self, topic):
        del self.streams[topic]

    async def _data(self, payload, **how):
        self.told.append(json.loads(payload))

    async def _track(self, track, options):
        self.published.append(track.name)

    def says(self, participant, **message):
        packet = SimpleNamespace(data=json.dumps(message).encode(), topic="svaram", participant=participant)
        self.emit("data_received", packet)

    def of(self, kind):
        return [message for message in self.told if message["t"] == kind]


class Microphone:
    """Her live sound: one silent frame after the other, until it is closed."""

    async def __aiter__(self):
        while True:
            yield SimpleNamespace(frame=SILENCE)
            await asyncio.sleep(0.05)

    async def aclose(self):
        pass


@pytest.fixture
def called(tmp_path, monkeypatch, made_up, made_night):  # noqa: F811
    """What LiveKit hands to the job, and the club's store."""
    db, room, sarvam = club_in(tmp_path), Room(), Sarvam(writings=[written("He hid it."), written("He hid it again.")])
    monkeypatch.setenv("WORKER_DB", str(tmp_path / "club.db"))
    monkeypatch.setenv("WORKER_LIMIT", "10")
    monkeypatch.setattr(visit, "LEDGER", tmp_path / "ledger.jsonl")
    monkeypatch.setattr(visit, "Night", lambda: made_night)
    monkeypatch.setattr(type(made_night), "key_terms", lambda night, language: ["Shyam"])
    monkeypatch.setattr(visit, "AsyncSarvamAI", lambda api_subscription_key: sarvam)
    monkeypatch.setattr(visit, "live_sound", lambda track: Microphone())
    callbacks, connected = [], []

    async def connect(auto_subscribe):
        connected.append((auto_subscribe, set(room.streams)))

    job = SimpleNamespace(id="AJ_1", metadata=json.dumps({"person": ANNA}), room=SimpleNamespace(name=f"entry-{CLUB}-own-{ANNA}"))
    context = SimpleNamespace(
        job=job, room=room, connect=connect, add_shutdown_callback=callbacks.append,
        init_recording=lambda options: None, shutdown=lambda reason="": None,
    )
    return SimpleNamespace(context=context, db=db, room=room, sarvam=sarvam, callbacks=callbacks, connected=connected)


async def test_one_visit_from_the_dispatch_to_the_end(called, made_up, tmp_path):  # noqa: F811
    await visit.visit(called.context)
    room = called.room
    assert called.connected == [("subscribe_none", {"lk.agent.pre-connect-audio-buffer"})]  # listening before connecting
    assert room.published == [] and made_up.open == 0

    number = press(called.db, ANNA)
    publication = SimpleNamespace(
        name=f"ask-{number}", sid="TR_1", kind=rtc.TrackKind.KIND_AUDIO, set_subscribed=lambda yes: None,
        audio_features=[AudioTrackFeature.TF_AUTO_GAIN_CONTROL],
    )
    her = SimpleNamespace(identity=f"p-{ANNA}", kind=rtc.ParticipantKind.PARTICIPANT_KIND_STANDARD, track_publications={"TR_1": publication})
    room.emit("participant_connected", her)
    room.emit("track_subscribed", SimpleNamespace(sid="TR_1"), publication, her)
    await until(lambda: room.of("ear") and made_up.audio_seconds > 0.3)
    room.says(her, t="done", ask=number)
    await until(lambda: room.of("spoken"))
    assert [message["t"] for message in room.told] == ["ear", "heard", "thinking", "answer", "spoken"]
    assert room.of("heard")[0]["text"] == f"What is the {SECRET}?" and room.of("answer")[0]["text"] == "He hid it."
    assert room.published == ["svaram"] and made_up.texts == ["He hid it."]

    room.emit("track_unpublished", publication, her)
    await until(lambda: made_up.open == 0)
    assert room.told[-1] == {"t": "ear", "ask": number, "open": False}
    for end in called.callbacks:
        await end()
    assert room.streams == {}
    ledger = [json.loads(row) for row in (tmp_path / "ledger.jsonl").read_text().splitlines()]
    settled = {row["request"]: row for row in ledger}.values()
    assert {row["product"] for row in settled} == {"saaras:v4", "bulbul:v4-flash", "sarvam-prism", "sarvam-105b-conversations"}
    assert all(row["amount"] != "on its way" for row in settled)


async def test_a_job_that_ends_with_her_microphone_open_closes_the_ear(called, made_up):  # noqa: F811
    number = press(called.db, ANNA)
    publication = SimpleNamespace(name=f"ask-{number}", sid="TR_1", kind=rtc.TrackKind.KIND_AUDIO, set_subscribed=lambda yes: None, audio_features=[])
    her = SimpleNamespace(identity=f"p-{ANNA}", kind=rtc.ParticipantKind.PARTICIPANT_KIND_STANDARD, track_publications={"TR_1": publication})
    called.room.remote_participants = {her.identity: her}
    await visit.visit(called.context)
    called.room.emit("track_subscribed", SimpleNamespace(sid="TR_1"), publication, her)
    await until(lambda: made_up.open == 1)
    for end in called.callbacks:
        await end()
    await until(lambda: made_up.open == 0)


async def test_a_second_worker_in_the_same_room_goes_again_so_that_there_is_one_voice(called, made_up):  # noqa: F811
    first = SimpleNamespace(identity="agent-1", kind=rtc.ParticipantKind.PARTICIPANT_KIND_AGENT, track_publications={})
    number, went = press(called.db, ANNA), []
    publication = SimpleNamespace(name=f"ask-{number}", sid="TR_1", kind=rtc.TrackKind.KIND_AUDIO, set_subscribed=went.append, audio_features=[])
    her = SimpleNamespace(identity=f"p-{ANNA}", kind=rtc.ParticipantKind.PARTICIPANT_KIND_STANDARD, track_publications={"TR_1": publication})
    called.room.remote_participants = {"agent-1": first, her.identity: her}
    called.context.shutdown = lambda reason="": went.append("gone")
    await visit.visit(called.context)
    assert went == ["gone"]
    for end in called.callbacks:
        await end()
