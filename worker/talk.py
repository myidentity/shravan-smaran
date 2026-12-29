"""One press on "Ask a question": from her first word, over as many questions as she likes, until her microphone closes. A press that is held is one question, and it ends when she lets go.

No LiveKit and no Sarvam in here. The ear tells what it hears, the page what is pressed, two alarms when it was quiet
for long enough; `tell` hands a message to the page. Whatever is told stands in the store before.
"""

import asyncio
import logging

from worker.alarm import Alarm, now
from worker.asking import OutOfMoney
from worker.echo_guard import what_is_hers
from worker.judge import place_of
from worker.voice import VoiceFailed

log = logging.getLogger(__name__)

QUIET_ENDS_THE_QUESTION = 1.5  # seconds
AT_LEAST = 0.2  # the ear may have more of her words on their way
DONE_WAITS = 1.5  # for the last words, which the ear is still writing
QUIET_CLOSES_THE_EAR = 60.0
HER_TURN = 4.0  # so long Svaram waits with a finished answer while she is speaking

LISTENING, THINKING, SPEAKING = "listening", "thinking", "speaking"


class Talk:
    def __init__(self, ask, open_ear, judge, voice, notebook, tell):
        self.ask = ask
        self._judge, self._voice, self._notebook, self._tell_page = judge, voice, notebook, tell
        self._phase = LISTENING
        self._words = []  # all she has said since the microphone opened or since the last answer
        self._question = self._text = None  # the question that has no answer yet
        self._saying = None  # the question whose answer is being spoken
        self._work = None  # the task that thinks and speaks
        self._closing = None
        self._deaf = False  # the ear is closed
        self.is_held = False  # a finger rests on the press: until it lets go, which "Done" says, no silence ends her question
        self._stretch = None  # when her running or last stretch of speech began
        self._stretch_had_words = False
        self._she_is_quiet = asyncio.Event()
        self._she_is_quiet.set()
        self._quiet_since = now()
        self._done_at = None  # when "Done" was pressed for the question that is open or was the last to end
        self._waits_for_last_words = False
        self._closes_after_them = False
        self._long_noise = False
        self._ends = Alarm(self._end_question)
        self._closes = Alarm(self._quiet_for_long)
        self._closes.set(QUIET_CLOSES_THE_EAR)
        self._ear = open_ear(self)

    def hear(self, sound):
        """One frame from her microphone."""
        self._ear.push(sound)

    # What the ear tells.

    def ear_open(self):
        self._tell("ear", open=True)

    def ear_lost(self):
        """It cannot hear any more. An answer that is under way may still come."""
        if not self._deaf:
            self._close_ear()
            self._tell("failed")

    def speech_began(self):
        self._stretch, self._stretch_had_words = now(), False
        self._she_is_quiet.clear()
        if not self._waits_for_last_words:
            self._ends.hold()

    def words(self, text):
        """The ear has written down a stretch of speech. Svaram's own voice is taken out of it first."""
        if self._deaf:
            return
        began = self._stretch
        if began is None:  # the ear has not said that she speaks again
            began = self._quiet_since = now()
        hers = what_is_hers(text, self._voice.was_saying(began))
        if not hers:
            return
        self._stretch_had_words = True
        self._notebook.heard()
        belated = self._phase == THINKING and self._done_at is not None and began <= self._done_at
        self._listen_to_her()
        self._words.append(hers)
        self._tell("heard", text=" ".join(self._words))
        self._closes.set(QUIET_CLOSES_THE_EAR)
        if self._waits_for_last_words or belated:
            self._stretch = None
            self._end_question()
        elif self._she_is_quiet.is_set():
            self._wait_for_more()

    def speech_ended(self, quiet_for=0.0):
        """`quiet_for`: so many seconds have passed since her last word, for the ear needs a moment to notice."""
        if self._she_is_quiet.is_set():
            return
        self._she_is_quiet.set()
        self._quiet_since = now() - quiet_for
        if self._deaf or self._phase != LISTENING:
            return
        only_an_echo = not self._stretch_had_words and self._voice.was_saying(self._stretch)
        if self._waits_for_last_words:
            self._end_question()
        elif self._long_noise and not self._stretch_had_words:
            self._quiet_for_long()
        elif only_an_echo:
            self._ends.go_on()  # as if it had not been
        else:
            self._wait_for_more()

    def _wait_for_more(self):
        """The question ends when she has been quiet for long enough, counted from her last word; while she holds the press she may think as long as she likes."""
        if self.is_held:
            return
        self._ends.set(max(AT_LEAST, self._quiet_since + QUIET_ENDS_THE_QUESTION - now()))

    # What the page tells.

    def done(self):
        self.is_held = False
        if self._deaf or self._phase != LISTENING:
            return
        self._closes.set(QUIET_CLOSES_THE_EAR)
        self._done_at = now()
        self._ear.flush()
        if self._words and self._she_is_quiet.is_set():
            self._end_question()
        else:
            self._waits_for_last_words = True
            self._ends.set(DONE_WAITS)

    def again(self, question):
        """Say an answer once more."""
        known = self._notebook.answer(question)
        if known and self._phase != THINKING:
            self._stop_speaking()
            self._work = asyncio.create_task(self._with_care(question, self._say_again(question, *known)))

    def retry(self, question):
        """Ask the same question once more. What the first request still brings is not used."""
        if question == self._question and self._phase != SPEAKING:
            self._think(question, self._text)

    def hush(self):
        """She goes on with the book, or leaves: nothing more is said, and nothing more is heard."""
        self._leave()

    def gone(self):
        """Her microphone is closed. A question that is complete is still answered; half a question is let go."""
        if self._waits_for_last_words:  # "Done" came first, and the ear is still writing them
            self._closes_after_them = True
            return
        if self._phase == LISTENING:
            self._words = []
        self._close_ear()

    async def close(self):
        self._leave()
        if self._closing:
            await self._closing

    # From words to a question.

    def _listen_to_her(self):
        """A word of hers stops Svaram; if it was still thinking, the words go on with the same question."""
        if self._phase == THINKING:
            self._cancel_work()
            self._question = None
            self._phase = LISTENING
        self._stop_speaking()

    def _end_question(self):
        self._ends.stop()
        if self._waits_for_last_words:
            self._waits_for_last_words = False
            self._she_is_quiet.set()  # she said so with "Done"; the ear may take long to notice
        if self._closes_after_them:
            self._close_ear()
        if not self._words:
            self._tell("nothing")
            return
        text = " ".join(self._words)
        try:
            question = self._notebook.write_question(self.ask, text)
        except Exception as problem:
            log.error("press %s: the question could not be stored: %s", self.ask.number, type(problem).__name__)
            self._tell("failed")
            return
        self._think(question, text)

    def _think(self, question, text):
        self._cancel_work()
        self._ends.stop()
        self._closes.stop()
        self._phase, self._question, self._text = THINKING, question, text
        self._tell("thinking", q=question, text=text)
        self._work = asyncio.create_task(self._with_care(question, self._answer(question, text)))

    # From a question to an answer that is spoken.

    async def _with_care(self, question, work):
        try:
            await work
        except OutOfMoney:
            self._close_ear()
            self._fail(question)
        except Exception as problem:  # its text may hold her words, so only its kind is logged
            log.error("question %s failed: %s", question, type(problem).__name__)
            self._fail(question)

    async def _answer(self, question, text):
        answer = await self._judge.answer(self.ask, text, ahead=True)
        await self._let_her_finish()
        speech = self._voice.speech(answer.text, self.ask.language)
        has_voice = await self._begins(speech)
        if not self._notebook.write_answer(question, answer.kind, answer.text):
            raise LookupError("the question has an answer already")
        self._words, self._question = [], None
        await self._say(question, answer.kind, answer.text, speech, has_voice, **place_of(answer))

    async def _say_again(self, question, kind, text):
        speech = self._voice.speech(text, self.ask.language)
        await self._say(question, kind, text, speech, await self._begins(speech))

    async def _let_her_finish(self):
        try:
            await asyncio.wait_for(self._she_is_quiet.wait(), HER_TURN)
        except TimeoutError:
            pass

    async def _begins(self, speech):
        try:
            await speech.begun()
        except VoiceFailed:
            return False
        return True

    async def _say(self, question, kind, text, speech, has_voice, **place):
        self._phase, self._saying = SPEAKING, question
        self._ends.hold()
        self._closes.stop()
        self._tell("answer", q=question, text=text, kind=kind, **place)
        if has_voice:
            try:
                await self._voice.play(speech)
            except VoiceFailed:
                has_voice = False
        self._spoken()
        if not has_voice:
            self._tell("failed", q=question)

    def _stop_speaking(self):
        if self._phase == SPEAKING:
            self._cancel_work()
            self._voice.stop()
            self._spoken()

    def _spoken(self):
        self._tell("spoken", q=self._saying)
        self._listen_on()

    def _fail(self, question):
        self._listen_on()
        self._tell("failed", q=question)

    def _listen_on(self):
        self._phase = LISTENING
        if self._deaf:
            return
        self._long_noise = False
        self._closes.set(QUIET_CLOSES_THE_EAR)
        if self._words and self._question is None and self._she_is_quiet.is_set():
            self._wait_for_more()

    # The end.

    def _quiet_for_long(self):
        """Sixty quiet seconds. She is not cut off while she speaks, but a noise is not waited for twice."""
        if not self._she_is_quiet.is_set() and not self._long_noise:
            self._long_noise = True
            self._closes.set(QUIET_CLOSES_THE_EAR)
            return
        self._close_ear()
        self._tell("quiet")

    def _leave(self):
        self._question, self._words = None, []
        self._stop_speaking()
        self._cancel_work()
        self._phase = LISTENING
        self._close_ear()

    def _close_ear(self):
        self._ends.stop()
        self._closes.stop()
        if not self._deaf:
            self._deaf = True
            self._she_is_quiet.set()
            self._closing = asyncio.create_task(self._ear.close())
            self._tell("ear", open=False)

    def _cancel_work(self):
        """The request that is under way comes to its end by itself; only nobody waits for it any more."""
        if self._work:
            self._work.cancel()
            self._work = None

    def _tell(self, t, **what):
        self._tell_page({"t": t, "ask": self.ask.number, **what})
