"""Svaram in a discussion: whom it hears, what is written down, which remark is put right, and when it speaks.

What is said goes one after the other into English and into the store. A question is answered at once. Remarks are decided one
at a time, or the same mistake would be put right twice; and a fact waits until nobody is speaking or asking.
"""

import asyncio
import json
import logging
from dataclasses import dataclass, field, replace

from book.prices import hearing_cost
from server.db import new_number
from worker.alarm import Alarm, now
from worker.asking import OutOfMoney
from worker.discussion.told import told_here
from worker.discussion.member import Member
from worker.discussion.words import FIXED_WORDS, HELD, not_that_far
from worker.discussion.words import fact as put_right_with
from worker.ear import HELD as HEARING_HELD
from worker.handover import ANSWER, FACT, FIXED, QUESTION, REMARK
from worker.talk import HER_TURN
from worker.voice import VoiceFailed

log = logging.getLogger(__name__)

QUIET_BEFORE_A_FACT = 1.0  # seconds in which nobody has spoken
DROPPED_AFTER = 20.0  # seconds after the remark: by then they talk about something else
MICROPHONE_COMES_WITHIN = 10.0  # seconds after "Ask Svaram", which opens it
LOOK_AGAIN = 0.1


@dataclass
class Heard:
    """One remark or question, from its last word to what Svaram makes of it."""

    person: int
    language: str
    text: str  # as it was heard
    asks: bool
    at: float
    english: asyncio.Future
    row: asyncio.Future = field(default_factory=lambda: asyncio.get_running_loop().create_future())  # its number, or None
    played: bool = False  # a turn of one whom the app plays (played.py)
    goes_on: bool = False  # it stands in the store, and waits for its check
    decided: asyncio.Event = field(default_factory=asyncio.Event)  # of a remark: Svaram has put it right, or will not


class Lead:
    """`tell(message, people)` hands a message to the pages of these people, or to everybody's; `open_ear` is `Member`'s. `silent_in`: the
    languages in which nobody is put right who has not asked. `was_played(moment)`: what one whom the app plays said then."""

    def __init__(self, record, facts, answers, voice, open_ear, tell, silent_in=(), was_played=lambda moment: ""):
        self._record, self._facts, self._answers, self._voice = record, facts, answers, voice
        self._open_ear, self._tell_pages, self._silent_in = open_ear, tell, silent_in
        self._was_played = was_played
        self._in_call = set()
        self._members = {}  # {person: whose microphone is open}
        self._left_at = 0.0  # when somebody whose microphone is closed by now was last speaking
        self._asking = []  # who has pressed "Ask Svaram" and not finished, the newest last
        self._comes_soon = {}  # {person: the alarm that waits for the microphone of who asks}
        self._told = {"hears": {"people": []}, "asked": {"person": None}}  # what everybody was told last
        self._last_words, self._last_line = None, 0  # and how far they may tell of the story
        self._unanswered = 0  # questions that are complete
        self._floor = asyncio.Lock()  # whoever holds it lets Svaram speak
        self._speaking = None
        self._out_of_money = False
        self._to_write, self._questions, self._remarks = asyncio.Queue(), asyncio.Queue(), asyncio.Queue()
        works = (self._write_down, self._to_write), (self._answer, self._questions), (self._put_right, self._remarks)
        self._works = [asyncio.create_task(self._one_by_one(work, queue)) for work, queue in works]

    # Who is there.

    def came(self, person):
        """Somebody is in the call and can be told something: all that was told last."""
        self._in_call.add(person)
        for kind, what in self._told.items():
            self._tell(kind, [person], **what)
        if self._last_words and self._last_line <= self._record.furthest(person):
            self._tell_words(*self._last_words, [person])
            if not self._speaking:
                self._tell("spoken", [person], q=self._last_words[1])
        if self._out_of_money:
            self._tell("cannot", [person])

    def went(self, person):
        self._in_call.discard(person)
        if person in self._members:
            self.microphone_went(self._members[person])
        self._no_microphone(person)

    def microphone_came(self, person):
        """Begin to listen; gives back the member, or None for somebody who is not to be heard."""
        friend = self._record.friend(person)
        if friend is None or self._out_of_money:
            return None
        if person in self._members:
            self.microphone_went(self._members[person])
        member = self._members[person] = Member(person, friend.language, self._open_ear, self._was_saying, self)
        if person in self._comes_soon:
            self._comes_soon.pop(person).stop()
            member.ask()
        return member

    def microphone_went(self, member):
        if self._members.get(member.person) is member:
            del self._members[member.person]
            self._left_at = max(self._left_at, now() if member.speaks else member.quiet_since)
        member.gone()

    def page_says(self, person, data):
        """One message of somebody's page. What is not understood changes nothing."""
        try:
            message = json.loads(data)
        except ValueError:
            return
        button = message.get("t") if isinstance(message, dict) else None
        if self._out_of_money or self._record.friend(person) is None:
            return
        if button == "ask":
            self._ask(person)
        elif button == "done" and person in self._members:
            self._members[person].done()
        elif button == "done":
            self._no_microphone(person)

    def _ask(self, person):
        member = self._members.get(person)
        if person in self._comes_soon or (member and member.asks):
            return
        if member:
            member.ask()
        else:
            alarm = self._comes_soon[person] = Alarm(lambda: self._no_microphone(person))
            alarm.set(MICROPHONE_COMES_WITHIN)
        self._asking.append(person)
        self._tell_asked()

    def _no_microphone(self, person):
        """They have asked, and no microphone of theirs came."""
        if person in self._comes_soon:
            self._comes_soon.pop(person).stop()
            self._asked_no_more(person)
            self._tell("nothing", [person])

    # What a member tells.

    def ears_changed(self):
        self._tell_a_change("hears", people=[person for person, member in self._members.items() if member.is_heard])

    def words_of(self, member):
        """Anybody's word stops Svaram."""
        self._stop_speaking()
        self._record.heard()
        self._tell("heard", person=member.person)

    def has_said(self, member, text, asks):
        if self._out_of_money:
            return
        if not text:
            self.asks_no_more(member)
            self._tell("nothing", [member.person])
            return
        names = self._record.names()
        english = self._facts.into_english(self._here(), text, member.language, names.values())
        at = now() if member.speaks else member.quiet_since
        self._unanswered += asks
        self._to_write.put_nowait(Heard(member.person, member.language, text, asks, at, asyncio.create_task(english)))

    def asks_no_more(self, member):
        self._asked_no_more(member.person)

    def quiet(self, member, asked):
        if asked:
            self._asked_no_more(member.person)
        self._tell("quiet", [member.person])

    def lost(self, member, asked):
        if self._limit_is_reached():
            self._no_more_money()
        elif asked:
            self._asked_no_more(member.person)
            self._tell("failed", [member.person])

    # A turn of one whom the app plays.

    async def take_turn(self, person, language, text, english):
        """It was heard by everybody just now. It goes the way of a person's remark, and is always checked. Comes back when that is decided, or
        when nothing is decided any more."""
        if self._out_of_money:
            return
        ready = asyncio.get_running_loop().create_future()
        ready.set_result(english)
        heard = Heard(person, language, text, False, now(), ready, played=True)
        self._to_write.put_nowait(heard)
        await heard.decided.wait()

    def is_free(self, quiet_for):
        """Whether nobody speaks or asks, Svaram neither, and nobody has for so many seconds."""
        return self._is_quiet(quiet_for)

    @property
    def somebody_asks(self):
        return bool(self._asking or self._unanswered)

    @property
    def is_out_of_money(self):
        return self._out_of_money

    def _was_saying(self, moment):
        """What came out of the loudspeakers then, and may come back through a microphone."""
        return " ".join(said for said in (self._voice.was_saying(moment), self._was_played(moment)) if said)

    # What was said, one after the other.

    async def _one_by_one(self, work, queue):
        while True:
            one = await queue.get()
            if self._out_of_money:
                one.decided.set()
                continue
            try:
                await work(one)
            except OutOfMoney:
                self._no_more_money()
            except Exception as problem:  # its text may hold somebody's words, so only its kind is logged
                log.error("discussion %s: something said was not dealt with: %s", self._record.number, type(problem).__name__)
            if not one.goes_on:
                one.decided.set()

    async def _write_down(self, heard):
        if heard.asks:  # all that was said before it is written by now
            self._questions.put_nowait(heard)
        row = None
        try:
            english = await heard.english
            row = self._record.write(heard.person, QUESTION if heard.asks else REMARK, english)
        finally:
            heard.row.set_result(row)
            if heard.asks:
                if row is not None:
                    self._tell("thinking")
                self._asked_no_more(heard.person)
        checked = heard.played or heard.language not in self._silent_in
        if not heard.asks and checked and len(english.split()) > 1:
            heard.goes_on = True
            self._remarks.put_nowait(heard)

    async def _answer(self, heard):
        try:
            here = self._here(but=heard)
            words = self._as_far_as_all(await self._answers.answer(here, heard.text, self._languages(heard)))
            if await heard.row is None:
                raise LookupError("the question does not stand in the store")
            speech = await self._speech(words, heard.language)
            await self._let_them_finish()
            if self._record.line() < here.line and words.kind not in FIXED_WORDS:  # somebody less far has come in meanwhile
                words = not_that_far(self._facts.night, self._languages(heard))
                speech = await self._speech(words, heard.language)
            await self._say(words, heard, speech, here.line)
        except OutOfMoney:
            raise
        except Exception:
            self._thinks_no_more()
            self._tell("failed", [heard.person])
            raise
        finally:
            self._unanswered -= 1

    async def _put_right(self, heard):
        heard.goes_on = False
        until = heard.at + DROPPED_AFTER
        if now() >= until:
            return
        here, remark = self._here(), heard.english.result()
        line = await self._facts.what_settles(here, remark, heard.text, heard.language)
        if line is None:
            return
        self._tell("thinking")
        words = put_right_with(self._facts.night, line, self._languages(heard))
        speech = await self._speech(words, heard.language)
        if await self._nobody_speaks(until) and line <= self._record.line():  # as it is now: somebody less far may have come in
            await self._say(words, heard, speech, line)
        elif not self._unanswered:
            self._thinks_no_more()

    def _as_far_as_all(self, words):
        """Where Svaram may not tell it yet although others here are further, it says why, and names nobody."""
        if words.kind == HELD and self._record.others_are_further():
            return not_that_far(self._facts.night, tuple(words.said))
        return words

    def _here(self, but=None):
        """What the models may be given; `but`: without this question, which they are asked."""
        talk = self._record.talk()
        if but and but.row.done():
            talk = replace(talk, said=tuple(one for one in talk.said if one.number != but.row.result()))
        return told_here(talk, self._record.names(), self._facts.night)

    def _languages(self, heard):
        languages = self._record.languages()
        return languages if heard.language in languages else (*languages, heard.language)

    # Speaking.

    async def _speech(self, words, language):
        """The sound of the words once it has begun, or None if the voice fails."""
        speech = self._voice.speech(words.spoken(language), language)
        try:
            await speech.begun()
        except VoiceFailed:
            return None
        return speech

    async def _let_them_finish(self):
        """An answer waits for whoever is speaking, but not for long."""
        until = now() + HER_TURN
        while now() < until and any(member.speaks for member in self._members.values()):
            await asyncio.sleep(LOOK_AGAIN)

    async def _nobody_speaks(self, until):
        """Wait for a second in which nobody has spoken and nobody asks. False if `until` comes first."""
        while now() < until:
            if self._is_quiet():
                return True
            await asyncio.sleep(LOOK_AGAIN)
        return False

    def _is_quiet(self, quiet_for=QUIET_BEFORE_A_FACT):
        members = self._members.values()
        last = max([self._left_at, *(member.quiet_since for member in members)])
        busy = self._asking or self._unanswered or self._floor.locked() or self._was_played(now()) or any(member.speaks for member in members)
        return not busy and now() - last >= quiet_for

    async def _say(self, words, to, speech, up_to):
        """Into the store, onto the pages, and once aloud. `up_to`: how far of the story they may tell."""
        async with self._floor:
            kind = words.kind if words.kind in (ANSWER, FACT) else FIXED
            self._record.write(None, kind, words.english, line=words.line, about=to.row.result())
            self._last_words, self._last_line = (words, new_number(), to.person), 0 if words.kind in FIXED_WORDS else up_to
            self._tell_words(*self._last_words, sorted(self._in_call))
            self._count_anew()
            if speech:
                self._speaking = asyncio.create_task(self._voice.play(speech))
                await asyncio.wait({self._speaking})
                if not self._speaking.cancelled():
                    self._speaking.exception()  # the words can be read: a voice that breaks off is no more than that
                self._speaking = None
            self._tell("spoken", q=self._last_words[1])
            self._count_anew()

    def _stop_speaking(self):
        if self._speaking:
            self._voice.stop()
            self._speaking.cancel()

    def _count_anew(self):
        for member in self._members.values():
            member.count_anew()

    # Telling.

    def _tell_words(self, words, number, whose, people):
        """To each in their own language, and the book's line in it as the book has it, with whose words that puts right."""
        of_language = {}
        for person in people:
            friend = self._record.friend(person)
            if friend and friend.language in words.said:
                of_language.setdefault(friend.language, []).append(person)
        for language, readers in of_language.items():
            fact = {"line": words.line, "quote": words.quotes[language], "person": whose} if words.line is not None else {}
            self._tell("says", readers, q=number, kind=words.kind, text=words.texts[language], sentences=list(words.said[language]), **fact)

    def _thinks_no_more(self):
        """Nothing came of it: the pages must not go on showing that Svaram thinks."""
        self._tell("spoken", q=None)

    def _asked_no_more(self, person):
        if person in self._asking:
            self._asking.remove(person)
            self._tell_asked()

    def _tell_asked(self):
        self._tell_a_change("asked", person=self._asking[-1] if self._asking else None)

    def _tell_a_change(self, t, **what):
        if what != self._told[t]:
            self._told[t] = what
            self._tell(t, **what)

    def _tell(self, t, to=None, **what):
        """With the number of this talk: a page may still get a word of the talk before."""
        self._tell_pages({"t": t, "discussion": self._record.number, **what}, to)

    # The money, and the end.

    def _limit_is_reached(self):
        try:
            self._facts.requests.purse.check(hearing_cost(HEARING_HELD))
        except OutOfMoney:
            return True
        return False

    def _no_more_money(self):
        """Nothing is heard, answered or put right any more. The people talk on."""
        if self._out_of_money:
            return
        self._out_of_money = True
        log.warning("discussion %s: the money limit is reached", self._record.number)
        self._stop_speaking()
        for person in list(self._comes_soon):
            self._comes_soon.pop(person).stop()
        self._asking.clear()
        self._tell_asked()
        for member in list(self._members.values()):
            member.stop()
        self._tell("cannot")

    async def close(self):
        self._stop_speaking()
        for work in self._works:
            work.cancel()
        for alarm in self._comes_soon.values():
            alarm.stop()
        members = [member.close() for member in self._members.values()]
        await asyncio.gather(*self._works, *members, return_exceptions=True)
