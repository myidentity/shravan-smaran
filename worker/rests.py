"""The line of the book that stands under an answer in writing. A model chooses it among the lines that may be told; code looks
once more, and copies its words. It is no part of the check: without it the answer comes alone.
"""

import asyncio
import logging
from dataclasses import dataclass

from worker.told import NO_LINE

log = logging.getLogger(__name__)

WITHIN = 1.5  # seconds for all its requests together
ANSWERS_FROM = 0.9  # in every language, measured on 75 questions: the surest line for one that no line answers had 0.85, and most of the right ones have more than this
SHOWN_FROM = {"en": 0.7}  # {language: likelihood}, measured: a line that is less likely is wrong too often there to be shown


@dataclass(frozen=True)
class RestsOn:
    line: int
    likelihood: float


async def rests_on(told, answer, ask, begin):
    """The RestsOn of this answer, or None; without an answer, that of the line which answers the question itself. `begin(state, questions)` starts one request and gives its task, which comes to its
    end also when nobody waits for it any more."""
    found = []
    try:
        async with asyncio.timeout(WITHIN):
            for state, questions in told.rests_on(answer) if answer is not None else told.answered_by():
                looks = await asyncio.shield(begin(state, questions))
                found.append(likeliest(looks["line"].probabilities))
    except Exception as problem:  # also when it takes too long, or no money is left for it
        log.info("no line under an answer: %s", type(problem).__name__)
        return None
    best = max(filter(None, found), key=lambda one: one.likelihood, default=None)
    if best is None or best.line > ask.line or best.line not in told.lines:  # there was no later one to choose, and none that is read to nobody; this looks once more
        return None
    return best if best.likelihood >= (ANSWERS_FROM if answer is None else SHOWN_FROM.get(ask.language, 0.0)) else None


def likeliest(probabilities):
    """The likeliest line of one request, if it is likelier than that there is none."""
    lines = {name: likelihood for name, likelihood in probabilities.items() if name != NO_LINE}
    name = max(lines, key=lines.get)
    return RestsOn(int(name), lines[name]) if lines[name] > probabilities[NO_LINE] else None
