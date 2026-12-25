"""What Svaram may say to a question. The answer is written and checked at the same time; code decides, in a fixed
order, and nothing is given back before it has.
"""

import asyncio
import logging
from dataclasses import dataclass

from book.prices import prism_cost
from book.sarvam import NO_RETRIES_BY_THE_KIT
from worker.asking import OutOfMoney, asked, size
from worker.told import sentences, told_to
from worker.whose_mother import calls_her_ours
from worker.writer import can_be_spoken, without_tail, write

log = logging.getLogger(__name__)

MODEL = "sarvam-prism"
CHECK_SILENT = 4.0  # seconds after which a check counts as failed
WRITER_SILENT = 20.0

ANSWER, NOT_TOLD, NOT_HEARD, HELD, NO_CHECK = "answer", "not_told", "not_heard", "held", "no_check"
TO_PROVE = "to prove"
THE_WORLD = "the world"  # needs no line, unless the answer names somebody of the story

FRIENDS = 0.5
LATER = 0.4  # measured. From here on a question is held if the lines do not tell it more surely, and else its answer is proved
A_GUESS, SURE = 0.3, 0.7  # not measured: between the two the finished answer is proved
PROVED = 0.5


@dataclass(frozen=True)
class Answer:
    kind: str
    text: str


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
    def __init__(self, client, purse, night, notebook):
        self._client, self._purse, self._night, self._notebook = client, purse, night, notebook
        self._under_way = set()

    async def answer(self, ask, question):
        """The one thing that may be said to this question. Raises OutOfMoney, and nothing else."""
        words = sentences(self._night, ask.language)
        told = told_to(ask, question, self._night, self._notebook)
        writing = self._begin_to_write(told.to_write)
        checking = self._begin(self._check(told.state, told.questions), CHECK_SILENT)
        kind, text = await self._decided(told, ask.language, checking, writing, words)
        return Answer(kind, text if kind == ANSWER else words[kind])

    async def _decided(self, told, language, checking, writing, words):
        try:
            looks = await asyncio.shield(checking)
            kind = decide(looks["later"].noul, looks["told"].noul, looks["about"].probabilities)
            if kind not in (ANSWER, TO_PROVE, THE_WORLD):
                return kind, None
            text = await asyncio.shield(writing)
            if said := calls_her_ours(text, language):
                text = await asyncio.shield(self._begin_to_write(told.once_more(text, said)))
                if calls_her_ours(text, language):
                    return NOT_TOLD, None
            for fixed in (NOT_TOLD, NOT_HEARD):
                if text and not without_tail(text, words[fixed]):
                    return fixed, None
            text = without_tail(text, words[NOT_TOLD])
            if not can_be_spoken(text, language):
                return NO_CHECK, None
            about_the_story = kind == TO_PROVE or (kind == THE_WORLD and self._night.names_somebody(text, language))
            if about_the_story and not await self._proved(told, text):
                return NOT_TOLD, None
            return ANSWER, text
        except OutOfMoney:
            raise
        except Exception as problem:  # whatever went wrong: an answer that was not checked is not said
            log.warning("no check or no answer: %s", type(problem).__name__)
            return NO_CHECK, None

    async def _proved(self, told, text):
        looks = await asyncio.shield(self._begin(self._check(told.state, told.proof_of(text)), CHECK_SILENT))
        return looks["tells"].noul >= PROVED and looks["adds"].noul < PROVED and looks["gives"].noul >= PROVED

    async def _check(self, state, questions):
        """One request to the checking model; gives back {name: its answer}."""
        most = prism_cost(size(state) + sum(size(repr(question)) for question in questions.values()))
        with self._purse.take(MODEL, most) as entry:
            decision = await asked(
                lambda: self._client.decisions.create(
                    model=MODEL, state=state, questions=questions, request_options=NO_RETRIES_BY_THE_KIT
                )
            )
            tokens = decision.usage.input_tokens
            entry.settle(f"{tokens} tokens", prism_cost(tokens))
        return decision.answers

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

    async def close(self):
        for task in list(self._under_way):
            task.cancel()
        await asyncio.gather(*self._under_way, return_exceptions=True)
