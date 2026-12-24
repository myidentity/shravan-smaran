"""Sarvam's ear for ONE open microphone. It is connected when the microphone's track comes and closed when it goes: an
ear that is left open costs money although nobody speaks.
"""

import asyncio
import logging

from livekit.agents.stt import SpeechEventType
from livekit.agents.types import APIConnectOptions
from livekit.plugins import sarvam

from book.languages import LANGUAGES
from book.prices import hearing_cost
from worker.alarm import now
from worker.asking import OutOfMoney
from worker.plain_letters import plain_letters

log = logging.getLogger(__name__)

MODEL = "saaras:v4"
RATE = 16_000  # the live ear takes 8000 or 16000 and nothing else
HELD = 10.0  # seconds of hearing that are held in the ledger at a time
TOO_LITTLE = 0.001
TRIES = 3  # so many connections in a row may break at once; then it cannot hear
STOOD = 5.0  # seconds after which a connection that breaks is simply made anew
CONNECT_SECONDS = 5.0
LOOK_AGAIN = 0.02
NOTICES_AFTER = 0.5  # seconds from her last word until the ear says that she has stopped, where it does not say how long


class Listening:
    """One connection to Sarvam's ear."""

    def __init__(self, language, key_terms):
        self._ear = sarvam.STT(
            model=MODEL,
            language=LANGUAGES[language].sarvam_code,
            keyterms=key_terms,
            sample_rate=RATE,
            flush_signal=True,
        )
        self._stream = self._ear.stream(conn_options=APIConnectOptions(max_retry=0, timeout=CONNECT_SECONDS))

    def push(self, frame):
        self._stream.push_frame(frame)

    def flush(self):
        self._stream.flush()

    async def connected(self):
        """Wait until the connection stands. The kit has no word for it, so its socket is looked at."""
        while self._stream._ws is None:
            await asyncio.sleep(LOOK_AGAIN)

    def __aiter__(self):
        return aiter(self._stream)

    async def close(self):
        await self._stream.aclose()
        await self._ear.aclose()


class Ear:
    """Hears from the moment it is made until `close`. `hearer` is told: ear_open, speech_began, words, speech_ended,
    and ear_lost when it cannot hear any more. `names` keep their capitals where it writes one on every word."""

    def __init__(self, listen, purse, hearer, names=()):
        self._listen, self._purse, self._hearer, self._names = listen, purse, hearer, names
        self._opened, self._closed_at = now(), None
        self._sound = 0.0  # seconds of sound that were handed over
        self._paid = 0.0
        self._listening = None
        self._not_ready = []  # the sound from before the connection stood
        self._pushed = 0.0  # seconds of sound that this connection was given
        self._last_word = 0.0  # the second of that sound at which she fell quiet
        self._ready = False
        self._tasks = [asyncio.create_task(self._pay())]

    @property
    def seconds(self):
        """How long this ear has heard. Sound kept from before the track came counts as well."""
        until = now() if self._closed_at is None else self._closed_at
        return max(until - self._opened, self._sound)

    def push(self, frame):
        if self._closed_at is not None:
            return
        self._sound += frame.duration
        if not self._ready:
            self._not_ready.append(frame)
        if self._listening:
            self._give(frame)

    def _give(self, frame):
        self._pushed += frame.duration
        self._listening.push(frame)

    def flush(self):
        """She has pressed "Done": write down now what was heard so far."""
        if self._listening:
            self._listening.flush()

    async def close(self):
        if self._closed_at is not None:
            return
        self._closed_at = now()
        ending = [task for task in self._tasks if task is not asyncio.current_task()]
        for task in ending:
            task.cancel()
        await asyncio.gather(*ending, return_exceptions=True)
        await self._disconnect()

    async def _pay(self):
        """Hold ten seconds, connect, settle at what was used, hold the next ten."""
        try:
            while True:
                with self._purse.take(MODEL, hearing_cost(HELD)) as entry:
                    if len(self._tasks) == 1:
                        self._tasks.append(asyncio.create_task(self._hear()))
                    try:
                        while (left := HELD - (self.seconds - self._paid)) > TOO_LITTLE:
                            await asyncio.sleep(left)
                    finally:
                        used = self.seconds - self._paid
                        self._paid += used
                        entry.settle(f"{used:.1f} s", hearing_cost(used))
        except OutOfMoney:
            await self._lose("the money limit is reached")

    async def _hear(self):
        broken = 0
        while broken < TRIES:
            readiness, began = None, now()
            try:
                self._connect()
                readiness = asyncio.create_task(self._tell_when_ready())
                async for event in self._listening:
                    self._pass_on(event)
            except Exception as problem:  # its text may hold what was heard, so only its kind is logged
                log.warning("the ear broke: %s", type(problem).__name__)
            finally:
                if readiness:
                    readiness.cancel()
            broken = 0 if now() - began >= STOOD else broken + 1
            self._hearer.speech_ended()
            await self._disconnect()
        await self._lose("the connection cannot be kept")

    def _connect(self):
        self._ready = False
        self._pushed = 0.0
        self._listening = self._listen()
        for frame in self._not_ready:
            self._give(frame)

    async def _tell_when_ready(self):
        await self._listening.connected()
        self._ready, self._not_ready = True, []
        self._hearer.ear_open()

    def _pass_on(self, event):
        if event.type == SpeechEventType.START_OF_SPEECH:
            self._hearer.speech_began()
        elif event.type == SpeechEventType.FINAL_TRANSCRIPT:
            heard = event.alternatives[0]
            self._last_word = heard.end_time
            self._hearer.words(plain_letters(heard.text.strip(), self._names))
        elif event.type == SpeechEventType.END_OF_SPEECH:
            self._hearer.speech_ended(self._quiet_for())

    def _quiet_for(self):
        """Seconds since her last word, counted in the sound itself."""
        last_word, self._last_word = self._last_word, 0.0
        return max(0.0, self._pushed - last_word) if last_word else NOTICES_AFTER

    async def _disconnect(self):
        listening, self._listening = self._listening, None
        if listening:
            try:
                await listening.close()
            except Exception as problem:
                log.warning("the ear did not close well: %s", type(problem).__name__)

    async def _lose(self, reason):
        log.warning("the ear is closed: %s", reason)
        await self.close()
        self._hearer.ear_lost()
