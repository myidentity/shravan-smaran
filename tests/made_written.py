"""Stands in the place of `worker.written.WrittenAnswers`: answers every question in writing at once, asks nobody, costs nothing."""

import asyncio
import io
import wave

BOOK = "The key was under the mat."


class MadeWritten:
    """`taken` holds what the server handed over. A test sets `no`, `used_up`, `later` and `answer`."""

    def __init__(self):
        self.taken = []  # (person, ask, text, whose)
        self.no = None  # what `refuses` says
        self.used_up = None  # what `over` says
        self.later = 0.05  # seconds until an answer is there
        self.answer = {"kind": "answer", "text": "He hid it under the mat.", "book": BOOK, "sound": "a-long-random-word"}
        self._told = {}
        self._under_way = set()
        self.closed = False
        self.a_visit = True  # what `a_visit_is_left` says
        self.open_evenings = []  # the rooms it was told of
        self.again = []  # (person, the numbers of their questions) that were to be asked once more

    def refuses(self, person, whose):
        return self.no

    def take(self, person, ask, text, whose, tell):
        self.taken.append((person, ask, text, whose))
        task = asyncio.get_running_loop().create_task(self._tell(ask, tell))
        self._under_way.add(task)
        task.add_done_callback(self._under_way.discard)

    async def _tell(self, ask, tell):
        await asyncio.sleep(self.later)
        self._told.setdefault(ask, dict(self.answer))
        tell({"t": "written", **self._told[ask]})

    def ask_again(self, person, questions, told):
        self.again.append((person, questions))
        self.told = told

    def a_visit_is_left(self, open_ones):
        self.open_evenings = list(open_ones)
        return self.a_visit

    def over(self, whose):
        return self.used_up

    async def sound(self, word):
        if word != self.answer["sound"]:
            return None
        return "audio/wav", _once(_silence())

    async def close(self):
        self.closed = True
        for task in self._under_way:
            task.cancel()


async def _once(data):
    yield data


def _silence(seconds=1.0, rate=8000):
    file = io.BytesIO()
    with wave.open(file, "wb") as sound:
        sound.setnchannels(1)
        sound.setsampwidth(2)
        sound.setframerate(rate)
        sound.writeframes(b"\0\0" * int(seconds * rate))
    return file.getvalue()
