"""A made-up Sarvam on this machine: its two web sockets, as LiveKit's plugin speaks to them. Nothing is paid."""

import asyncio
import base64
import functools
import json
import subprocess
from types import SimpleNamespace

import pytest
from aiohttp import web

from livekit import rtc
from livekit.plugins import sarvam

from worker import voice

SECRET = "zibbledorf"
SILENCE = rtc.AudioFrame(b"\x00\x00" * 800, 16_000, 1, 800)


class MadeUpSarvam:
    """Speaks both of Sarvam's web sockets, as the plugin expects them."""

    def __init__(self):
        self.asked, self.audio_seconds, self.flushes, self.texts, self.open = {}, 0.0, 0, [], 0
        self.breaks = False

    async def hear(self, request):
        socket = web.WebSocketResponse()
        await socket.prepare(request)
        self.asked, self.open = dict(request.query), self.open + 1
        async for message in socket:
            told = json.loads(message.data)
            if "audio" in told:
                self.audio_seconds += len(base64.b64decode(told["audio"]["data"])) / 2 / 16_000
            if told.get("type") == "flush":
                self.flushes += 1
                await self._writes(socket)
        self.open -= 1
        return socket

    async def _writes(self, socket):
        if self.breaks:
            await socket.send_json({"type": "error", "data": {"message": f"broken at {SECRET}", "code": 500}})
            return
        await socket.send_json({"type": "events", "data": {"signal_type": "START_SPEECH"}})
        await socket.send_json({"type": "odd", "data": {"transcript": SECRET}})
        await socket.send_str(f"not json, {SECRET}")
        await socket.send_json({"type": "data", "data": {"transcript": f"What is the {SECRET}?", "metrics": {}}})
        await socket.send_json({"type": "events", "data": {"signal_type": "END_SPEECH"}})

    async def speak(self, request):
        socket = web.WebSocketResponse()
        await socket.prepare(request)
        async for message in socket:
            told = json.loads(message.data)
            if told["type"] == "config":
                self.config = told["data"]
            if told["type"] == "text":
                self.texts.append(told["data"]["text"])
            if told["type"] == "flush" and self.breaks:
                await socket.send_json({"type": "error", "data": {"message": f"broken at {SECRET}", "code": 500}})
            elif told["type"] == "flush":
                sound = base64.b64encode(one_second()).decode()
                await socket.send_json({"type": "audio", "data": {"audio": sound}})
                await socket.send_json({"type": "event", "data": {"event_type": "final"}})
        return socket


@functools.cache
def one_second():
    tone = ["ffmpeg", "-v", "error", "-f", "lavfi", "-i", "sine=frequency=300:duration=1:sample_rate=24000", "-f", "mp3", "-"]
    return subprocess.run(tone, check=True, capture_output=True).stdout


@pytest.fixture
async def made_up(monkeypatch):
    here, app = MadeUpSarvam(), web.Application()
    app.add_routes([web.get("/hear", here.hear), web.get("/speak/v2", here.speak)])
    runner = web.AppRunner(app)
    await runner.setup()
    site = web.TCPSite(runner, "127.0.0.1", 0)
    await site.start()
    address = f"ws://127.0.0.1:{site._server.sockets[0].getsockname()[1]}"
    monkeypatch.setenv("SARVAM_API_KEY", "a-made-up-key")
    monkeypatch.setattr("livekit.plugins.sarvam.stt.SARVAM_STT_STREAMING_URL", f"{address}/hear")
    monkeypatch.setattr(voice, "sarvam", SimpleNamespace(TTS=functools.partial(sarvam.TTS, ws_url=f"{address}/speak")))
    yield here
    await runner.cleanup()


async def until(true):
    for _ in range(500):
        if true():
            return
        await asyncio.sleep(0.01)
    raise AssertionError("it did not come")
