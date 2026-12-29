"""One person's private room, without LiveKit: whose microphone is heard, what the page may ask for, when to go home."""

import json
import logging
import re

from worker.alarm import Alarm

log = logging.getLogger(__name__)

NOBODY_CAME = 60.0  # seconds
SHE_IS_GONE = 120.0
A_PRESS = re.compile(r"(?:ask|held)-(\d{1,15})")
HELD = "held-"  # so a track is called whose microphone is open only while a finger rests on the press


class Desk:
    """`open_talk(ask)` begins to listen to one press; `go_home` ends the job."""

    def __init__(self, person, notebook, open_talk, go_home):
        self._person, self._notebook, self._open_talk = person, notebook, open_talk
        self._talk = None
        self._home = Alarm(go_home)
        self._home.set(NOBODY_CAME)

    def she_came(self):
        self._home.stop()

    def she_went(self):
        self._home.set(SHE_IS_GONE)
        self._end_talk()

    def press_of(self, track):
        """The press that a track of this name belongs to, or None if it is no press of hers."""
        number = A_PRESS.fullmatch(track or "")
        ask = self._notebook.ask(int(number[1])) if number else None
        if ask is None:
            log.warning("person %s: not heard, a track that is no press of theirs", self._person)
        return ask

    def microphone_came(self, track):
        """Begin to listen; gives back the talk, or None for a track that is not to be heard."""
        ask = self.press_of(track)
        if ask is None:
            return None
        self._end_talk()
        self._talk = self._open_talk(ask)
        self._talk.is_held = track.startswith(HELD)
        log.info("person %s: press %s is heard", self._person, ask.number)
        return self._talk

    def _end_talk(self):
        if self._talk:
            self._talk.hush()

    def microphone_went(self, talk):
        if talk is not None:
            talk.gone()

    def page_says(self, data):
        """One message of the page. What is not understood changes nothing."""
        try:
            message = json.loads(data)
        except ValueError:
            return
        if self._talk is None or not isinstance(message, dict):
            return
        kind, question = message.get("t"), message.get("q")
        if kind == "hush":
            self._talk.hush()
        elif kind == "done" and message.get("ask") == self._talk.ask.number:
            self._talk.done()
        elif kind == "again" and type(question) is int:
            self._talk.again(question)
        elif kind == "retry" and type(question) is int:
            self._talk.retry(question)

    async def close(self):
        self._home.stop()
        if self._talk:
            await self._talk.close()
