"""The sound that a browser recorded before the track stood, through the real kit: read, and brought to the ear's rate."""

import subprocess
from types import SimpleNamespace

import pytest

from livekit import rtc

from worker.room import SoundFromBefore, for_the_ear


def frames(rate, channels, count=20, milliseconds=50):
    samples = rate * milliseconds // 1000
    return [rtc.AudioFrame(b"\x01\x00" * samples * channels, rate, channels, samples) for _ in range(count)]


@pytest.mark.parametrize("rate, channels", [(16_000, 1), (48_000, 1), (48_000, 2), (24_000, 1), (16_000, 2)])
async def test_every_sound_comes_to_the_ears_rate_on_one_channel(rate, channels):
    ready = for_the_ear(frames(rate, channels))
    assert {(frame.sample_rate, frame.num_channels) for frame in ready} == {(16_000, 1)}
    assert sum(frame.duration for frame in ready) == pytest.approx(1.0, abs=0.03)


async def test_no_sound_stays_no_sound():
    assert for_the_ear([]) == []


class Reader:
    """One byte stream as LiveKit hands it over."""

    def __init__(self, track, sound):
        attributes = {"trackId": track, "sampleRate": "48000", "channels": "1"}
        self.info = SimpleNamespace(attributes=attributes, mime_type="audio/webm;codecs=opus")
        self._sound = sound

    async def __aiter__(self):
        for start in range(0, len(self._sound), 1000):
            yield self._sound[start : start + 1000]


async def test_what_the_browser_recorded_is_read_for_its_track():
    tone = ["ffmpeg", "-v", "error", "-f", "lavfi", "-i", "sine=frequency=300:duration=1", "-c:a", "libopus", "-f", "webm", "-"]
    webm = subprocess.run(tone, check=True, capture_output=True).stdout
    handlers = {}
    room = SimpleNamespace(
        isconnected=lambda: False,
        register_byte_stream_handler=handlers.__setitem__,
        unregister_byte_stream_handler=handlers.pop,
    )
    sound = SoundFromBefore(room)
    handlers["lk.agent.pre-connect-audio-buffer"](Reader("TR_1", webm), "p-1")
    ready = await sound("TR_1")
    await sound.close()
    assert sum(frame.duration for frame in ready) == pytest.approx(1.0, abs=0.1)
    assert ready[0].sample_rate == 16_000 and handlers == {}
