"""What Svaram may say to a question. The answer is written and checked at the same time; code decides, in a fixed
order, and nothing is given back before it has.
"""

import asyncio
import logging
from dataclasses import dataclass, replace

from worker.asking import OutOfMoney
from worker.checks import check
from worker.into_language import put_into
from worker.rests import RestsOn, rests_on
from worker.told import sentences, told_to
from worker.whose_mother import calls_her_ours
from worker.writer import can_be_spoken, first_sentence, without_sentence, write

log = logging.getLogger(__name__)

CHECK_SILENT = 4.0  # seconds after which a check counts as failed
WRITER_SILENT = 20.0

ANSWER, NOT_TOLD, NOT_HEARD, HELD, NO_CHECK = "answer", "not_told", "not_heard", "held", "no_check"
LINE = "line"  # in writing only: the book's own line is the whole answer
ENGLISH = "en"  # in which every answer in writing is written and proved: there the proof was measured to hold
TO_PROVE = "to prove"
THE_WORLD = "the world"  # needs no line, unless the answer names somebody of the story

FRIENDS = 0.5
LATER = 0.4  # measured. From here on a question is held if the lines do not tell it more surely, and else its answer is proved
A_GUESS, SURE = 0.3, 0.7  # not measured: between the two the finished answer is proved
PROVED = 0.5


@dataclass(frozen=True)
class Answer:
    kind: str
    text: str = ""
    rests_on: RestsOn | None = None  # of a LINE
    proved: str = ""  # of an ANSWER in writing: the English that was proved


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


class Judge:
    """`only_the_book_in`: languages in which an answer in writing is the book's own line, and nothing that a model wrote."""

    def __init__(self, client, purse, night, notebook, only_the_book_in=()):
        self._client, self._purse, self._night, self._notebook = client, purse, night, notebook
        self._only_the_book_in = only_the_book_in
        self._under_way = set()

    async def answer(self, ask, question):
        """The one thing that may be said to this question. Raises OutOfMoney, and nothing else."""
        told = self._told(ask, question)
        writing = self._begin_to_write(told.to_write)
        checking = self._begin(self._check(told.state, told.questions), CHECK_SILENT)
        answer = await self._decided(told, ask, checking, writing)
        if answer.kind == ANSWER and ask.in_writing:
            answer = await self._for_the_reader(told, ask, answer.text)
        return answer if answer.kind in (ANSWER, LINE) else Answer(answer.kind, self._sentences(ask.language)[answer.kind])

    async def line_under(self, ask, question, answer):
        """The line of the book (a `worker.rests.RestsOn`) that stands under a real answer in writing, or None. `answer`: as it was
        proved. Raises nothing."""
        return await self._line(self._told(ask, question), ask, answer)

    def _told(self, ask, question):
        """In writing the models are given everything in English, whatever the reader's language."""
        return told_to(replace(ask, language=ENGLISH) if ask.in_writing else ask, question, self._night, self._notebook)

    def _sentences(self, language):
        return sentences(self._night, language, self._notebook.reads_alone())

    async def _for_the_reader(self, told, ask, english):
        """What is shown of an answer that was proved: the English, the same in the reader's language, or only the book's line."""
        only_the_book = ask.language in self._only_the_book_in
        if not only_the_book:
            text = english if ask.language == ENGLISH else await self._put_into(ask.language, english, told)
            if text:
                return Answer(ANSWER, text, proved=english)
        line = await self._line(told, ask, english)
        return Answer(LINE, rests_on=line) if line else Answer(NOT_TOLD if only_the_book else NO_CHECK)

    async def _put_into(self, language, english, told):
        def writes(messages):
            return asyncio.shield(self._begin_to_write(messages))

        def checks(state, questions):
            return asyncio.shield(self._begin(self._check(state, questions), CHECK_SILENT))

        try:
            return await put_into(english, language, self._sentences(language)["from_english"], told.state, writes, checks)
        except OutOfMoney:
            raise
        except Exception as problem:
            log.warning("an answer was not put into %s: %s", language, type(problem).__name__)
            return None

    async def _line(self, told, ask, answer):
        """Only one that the book has in her language: nobody is shown a line in another."""
        found = await rests_on(told, answer, ask, lambda state, asked: self._begin(self._check(state, asked), CHECK_SILENT))
        return found if found and found.line in self._night.lines(ask.language) else None

    async def _decided(self, told, ask, checking, writing):
        language, words = told.code, self._sentences(told.code)
        try:
            looks = await asyncio.shield(checking)
            kind = decide(looks["later"].noul, looks["told"].noul, looks["about"].probabilities)
            if kind not in (ANSWER, TO_PROVE, THE_WORLD):
                return Answer(kind)
            text = await asyncio.shield(writing)
            if said := calls_her_ours(text, language):
                text = await asyncio.shield(self._begin_to_write(told.once_more(text, said)))
                if calls_her_ours(text, language):
                    return Answer(NOT_TOLD)
            for fixed in (NOT_TOLD, NOT_HEARD):
                if text and not without_sentence(text, words[fixed]):
                    return Answer(fixed)
            text = without_sentence(text, words[NOT_TOLD])
            if not can_be_spoken(text, language):
                return Answer(NO_CHECK)
            needs_none = not self._night.names_somebody(text, language) if kind == THE_WORLD else kind == ANSWER and not ask.in_writing
            if needs_none or await self._proved(told, text):
                return Answer(ANSWER, text)
            return await self._less(told, ask, text) if ask.in_writing else Answer(NOT_TOLD)
        except OutOfMoney:
            raise
        except Exception as problem:  # whatever went wrong: an answer that was not checked is not said
            log.warning("no check or no answer: %s", type(problem).__name__)
            return Answer(NO_CHECK)

    async def _less(self, told, ask, text):
        """What may be said of an answer in writing that says more than the lines: its first sentence, or the line alone, or nothing."""
        first = first_sentence(text)
        if first != text and await self._proved(told, first):
            return Answer(ANSWER, first)
        line = await self._line(told, ask, first)
        return Answer(LINE, rests_on=line) if line else Answer(NOT_TOLD)

    async def _proved(self, told, text):
        looks = await asyncio.shield(self._begin(self._check(told.state, told.proof_of(text)), CHECK_SILENT))
        return looks["tells"].noul >= PROVED and looks["adds"].noul < PROVED and looks["gives"].noul >= PROVED

    def _check(self, state, questions):
        return check(self._client, self._purse, state, questions)

    def _begin_to_write(self, messages):
        return self._begin(write(self._client, self._purse, messages), WRITER_SILENT)

    def _begin(self, request, silent):
        """Start a request and let it come to its end even if nobody waits for it: only then is its true cost known."""
        task = asyncio.create_task(asyncio.wait_for(request, silent))
        self._under_way.add(task)
        task.add_done_callback(self._ended)
        return task

    def _ended(self, task):
        self._under_way.discard(task)
        if not task.cancelled():
            task.exception()  # looked at here, so that asyncio does not write it into the log

    async def at_rest(self):
        """Wait for the end of what nobody waits for any more."""
        await asyncio.gather(*self._under_way, return_exceptions=True)

    async def close(self):
        for task in list(self._under_way):
            task.cancel()
        await asyncio.gather(*self._under_way, return_exceptions=True)
