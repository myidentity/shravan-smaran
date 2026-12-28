"""What somebody says aloud in a talk, on its way onto the pages of those of the others who read another language. `worker/aloud.py` asks for the line and looks at it;
here is who gets it, and when. `server/MESSAGES.md`, "Data messages in a discussion", `put_across`.

It hangs beside what Svaram does with the same words and is never in its way. Nothing of it is written down, neither in the store nor in a log.
"""

import asyncio
import logging
from dataclasses import dataclass

from worker.aloud import IN_TIME, names_met, put_across, words_given
from worker.asking import OutOfMoney

log = logging.getLogger(__name__)

LEFT_FOR_QUESTIONS = 2.0  # rupees: while the talk may spend less than this today no line is made, so that the lines stop first and Svaram can still be asked


@dataclass(frozen=True)
class Said:
    """A remark or a question, as the ear wrote it."""

    person: int
    language: str
    text: str
    at: float  # when its last word was said
    readers: dict  # {a language: who is there and reads it}


class Across:
    """`there`: who is in the call, as `Lead` keeps it. `tell(kind, people, **what)` hands a message to the pages of these people. `directions`: ((from, into), ...), those of
    `Limits.directions()`; in an open evening none of them holds."""

    def __init__(self, record, night, requests, there, tell, directions):
        self._record, self._night, self._requests, self._there, self._tell = record, night, requests, there, tell
        self._directions = () if not directions or record.is_evening() else directions
        self._waiting, self._works = {}, []  # {a speaker: what they said and no line has come of yet}, and for each speaker the task that takes one after the other

    def said(self, person, language, text, at):
        """Whoever is there now has heard it, and nobody else is told of it."""
        readers = self._readers(person, language)
        if not readers:
            return
        if person not in self._waiting:
            self._waiting[person] = asyncio.Queue()
            self._works.append(asyncio.create_task(self._one_by_one(self._waiting[person])))
        self._waiting[person].put_nowait(Said(person, language, text, at, readers))

    def _readers(self, speaker, language):
        readers = {}
        for person in sorted(self._there - {speaker}):
            theirs = self._language_of(person)
            if (language, theirs) in self._directions:
                readers.setdefault(theirs, []).append(person)
        return readers

    def _language_of(self, person):
        friend = self._record.friend(person)
        return friend and friend.language

    async def _one_by_one(self, waiting):
        while True:
            said = await waiting.get()
            try:
                await asyncio.gather(*(self._put(said, into, readers) for into, readers in said.readers.items()))
            except Exception as problem:  # its text may hold her words, so only its kind is logged
                log.error("discussion %s: what was said was put onto no page: %s", self._record.number, type(problem).__name__)

    async def _put(self, said, into, readers):
        try:
            self._requests.purse.check(LEFT_FOR_QUESTIONS)
        except OutOfMoney:
            return
        names, words = names_met(self._night, self._record.line()), words_given(self._night, said.language, into)
        friends = tuple(self._record.names().values())
        text = await put_across(said.text, said.language, into, names, friends, said.at + IN_TIME, self._requests, words)
        readers = [person for person in readers if person in self._there and self._language_of(person) == into]
        if text and readers:
            self._tell("put_across", readers, person=said.person, language=said.language, text=text, said=said.text)

    async def close(self):
        for work in self._works:
            work.cancel()
        await asyncio.gather(*self._works, return_exceptions=True)
