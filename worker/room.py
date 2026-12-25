"""LiveKit's side of a room: the microphones' tracks, the messages, and Svaram's loudspeaker; and of one person's private room."""

import asyncio
import json
import logging

from livekit import rtc
from livekit.agents.voice.room_io._pre_connect_audio import PreConnectAudioHandler
from livekit.rtc._proto.track_pb2 import AudioTrackFeature

from server.settings import TOPIC, identity
from worker.ear import RATE as EAR_RATE
from worker.voice import RATE as VOICE_RATE

log = logging.getLogger(__name__)

FRAME_MS = 50
BUFFER_COMES_WITHIN = 3.0  # seconds, for the sound that was recorded before the track stood
BUFFER_MAY_BE_OLD = 10.0
TRACK = "svaram"


class Call:
    """What every room of Svaram's has: microphones whose sound is handed on, and messages that go out in order.
    `sound_of(track)` gives the live frames of a track, `sound_from_before(track's id)` what the browser recorded before the
    track stood."""

    def __init__(self, room, sound_of, sound_from_before):
        self._room, self._sound_of, self._sound_from_before = room, sound_of, sound_from_before
        self._open = {}  # {track's id: (who listens to it, the task that hands on its sound)}
        self._ending = set()
        self._outbox = asyncio.Queue()
        self._sending = asyncio.create_task(self._send())

    def has_another_worker(self):
        """Two dispatches can cross. Who comes second leaves, or there would be two voices."""
        agent = rtc.ParticipantKind.PARTICIPANT_KIND_AGENT
        return any(participant.kind == agent for participant in self._room.remote_participants.values())

    def _begin_to_hear(self, track, publication, listener):
        sound = self._sound_of(track)  # from now on, so that nothing is lost while the sound from before is awaited
        buffered = AudioTrackFeature.TF_PRECONNECT_BUFFER in publication.audio_features
        task = asyncio.create_task(self._hand_on(publication.sid, sound, buffered, listener))
        self._open[publication.sid] = listener, task

    async def _hand_on(self, track, sound, buffered, listener):
        try:
            if buffered:
                for frame in await self._from_before(track):
                    listener.hear(frame)
            async for event in sound:
                listener.hear(event.frame)
        except Exception as problem:
            log.error("a microphone could not be followed: %s", type(problem).__name__)
        finally:
            await sound.aclose()

    async def _from_before(self, track):
        try:
            return await self._sound_from_before(track)
        except Exception as problem:  # then only the live sound is heard
            log.warning("the sound from before the track did not come: %s", type(problem).__name__)
            return []

    def _end_to_hear(self, publication):
        """Gives back who listened to this track, or None."""
        listener, task = self._open.pop(publication.sid, (None, None))
        if task:
            task.cancel()
            self._ending.add(task)
            task.add_done_callback(self._ending.discard)
        return listener

    def _tell(self, message, identities):
        """Send this to the pages of these people, after everything that was told before. An empty list is everybody."""
        self._outbox.put_nowait((json.dumps(message, ensure_ascii=False), identities))

    async def _send(self):
        while True:
            message, identities = await self._outbox.get()
            try:
                await self._room.local_participant.publish_data(
                    message, reliable=True, topic=TOPIC, destination_identities=identities
                )
            except Exception as problem:  # its text may hold the message, so only its kind is logged
                log.warning("a message did not reach the page: %s", type(problem).__name__)

    async def close(self):
        tasks = [self._sending, *(task for _, task in self._open.values()), *self._ending]
        for task in tasks:
            task.cancel()
        await asyncio.gather(*tasks, return_exceptions=True)


class PrivateRoom(Call):
    def __init__(self, room, desk, person, sound_of, sound_from_before):
        super().__init__(room, sound_of, sound_from_before)
        self._desk, self._her = desk, identity(person)
        room.on("participant_connected", self._came)
        room.on("participant_disconnected", self._went)
        room.on("track_published", self._published)
        room.on("track_subscribed", self._subscribed)
        room.on("track_unsubscribed", lambda track, publication, participant: self._track_went(publication))
        room.on("track_unpublished", lambda publication, participant: self._track_went(publication))
        room.on("data_received", self._received)

    def look_around(self):
        """Once, after connecting: she may be here already, with her microphone open."""
        for participant in list(self._room.remote_participants.values()):
            self._came(participant)

    def _came(self, participant):
        if participant.identity == self._her:
            self._desk.she_came()
            for publication in list(participant.track_publications.values()):
                self._published(publication, participant)

    def _went(self, participant):
        if participant.identity == self._her:
            self._desk.she_went()

    def _published(self, publication, participant):
        """Nothing is subscribed to by itself: only the microphone of a press of hers."""
        if participant.identity != self._her or publication.kind != rtc.TrackKind.KIND_AUDIO:
            log.warning("not heard: a track of somebody else, or one without sound")
        elif self._desk.press_of(publication.name):
            publication.set_subscribed(True)

    def _subscribed(self, track, publication, participant):
        talk = self._desk.microphone_came(publication.name)
        if talk:
            self._begin_to_hear(track, publication, talk)

    def _track_went(self, publication):
        talk = self._end_to_hear(publication)
        if talk:
            self._desk.microphone_went(talk)

    def _received(self, packet):
        if packet.topic == TOPIC and packet.participant and packet.participant.identity == self._her:
            self._desk.page_says(packet.data)

    def tell(self, message):
        """Send this to her page."""
        self._tell(message, [self._her])


def live_sound(track):
    return rtc.AudioStream.from_track(track=track, sample_rate=EAR_RATE, num_channels=1, frame_size_ms=FRAME_MS)


class SoundFromBefore:
    """What her browser recorded before the track stood. Must be made before the room is connected."""

    def __init__(self, room):
        self._handler = PreConnectAudioHandler(room, timeout=BUFFER_COMES_WITHIN, max_delta_s=BUFFER_MAY_BE_OLD)
        self._handler.register()

    async def __call__(self, track):
        return for_the_ear(await self._handler.wait_for_data(track))

    async def close(self):
        await self._handler.aclose()


def for_the_ear(frames):
    """The same sound at the ear's rate, on one channel."""
    ready, resampler = [], None
    for frame in frames:
        frame = rtc.AudioFrame(_one_channel(frame), frame.sample_rate, 1, frame.samples_per_channel)
        if frame.sample_rate == EAR_RATE:
            ready.append(frame)
            continue
        resampler = resampler or rtc.AudioResampler(frame.sample_rate, EAR_RATE, num_channels=1)
        ready += resampler.push(frame)
    return ready + (resampler.flush() if resampler else [])


def _one_channel(frame):
    return frame.data.tobytes() if frame.num_channels == 1 else frame.data[:: frame.num_channels].tobytes()


class Loudspeaker:
    """Svaram's track in the room. It is published when her microphone is first open, not while the book plays."""

    def __init__(self, room):
        self._room = room
        self._source = rtc.AudioSource(VOICE_RATE, 1)
        self._publishing = None

    def publish(self):
        failed = self._publishing and self._publishing.done() and self._publishing.exception()
        if self._publishing is None or failed:
            self._publishing = asyncio.create_task(self._publish())

    async def _publish(self):
        track = rtc.LocalAudioTrack.create_audio_track(TRACK, self._source)
        options = rtc.TrackPublishOptions(source=rtc.TrackSource.SOURCE_MICROPHONE)
        await self._room.local_participant.publish_track(track, options)

    async def play(self, frame):
        self.publish()
        await asyncio.shield(self._publishing)
        await self._source.capture_frame(frame)

    async def played_out(self):
        await self._source.wait_for_playout()

    def clear(self):
        self._source.clear_queue()

    async def close(self):
        if self._publishing:
            self._publishing.cancel()
        await self._source.aclose()
