"""One person whose microphone is open in a discussion: what they say, piece by piece, until it is a whole remark or question.

No LiveKit and no Sarvam in here. The ear tells what it hears, the page which button was pressed; `lead` is told the rest.
"""

import asyncio

from worker.alarm import Alarm, now
from worker.discussion.came_back import Piece
from worker.discussion.echo import what_is_theirs
from worker.talk import AT_LEAST, DONE_WAITS, QUIET_CLOSES_THE_EAR, QUIET_ENDS_THE_QUESTION


class Member:
    def __init__(self, person, language, open_ear, was_saying, lead):
        """`open_ear(language, hearer)` opens an ear, `was_saying(moment)` is what Svaram said then."""
        self.person, self.language = person, language
        self._open_ear, self._was_saying, self._lead = open_ear, was_saying, lead
        self.asks = False  # what they say now is a question
        self.is_heard = False
        self.speaks = False
        self.quiet_since = now()
        self._words = []  # `Piece`s
        self.said = []  # those of the last remark or question that has ended
        self._stretch = None  # when their running or last stretch of speech began
        self._stretch_had_words = self._long_noise = False
        self._waits_for_last_words = self._closes_after_them = False
        self._closing = set()
        self._ends = Alarm(self._end)
        self._closes = Alarm(self._quiet_for_long)
        self._listen()

    @property
    def is_saying(self):
        """What their ear has written of a remark or a question that has not ended."""
        return self._words

    def _listen(self):
        self._deaf = False
        self._closes.set(QUIET_CLOSES_THE_EAR)
        self._ear = self._open_ear(self.language, self)

    def hear(self, frame):
        """One frame from their microphone."""
        if not self._deaf:
            self._ear.push(frame)

    # What the ear tells.

    def ear_open(self):
        self.is_heard = True
        self._lead.ears_changed()

    def ear_lost(self):
        """It cannot hear any more, though the microphone is open."""
        if not self._deaf:
            asked, self.asks, self._words = self.asks, False, []
            self._close_ear()
            self._lead.lost(self, asked)

    def speech_began(self):
        self._stretch, self._stretch_had_words, self.speaks = now(), False, True
        if not self._waits_for_last_words:
            self._ends.hold()

    def words(self, text):
        """The ear has written down a stretch of speech. Svaram's own voice is taken out of it first."""
        if self._deaf:
            return
        if self._stretch is None:  # the ear has not said that they speak again
            self._stretch = self.quiet_since = now()
        theirs = what_is_theirs(text, self._was_saying(self._stretch))
        if not theirs:
            return
        self._stretch_had_words, self._long_noise = True, False
        self._words.append(Piece(theirs, self._stretch, now()))
        self._closes.set(QUIET_CLOSES_THE_EAR)
        self._lead.words_of(self)
        if self._waits_for_last_words:
            self._end()
        elif not self.speaks:
            self._wait_for_more()

    def speech_ended(self, quiet_for=0.0):
        """`quiet_for`: so many seconds have passed since their last word."""
        if not self.speaks:
            return
        self.speaks, self.quiet_since = False, now() - quiet_for
        if self._deaf:
            return
        if self._waits_for_last_words:
            self._end()
        elif self._long_noise and not self._stretch_had_words:
            self._quiet_for_long()
        elif self._words:
            self._wait_for_more()

    def _wait_for_more(self):
        """What they say ends when they have been quiet for long enough, counted from the last word."""
        self._ends.set(max(AT_LEAST, self.quiet_since + QUIET_ENDS_THE_QUESTION - now()))

    # What the page tells.

    def ask(self):
        """From now on it is a question. What they said before stays a remark."""
        if self._words:
            self._end()
        self.asks = True
        if self._deaf:
            self._listen()
        self._closes.set(QUIET_CLOSES_THE_EAR)

    def done(self):
        if not self.asks or self._deaf:
            return
        self._ear.flush()
        if self._words and not self.speaks:
            self._end()
        else:
            self._waits_for_last_words = True
            self._ends.set(DONE_WAITS)

    def gone(self):
        """Their microphone is closed. A remark was said; half a question is let go."""
        if self._waits_for_last_words:  # "Done" came first, and the ear is still writing them
            self._closes_after_them = True
            return
        if self.asks:
            self.asks, self._words = False, []
            self._lead.asks_no_more(self)
        elif self._words:
            self._end()
        self._close_ear()

    def count_anew(self):
        """Svaram speaks, or has just spoken: whoever listens is not quiet."""
        if not self._deaf:
            self._closes.set(QUIET_CLOSES_THE_EAR)

    # The end of a remark or a question, and of the ear.

    def _end(self):
        self._ends.stop()
        if self._waits_for_last_words:
            self._waits_for_last_words = self.speaks = False
        asked, self.asks = self.asks, False
        self.said, self._words = self._words, []
        if self._closes_after_them:
            self._close_ear()
        self._lead.has_said(self, " ".join(piece.words for piece in self.said), asked)

    def _quiet_for_long(self):
        """Sixty quiet seconds. Nobody is cut off while they speak, but a noise is not waited for twice."""
        if self.speaks and not self._long_noise:
            self._long_noise = True
            self._closes.set(QUIET_CLOSES_THE_EAR)
            return
        if self._words:
            self._end()
        asked, self.asks = self.asks, False
        self._close_ear()
        self._lead.quiet(self, asked)

    def _close_ear(self):
        self._ends.stop()
        self._closes.stop()
        if not self._deaf:
            self._deaf, self.is_heard, self.speaks = True, False, False
            closing = asyncio.create_task(self._ear.close())
            self._closing.add(closing)
            closing.add_done_callback(self._closing.discard)
            self._lead.ears_changed()

    def stop(self):
        """Nothing more is heard, and what was not finished is let go."""
        self.asks, self._words = False, []
        self._close_ear()

    async def close(self):
        self.stop()
        await asyncio.gather(*self._closing, return_exceptions=True)
