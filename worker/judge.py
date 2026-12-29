"""What Svaram may say to a question. The answer is written and checked at the same time; code decides, in a fixed
order, and nothing is given back before it has.
"""

import asyncio
import logging
import re
from dataclasses import dataclass, replace

from book.about import about_at
from server.limits import holds_for
from worker.ahead import NOWHERE, where_told
from worker.asking import OutOfMoney
from worker.checks import check
from worker.into_language import put_into
from worker.not_met import named_too_early, names_a_stranger
from worker.of_a_book import from_english, takes_for_ours
from worker.rests import RestsOn, rests_on
from worker.told import milestone, sentences, told_to
from worker.under_way import UnderWay
from worker.writer import can_be_spoken, first_sentence, without_sentence, write

log = logging.getLogger(__name__)

CHECK_SILENT = 4.0  # seconds after which a check counts as failed
WRITER_SILENT = 20.0

ANSWER, NOT_TOLD, NOT_HEARD, HELD, NO_CHECK = "answer", "not_told", "not_heard", "held", "no_check"
NOT_KNOWN = "not_known"  # of the book itself, its writer or this app: the sheet does not have it
LINE = "line"  # in writing only: the book's own line is the whole answer
ENGLISH = "en"  # in which every answer in writing is written and proved: there the proof was measured to hold
TO_PROVE = "to prove"
THE_WORLD = "the world"  # needs no line, unless the answer names somebody of the story, or in writing says something of the book
SAYS_OF_THE_BOOK = re.compile(r"\b(?:the|this) book\b|\b(?:in|of) (?:the|this) story\b", re.IGNORECASE)  # an old story, of a word or a vow, is another one
THE_BOOK = "the book"  # the book itself: proved by the sheet about it (`book/about.py`), never by a line

FRIENDS = 0.5
LATER = 0.4  # measured. From here on a question is held if the lines do not tell it more surely, and else its answer is proved
A_GUESS, SURE = 0.3, 0.7  # not measured: between the two the finished answer is proved
PROVED = 0.5
ITSELF = 0.5  # from here on a question is about the book itself, and is answered from the sheet or not at all


@dataclass(frozen=True)
class Answer:
    kind: str
    text: str = ""
    rests_on: RestsOn | None = None  # of a LINE
    proved: str = ""  # of an ANSWER in writing: the English that was proved
    by_the_sheet: bool = False  # it says something of the book itself: no line of the book stands under it
    may_come: bool = False  # of a HELD or NOT_TOLD: no line up to hers tells it, as far as the check or the writer sees, so that a later one may
    tells_at: int | None = None  # of a HELD: the later line that tells it, for the page to count the minutes by; no word of it is said


def place_of(answer):
    """What the page is told beside the words of an answer that names a place, and of no other."""
    return {} if answer.tells_at is None else {"tells_at": answer.tells_at}


def decide(later, told, about):
    """What the check allows: one of the kinds, TO_PROVE or THE_WORLD. `about` is {kind of question: probability}."""
    likeliest = max(about, key=about.get)
    if about["friends"] >= FRIENDS:
        return NOT_HEARD
    if later >= LATER and later > told and likeliest != "world":
        return HELD
    if likeliest == "story" and told < A_GUESS:
        return NOT_TOLD
    if (likeliest == "story" and told <= SURE) or later >= LATER:
        return TO_PROVE
    return THE_WORLD if likeliest == "world" else ANSWER


def holds(proof):
    """Whether the proof of an answer came out well."""
    return proof["tells"].noul >= PROVED and proof["adds"].noul < PROVED and proof["gives"].noul >= PROVED


def _unknown(later):
    """What is said where the sheet does not have it. Whoever may have asked for what comes later is told what they were always told."""
    return HELD if later >= LATER else NOT_KNOWN


def _unknown_of(about, question, later, language):
    """The answer where the sheet does not have it. Of another book nothing comes when one reads on: of the one that was named code says what is true."""
    if instead := about.instead(question, language):
        return Answer(ANSWER, instead, by_the_sheet=True)
    return Answer(NOT_KNOWN if about.is_of_the_shelf(question) else _unknown(later))


class Judge:
    """`only_the_book_in`: languages in which an answer in writing is the book's own line, and nothing that a model wrote; "hi:koti_chennaya" says it of one book alone."""

    def __init__(self, client, purse, night, notebook, only_the_book_in=()):
        self._client, self._purse, self._night, self._notebook = client, purse, night, notebook
        self._only_the_book_in = only_the_book_in
        self._under_way = UnderWay()

    async def answer(self, ask, question, ahead=False):
        """The one thing that may be said to this question. `ahead`: where it asks for what comes later, she is told in which milestone the book tells it. Raises OutOfMoney, and nothing else."""
        told = self._told(ask, question)
        writing = self._begin_to_write(told.to_write)
        checking = self._begin(self._check(told.state, told.questions), CHECK_SILENT)
        answer = await self._decided(told, ask, checking, writing)
        if answer.kind == ANSWER and ask.in_writing:
            answer = await self._for_the_reader(told, ask, answer)
        if answer.kind == NOT_TOLD and ask.in_writing and (line := await self._line(told, ask)):
            answer = Answer(LINE, rests_on=line)
        if ahead and answer.may_come and (found := await self._ahead(told, ask, answer.kind)):
            return found
        return answer if answer.kind in (ANSWER, LINE) else Answer(answer.kind, self._sentences(ask.language)[answer.kind])

    async def _ahead(self, told, ask, kind):
        """What is said where the lines after hers were looked through: in which milestone the book tells it, or that it stands in nothing that is here; None where nobody can say. What the book "has not told yet"
        stays so unless a place was found. "This milestone" is the one that she has open now."""
        place = await where_told(told, ask, self._found_by(ask), lambda state, asked: self._begin(self._check(state, asked), CHECK_SILENT))
        if place is None or (place == NOWHERE and kind != HELD):
            return None
        words = self._sentences(ask.language)
        if place == NOWHERE:
            return Answer(HELD, words["held_nowhere"])
        if place.night == self._found_by(ask).of(self._notebook.stands_at(ask)).number:
            return Answer(HELD, words["held_here"], tells_at=place.line)
        return Answer(HELD, words["held_in"].format(night=milestone(self._found_by(ask), ask.language, place.night)), tells_at=place.line)

    async def line_under(self, ask, question, answer):
        """The line of the book (a `worker.rests.RestsOn`) that stands under a real answer in writing, or None. `answer`: as it was
        proved. Raises nothing."""
        return await self._line(self._told(ask, question), ask, answer)

    def _told(self, ask, question):
        """In writing the models are given everything in English, whatever the reader's language."""
        return told_to(replace(ask, language=ENGLISH) if ask.in_writing else ask, question, self._found_by(ask), self._notebook)

    def _found_by(self, ask):
        """The books as they are here in the language of this press: what is not in Hindi yet is for its reader as if nobody had heard of it (`Night.for_reader`)."""
        return self._night.for_reader(ask.language)

    def _sentences(self, language):
        return sentences(self._night, language, self._notebook.reads_alone())

    async def _for_the_reader(self, told, ask, answer):
        """What is shown of an answer that was proved: the English, the same in the reader's language, or only the book's line."""
        only_the_book, english = holds_for(self._only_the_book_in, ask.language, told.book.key), answer.text
        about = about_at(self._found_by(ask), ask.line)
        ready = about.instead(told.question, ask.language) if answer.by_the_sheet else None
        if ready and english == about.instead(told.question, ENGLISH):
            return replace(answer, text=ready, proved=english)
        if not only_the_book:
            text = english if ask.language == ENGLISH else await self._put_into(ask.language, english, told, about, answer.by_the_sheet)
            if text:
                return replace(answer, text=text, proved=english)
        if answer.by_the_sheet:
            return replace(answer, text=ready) if ready else Answer(NOT_KNOWN if only_the_book else NO_CHECK)
        line = await self._line(told, ask, english)
        return Answer(LINE, rests_on=line) if line else Answer(NOT_TOLD if only_the_book else NO_CHECK)

    async def _put_into(self, language, english, told, about, by_the_sheet):
        given, state = from_english(self._sentences(language), told.book), told.state
        if by_the_sheet:
            given, state = given | {"words": [*given["words"], *given["of_the_book"], *about.spelled(language)]}, told.about

        def writes(messages):
            return asyncio.shield(self._begin_to_write(messages))

        def checks(state, questions):
            return asyncio.shield(self._begin(self._check(state, questions), CHECK_SILENT))

        try:
            return await put_into(english, language, given, state, writes, checks, book=told.book)
        except OutOfMoney:
            raise
        except Exception as problem:
            log.warning("an answer was not put into %s: %s", language, type(problem).__name__)
            return None

    async def _line(self, told, ask, answer=None):
        """The line under this answer; without one, the line that answers the question itself. Only one that the book has in her language: nobody is shown a line in another."""
        found = await rests_on(told, answer, ask, lambda state, asked: self._begin(self._check(state, asked), CHECK_SILENT))
        return found if found and self._found_by(ask).line(ask.language, found.line) else None

    async def _decided(self, told, ask, checking, writing):
        language, words, about = told.code, self._sentences(told.code), about_at(self._found_by(ask), ask.line)
        try:
            looks = await asyncio.shield(checking)
            later = looks["later"].noul
            kind, may_come = decide(later, looks["told"].noul, looks["about"].probabilities), looks["told"].noul < A_GUESS
            if kind != NOT_HEARD and (looks["itself"].noul >= ITSELF or about.is_asked_of(told.question)):
                kind = THE_BOOK  # also where it may ask for what comes later: the sheet does not have that
            unknown = _unknown_of(about, told.question, later, language)
            if kind not in (ANSWER, TO_PROVE, THE_WORLD, THE_BOOK):
                return Answer(kind, may_come=kind == HELD or (kind == NOT_TOLD and may_come))
            text = await self._that_may_be_said(told, ask, await asyncio.shield(writing))
            if text is None:
                return Answer(NOT_TOLD)
            for fixed in (NOT_TOLD, NOT_KNOWN, NOT_HEARD):
                if text and not without_sentence(text, words[fixed]):
                    return unknown if kind == THE_BOOK and fixed != NOT_HEARD else Answer(fixed, may_come=fixed == NOT_TOLD)  # the one that writes has every line up to hers, and found none
            for fixed in (NOT_TOLD, NOT_KNOWN, NOT_HEARD):
                text = without_sentence(text, words[fixed])
            if not can_be_spoken(text, language):
                return Answer(NO_CHECK)
            if kind == THE_BOOK or about.is_spoken_of(text, language):
                return await self._by_the_sheet(told, text, about) or unknown
            if self._needs_no_proof(kind, ask, text, language) or await self._proved(told, text):
                return Answer(ANSWER, text)
            return await self._less(told, ask, text, kind) if ask.in_writing else Answer(NOT_TOLD)
        except OutOfMoney:
            raise
        except Exception as problem:  # whatever went wrong: an answer that was not checked is not said
            log.warning("no check or no answer: %s", type(problem).__name__)
            return Answer(NO_CHECK)

    async def _that_may_be_said(self, told, ask, text):
        """The text; or, where it makes somebody of the book ours or names what she has not met, what comes when it is asked for once more. None if that is no better."""

        def amiss(text):
            return takes_for_ours(text, told.code, told.book), named_too_early(self._found_by(ask), ask.line, text, told.code, told.said_before)

        ours, early = amiss(text)
        if not (ours or early):
            return text
        text = await asyncio.shield(self._begin_to_write(told.once_more(text, ours) if ours else told.without(text, early)))
        return None if any(amiss(text)) else text

    def _needs_no_proof(self, kind, ask, text, language):
        """Of somebody who comes only in a later night, or in another book, the lines must tell it, whatever she asked: what a model knows of them from elsewhere is the story to come."""
        if names_a_stranger(self._found_by(ask), ask.line, text, language):
            return False
        if kind == THE_WORLD:
            return not (self._found_by(ask).names_somebody(text, language, ask.line) or (ask.in_writing and SAYS_OF_THE_BOOK.search(text)))
        return kind == ANSWER and not ask.in_writing

    async def _by_the_sheet(self, told, text, about):
        """The answer about the book itself as far as the sheet has it: whole, or its first sentence, or None."""
        for one in dict.fromkeys((text, first_sentence(text))):
            if about.is_wrong_about_the_shelf(told.question, one):
                continue
            looks = await asyncio.shield(self._begin(self._check(*told.proof_by_the_sheet(one)), CHECK_SILENT))
            if holds(looks):
                return Answer(ANSWER, one, by_the_sheet=True)
        return None

    async def _less(self, told, ask, text, kind):
        """What may be said of an answer in writing that says more than the lines: its first sentence, or what a word is in general, or the line alone, or nothing."""
        first = first_sentence(text)
        if first != text and (self._needs_no_proof(kind, ask, first, told.code) or await self._proved(told, first)):
            return Answer(ANSWER, first)
        if kind == THE_WORLD and (general := await self._in_general(told, ask, text)):
            return Answer(ANSWER, general)
        line = await self._line(told, ask, first)
        return Answer(LINE, rests_on=line) if line else Answer(NOT_TOLD)

    async def _in_general(self, told, ask, text):
        """What a word or a custom is, asked for once more without the book; None where that still says something of the book, or of anybody in it."""
        text = await self._that_may_be_said(told, ask, await asyncio.shield(self._begin_to_write(told.in_general(text))))
        if not text or not can_be_spoken(text, told.code) or about_at(self._found_by(ask), ask.line).is_spoken_of(text, told.code):
            return None
        return text if self._needs_no_proof(THE_WORLD, ask, text, told.code) else None

    async def _proved(self, told, text):
        looks = await asyncio.shield(self._begin(self._check(told.proves, told.proof_of(text)), CHECK_SILENT))
        return holds(looks)

    def _check(self, state, questions):
        return check(self._client, self._purse, state, questions)

    def _begin_to_write(self, messages):
        return self._begin(write(self._client, self._purse, messages), WRITER_SILENT)

    def _begin(self, request, silent):
        return self._under_way.begin(request, silent)

    async def at_rest(self):
        """Wait for the end of what nobody waits for any more."""
        await asyncio.gather(*self._under_way, return_exceptions=True)

    async def close(self):
        await self._under_way.close()
