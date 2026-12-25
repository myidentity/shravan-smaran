"""The sound of answers in writing: each is made once, when somebody first wants to hear it, and forgotten after an hour.

It is a WAV without a length, for nobody knows the length while it is being made. A browser that is given its address plays it before the end
(measured in Chromium: from about five seconds of sound on; an MP3 only when it is whole), and a page that reads it piece by piece can play the first one,
for behind the head there is nothing but samples.
"""

import asyncio
import struct

from worker.voice import RATE, Speech, make

KIND = "audio/wav"
KEPT_FOR = 3600.0  # seconds
MOST_KEPT = 200  # answers; one is about half a million bytes
NO_LENGTH = 0xFFFFFFFF
SAMPLE = 2  # bytes


class Sounds:
    """`synthesize(text, language)` gives frames, as in `worker/voice.py`."""

    def __init__(self, synthesize):
        self._synthesize = synthesize
        self._kept = {}  # {the word of its address: (its Speech, the alarm at which it is forgotten)}, the oldest first
        self._making = set()

    async def sound(self, word, text, language, purse):
        """(its kind, its bytes piece by piece) as soon as there is sound. Raises OutOfMoney or VoiceFailed when there will be none; the
        pieces raise VoiceFailed when the voice breaks off."""
        speech = self._kept[word][0] if word in self._kept else self._begin(word, text, language, purse)
        await speech.begun()
        return KIND, _wav(speech)

    def _begin(self, word, text, language, purse):
        speech = Speech(text)
        self._kept[word] = speech, asyncio.get_running_loop().call_later(KEPT_FOR, self._forget, word)
        if len(self._kept) > MOST_KEPT:
            self._forget(next(iter(self._kept)))
        task = asyncio.create_task(self._make(word, speech, language, purse))
        self._making.add(task)
        task.add_done_callback(self._making.discard)
        return speech

    async def _make(self, word, speech, language, purse):
        failure = await make(speech, self._synthesize(speech.text, language), purse)
        if failure and self._kept.get(word, (None,))[0] is speech:
            self._forget(word)
        speech.end(failure)

    def _forget(self, word):
        """Whoever is hearing it hears it to the end."""
        _, alarm = self._kept.pop(word)
        alarm.cancel()

    async def close(self):
        for word in list(self._kept):
            self._forget(word)
        for task in list(self._making):
            task.cancel()
        await asyncio.gather(*self._making, return_exceptions=True)


async def _wav(speech):
    before = _head()
    async for frame in speech.sound():
        yield before + bytes(frame.data)
        before = b""


def _head():
    """The head of a WAV: one channel, whole numbers of two bytes, and a length that says "to the end"."""
    form = struct.pack("<4sIHHIIHH", b"fmt ", 16, 1, 1, RATE, RATE * SAMPLE, SAMPLE, 8 * SAMPLE)
    return struct.pack("<4sI4s", b"RIFF", NO_LENGTH, b"WAVE") + form + struct.pack("<4sI", b"data", NO_LENGTH)
