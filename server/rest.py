"""Calls that nobody uses. LiveKit counts the minutes of whoever is in a room, used or not, and when they are used up nobody
can talk any more. So a room in which nobody has stirred for a while is closed, and no pass is given for it until somebody
there presses something again. Whoever comes back into it with a pass from before is put out by `minutes.py`.

A page lets its own call go a little sooner, by its own clock. This is for the page that does not.
"""

import asyncio
import logging

from server.moves import READING_PLACES

log = logging.getLogger("server")


def _room(person):
    """(club, whose own room it is or None for the club's); None at the door, where there is no call."""
    if person.place == "room":
        return person.club, None
    return (person.club, person.id) if person.place in READING_PLACES else None


class Rest:
    """`link_of` gives a club's link; `talks` knows of its discussion; `since_words` tells how many seconds ago Svaram heard
    words of a person's in private. Must be used inside a running loop."""

    def __init__(self, calls, link_of, talks, since_words, times):
        self._calls, self._link_of, self._talks, self._times = calls, link_of, talks, times
        self._since_words = since_words
        self._watches = {}  # room: the task that counts since somebody last stirred there
        self._awake = set()  # rooms that may be open; in every other one nobody has any business

    def stirred(self, person):
        """They have pressed something, or the book has moved on for them. The call of their place is awake."""
        room = _room(person)
        if room is None:
            return
        self._awake.add(room)
        if room in self._watches:
            self._watches[room].cancel()
        self._watches[room] = asyncio.get_running_loop().create_task(self._watch(*room))

    def is_awake(self, person):
        return _room(person) in self._awake

    def may_be_open(self, club, person):
        """The own room of this person, or the club's for None."""
        return (club, person) in self._awake

    def stop(self):
        for watch in self._watches.values():
            watch.cancel()

    async def _watch(self, club, person):
        """Waits until the room has been quiet for long enough, then closes it. If LiveKit does not answer, once more. A
        discussion ends before its room is closed; the words that Svaram hears in it hold it as an open microphone does. Words
        in private count like a press."""
        clock, link, times = asyncio.get_running_loop().time, self._link_of(club), self._times
        most = times.longest_talk if person is None else times.longest_question
        longest = clock() + most
        wait = times.rest
        while True:
            await asyncio.sleep(wait)
            wait = times.look_again
            try:
                if person is not None:
                    longest = max(longest, clock() - self._since_words(person) + most)
                left = longest - clock()
                if left > 0 and (held := await self._held(link, club, person)):
                    wait = min(held, left)
                    continue
                if person is None:
                    self._talks.come_to_rest(club, "quiet" if left > 0 else "too_long")
                self._awake.discard((club, person))
                await self._close(link, person)
                return log.info("club %s: the call of %s rests", club, person or "the room")
            except Exception as problem:  # whatever it is, only its kind may stand in a log
                log.warning("the call of %s in club %s is not closed yet: %s", person or "the room", club, type(problem).__name__)

    async def _held(self, link, club, person):
        """For how many seconds the room is not to be closed, because it is used; 0: it is not used."""
        words = self._talks.held(club) if person is None else self._times.rest - self._since_words(person)
        if words > 0:
            return words
        return self._times.look_again if await self._calls.is_used(link, person) else 0

    def _close(self, link, person):
        return self._calls.close_club_room(link) if person is None else self._calls.close_own_room(link, person)
