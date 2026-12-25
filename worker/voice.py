"""Svaram's voice in the room: made by Sarvam's bulbul, kept in memory so that "again" costs nothing, and able to say
what it was saying when a word was heard.
"""

import asyncio
import logging
from dataclasses import dataclass

import aiohttp
from livekit.agents.types import APIConnectOptions
from livekit.plugins import sarvam

from book.languages import LANGUAGES
from book.prices import speech_cost
from worker.alarm import now
from worker.asking import OutOfMoney

log = logging.getLogger(__name__)

MODEL = "bulbul:v4-flash"
SPEAKER = "aparna_en_companion"  # the same voice in every language
RATE = 24_000
ECHO_LASTS = 0.8  # seconds after the last word in which it can still come back through the microphone
FIRST_SOUND = 8.0  # seconds after which a voice that has not begun counts as failed
NEXT_SOUND = 5.0
MOST_KEPT = 30  # texts in memory; the oldest goes first


class VoiceFailed(Exception):
    """The voice did not come, or broke off."""


class SarvamVoice:
    """Sarvam's text to speech, one kit object for each language."""

    def __init__(self, http=None, key=None):
        """`http`: the web session it uses; without one it opens its own. `key`: Sarvam's; without it the kit looks for it in the
        environment."""
        self._http, self._own_http, self._key = http, None, key
        self._voices = {}

    async def __call__(self, text, language):
        """The sound of the text, frame by frame, as it is made."""
        if self._http is None:
            self._http = self._own_http = aiohttp.ClientSession()
        if language not in self._voices:
            self._voices[language] = sarvam.TTS(
                model=MODEL,
                speaker=SPEAKER,
                target_language_code=LANGUAGES[language].sarvam_code,
                speech_sample_rate=RATE,
                api_key=self._key,
                http_session=self._http,
            )
        stream = self._voices[language].stream(conn_options=APIConnectOptions(max_retry=0, timeout=FIRST_SOUND))
        try:
            stream.push_text(text)
            stream.end_input()
            async for made in stream:
                yield made.frame
        finally:
            await stream.aclose()

    async def close(self):
        for voice in self._voices.values():
            await voice.aclose()
        if self._own_http:
            await self._own_http.close()


class Speech:
    """The sound of one text, as far as it is made."""

    def __init__(self, text):
        self.text = text
        self.frames = []
        self.failure = None
        self.whole = False
        self._news = asyncio.Event()

    def add(self, frame):
        self.frames.append(frame)
        self._news.set()

    def end(self, failure=None):
        self.failure = failure
        self.whole = failure is None
        self._news.set()

    async def begun(self):
        """Wait for the first sound. Raises OutOfMoney or VoiceFailed when there will be none."""
        await self._until(1)
        if not self.frames:
            self._raise()

    async def sound(self):
        """Every frame, from the first one."""
        place = 0
        while True:
            await self._until(place + 1)
            if place == len(self.frames):
                break
            yield self.frames[place]
            place += 1
        if self.failure:
            self._raise()

    async def _until(self, count):
        while len(self.frames) < count and not self.whole and not self.failure:
            self._news.clear()
            await self._news.wait()

    def _raise(self):
        raise self.failure if isinstance(self.failure, OutOfMoney) else VoiceFailed()


async def make(speech, sound, purse):
    """Fill the speech with this sound, frame by frame, paid by its characters. Gives back what went wrong, or None; whoever called it
    then ends the speech."""
    try:
        cost = speech_cost(len(speech.text))
        with purse.take(MODEL, cost) as entry:
            await _fill(speech, sound)
            entry.settle(f"{len(speech.text)} characters", cost)
    except Exception as problem:  # its text may hold the answer, so only its kind is logged
        log.warning("no voice: %s", type(problem).__name__)
        return problem


async def _fill(speech, sound):
    try:
        while True:
            try:
                speech.add(await asyncio.wait_for(anext(sound), NEXT_SOUND if speech.frames else FIRST_SOUND))
            except StopAsyncIteration:
                break
    finally:
        await sound.aclose()
    if not speech.frames:
        raise VoiceFailed


@dataclass
class Said:
    text: str
    ended: float | None = None  # None while it is being said


class Voice:
    """Says one text at a time. `synthesize(text, language)` gives frames, `loudspeaker` plays them into the room."""

    def __init__(self, purse, synthesize, loudspeaker):
        self._purse, self._synthesize, self._loudspeaker = purse, synthesize, loudspeaker
        self._kept = {}  # {(language, text): its sound}
        self._making = set()
        self._said = None

    def speech(self, text, language):
        """The sound of this text: from memory, or being made from now on."""
        speech = self._kept.get((language, text))
        if speech is None:
            speech = self._kept[language, text] = Speech(text)
            task = asyncio.create_task(self._make(speech, language))
            self._making.add(task)
            task.add_done_callback(self._making.discard)
            if len(self._kept) > MOST_KEPT:
                del self._kept[next(iter(self._kept))]
        return speech

    async def _make(self, speech, language):
        """Let the voice make the whole text, also when it is stopped half way: it may be asked for again."""
        failure = await make(speech, self._synthesize(speech.text, language), self._purse)
        if failure:
            self._kept.pop((language, speech.text), None)
        speech.end(failure)

    async def play(self, speech):
        """Say it to the end. `stop` ends it early; then this returns as well."""
        said = self._said = Said(speech.text)
        try:
            async for frame in speech.sound():
                await self._loudspeaker.play(frame)
                if said.ended is not None:
                    return
            await self._loudspeaker.played_out()
        except VoiceFailed:
            await self._loudspeaker.played_out()
            raise
        finally:
            if said.ended is None:
                self.stop()

    def stop(self):
        """Be silent at once."""
        if self._said and self._said.ended is None:
            self._said.ended = now()
            self._loudspeaker.clear()

    def was_saying(self, moment):
        """What Svaram was saying at this moment or shortly before it; an empty text if it was silent."""
        if self._said and (self._said.ended is None or moment <= self._said.ended + ECHO_LASTS):
            return self._said.text
        return ""

    async def close(self):
        self.stop()
        for task in list(self._making):
            task.cancel()
        await asyncio.gather(*self._making, return_exceptions=True)
