"""The call of somebody who reads alone. It is open only while she asks aloud: from her press until the book goes on, she leaves or changes
over, and at the latest until a minute after her microphone closed. No page is relied on for that: LiveKit is asked whether a
microphone is open in her room.
"""

import asyncio
import logging
import math
from dataclasses import dataclass

log = logging.getLogger("server")

LOOKS = 4  # so many in the time that a call is given without a microphone


@dataclass
class _Call:
    pressed: float  # when she last pressed something
    used: float  # when a microphone was last seen open; before the first time, when she asked
    ends: float = math.inf  # the latest moment, once she has gone back to the book
    over: bool = False  # it is being closed, or closed


class HerCalls:
    """`link_of` gives the link of a person's book; `since_words` tells how many seconds ago Svaram heard words of theirs. Must be
    used inside a running loop."""

    def __init__(self, calls, link_of, since_words, times):
        self._calls, self._link_of, self._since_words, self._times = calls, link_of, since_words, times
        self._look_again = times.after_microphone / LOOKS
        self._of = {}  # person: their call, until LiveKit has closed it
        self._tasks = set()

    def open(self, person):
        """At her press on "Ask". One that is open already stays as it is."""
        now = _now()
        call = self._of[person] = _Call(pressed=now, used=now)
        self._begin(self._watch(person, call))

    def pressed(self, person):
        """Any press of hers; it holds an open microphone, and no call without one."""
        if person in self._of:
            self._of[person].pressed = _now()

    def ends_soon(self, person):
        """She asks no more, and stays where the answer may still be said."""
        call = self._of.get(person)
        if call:
            call.ends = min(call.ends, _now() + self._times.after_microphone - self._look_again)

    def close(self, person):
        call = self._of.get(person)
        if call and not call.over:
            call.over = True
            self._begin(self._close(person, call))

    def is_awake(self, person):
        """Whether she may enter it."""
        call = self._of.get(person)
        return call is not None and not call.over and call.ends == math.inf

    def may_be_open(self, person):
        return person in self._of and not self._of[person].over

    def open_now(self):
        """Everybody whose call LiveKit has not closed yet."""
        return set(self._of)

    def stop(self):
        for task in self._tasks:
            task.cancel()

    def _begin(self, what):
        task = asyncio.get_running_loop().create_task(what)
        self._tasks.add(task)
        task.add_done_callback(self._tasks.discard)

    async def _watch(self, person, call):
        while True:
            await asyncio.sleep(self._look_again)
            if call.over or self._of.get(person) is not call:
                return
            try:
                at_its_end = await self._is_at_its_end(person, call)
                if at_its_end and self._of.get(person) is call:  # she may have asked again while LiveKit was asked
                    return self.close(person)
            except Exception as problem:  # whatever it is, only its kind may stand in a log
                log.warning("person %s: nobody says whether their microphone is open: %s", person, type(problem).__name__)

    async def _is_at_its_end(self, person, call):
        if _now() >= call.ends:
            return True
        if await self._calls.is_used(self._link_of(person), person):
            call.used = _now()
        alive = max(call.pressed, _now() - self._since_words(person))
        without = self._times.after_microphone - self._look_again  # it was open for some of the time before this look
        return _now() - call.used >= without or _now() - alive >= self._times.longest_question

    async def _close(self, person, call):
        """Until LiveKit has done it, or she has asked again."""
        while self._of.get(person) is call:
            try:
                await self._calls.close_own_room(self._link_of(person), person)
            except Exception as problem:  # the same
                log.warning("person %s: their call is not closed yet: %s", person, type(problem).__name__)
                await asyncio.sleep(self._look_again)
                continue
            if self._of.get(person) is call:
                del self._of[person]


def _now():
    return asyncio.get_running_loop().time()
