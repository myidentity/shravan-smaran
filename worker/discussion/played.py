"""Leela, Arun and Dev at the open evening, whom the app plays: this leads their turns, one after the other. `server/MESSAGES.md`, "What the three say".

The page plays a turn and says when it is over; then it goes to Svaram as what a person has said (`Lead.take_turn`), and from there everything is as with a
person. Nothing here knows of a turn whether the story has it so. No word of a turn is made or changed here: they were made once (`book/evening.py`).
"""

import asyncio
import json
import logging
import math
from dataclasses import dataclass

from worker.alarm import now
from worker.voice import ECHO_LASTS

log = logging.getLogger(__name__)

WAITS_FOR_THE_PAGE = 3.0  # seconds after the length of a turn: by then it is over, whatever the page says
A_DECISION_TAKES = 12.0  # at most; then the next one is not kept waiting any longer
QUIET_BEFORE = 2.0  # seconds in which nobody has spoken, before one of them begins
TYPES_FOR = 30.0  # seconds after her page has said that she types; it says so again while letters come
LOOK_AGAIN = 0.1


@dataclass
class Sounded:
    """A turn as it was heard in the room, from when to when."""

    text: str
    began: float
    ended: float = math.inf


class Played:
    """Stands between the room and Svaram's `Lead`: the room tells it what it tells a lead, and it hands everything on. `tell(message)` tells every page."""

    def __init__(self, record, evening, tell):
        self._record, self._evening, self._tell_pages = record, evening, tell
        self._people = record.played()
        self._lead = self._leading = None
        self._there = asyncio.Event()  # she is in the call and can be told
        self._turn = None  # the one that is being said
        self._has_begun = False  # her page has said so
        self._changed = asyncio.Event()  # it is over, or was stopped
        self._was_stopped = False
        self._sounded = []
        self._none_is_left = False
        self._types_until = 0.0

    def begin(self, lead):
        self._lead = lead
        self._leading = asyncio.create_task(self._lead_them())

    # What the room tells

    def came(self, person):
        self._lead.came(person)
        self._there.set()
        if self._none_is_left:
            self._tell(None)
        elif self._turn and not self._has_begun:  # the first word may have been lost, for she was not quite there yet
            self._tell(self._turn.number)

    def went(self, person):
        """What is being said now is said to nobody."""
        self._lead.went(person)
        self._there.clear()
        self._stop()

    def microphone_came(self, person):
        return self._lead.microphone_came(person)

    def microphone_went(self, member):
        self._lead.microphone_went(member)

    def page_says(self, person, data):
        message = _read(data)
        t, number = message.get("t"), message.get("number")
        if t == "turn_began":
            self._began(number)
        elif t == "turn_over":
            self._is_over(number)
        elif t == "types":
            self._types(message.get("on") is True)
        else:
            self._lead.page_says(person, data)
            if self._lead.somebody_asks:
                self._stop()

    def _types(self, is_typing):
        """She writes a question: nobody begins meanwhile, and whoever speaks is silent."""
        self._types_until = now() + TYPES_FOR if is_typing else 0.0
        if is_typing:
            self._stop()

    # What it is asked

    def was_saying(self, moment):
        """What one of them said then, and may come back through her microphone."""
        return " ".join(one.text for one in self._sounded if one.began <= moment <= one.ended + ECHO_LASTS)

    # One after the other

    async def _lead_them(self):
        try:
            for turn in self._evening.turns:
                if turn.number > self._record.turns_over() and not await self._bring(turn):
                    return
            await self._until_free()
            self._none_is_left = True
            self._tell(None)
        except Exception as problem:  # whatever it is, she can talk and ask; only its kind may stand in a log
            log.error("discussion %s: the turns ended early: %s", self._record.number, type(problem).__name__)

    async def _bring(self, turn):
        """From its first word until it is decided what Svaram makes of it. False: the money has come to its end, and none follows."""
        person = self._people[turn.who]
        language = self._record.friend(person).language
        while True:
            await self._until_free()
            if self._lead.is_out_of_money:
                return False
            if await self._say(turn, language):
                break
        self._record.turn_is_over(turn.number)
        self._record.heard()
        decided = self._lead.take_turn(person, language, turn.said[language], turn.said["en"])
        try:
            await asyncio.wait_for(decided, A_DECISION_TAKES)
        except TimeoutError:
            log.warning("discussion %s: turn %s is not decided yet, and the next one begins", self._record.number, turn.number)
        return True

    async def _until_free(self):
        """She is there, and nobody speaks, types or asks, she neither nor Svaram, and nobody has for a moment."""
        while not (self._there.is_set() and self._lead.is_free(QUIET_BEFORE) and now() >= self._types_until):
            if self._lead.is_out_of_money:
                return
            await asyncio.sleep(LOOK_AGAIN)

    async def _say(self, turn, language):
        """Says whether it was said to its end."""
        self._turn, self._has_begun, self._was_stopped = turn, False, False
        self._changed.clear()
        self._sounded.append(Sounded(turn.said[language], now()))
        self._record.heard()
        self._tell(turn.number)
        try:
            await asyncio.wait_for(self._changed.wait(), turn.seconds(language) + WAITS_FOR_THE_PAGE)
        except TimeoutError:
            pass  # her page has not said so, but it is over
        self._turn, self._sounded[-1].ended = None, now()
        return not self._was_stopped

    def _began(self, number):
        if self._turn and number == self._turn.number and not self._has_begun:
            self._has_begun = True
            self._sounded[-1].began = now()

    def _is_over(self, number):
        if self._turn and number == self._turn.number:
            self._changed.set()

    def _stop(self):
        """It is not over, and is said anew."""
        if self._turn and not self._changed.is_set():
            self._was_stopped = True
            self._changed.set()

    def _tell(self, number):
        self._tell_pages({"t": "turn", "discussion": self._record.number, "number": number})

    async def close(self):
        if self._leading:
            self._leading.cancel()
            await asyncio.gather(self._leading, return_exceptions=True)


def _read(data):
    """A message of the page's; empty where it is none."""
    try:
        message = json.loads(data)
    except ValueError:
        return {}
    return message if isinstance(message, dict) else {}
