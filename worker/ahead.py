"""Where the book tells what somebody asks for too early. The lines after hers, as far as the book is here, are looked through, and what comes back is a place: never a word of what stands there, and nothing of it
goes to the model that writes.

Two requests to the model that checks. First which of these lines answers what was asked: a milestone's lines count together, for three that tell it share the choice among them. Then whether those that were chosen
do tell it, for "If the master beats me" is the surest line for "Does the teacher beat him?", and no answer: asked in three ways at once, and their middle counts, for each of them alone is wrong now and then, and
not about the same questions. Measured by `tests.where`.
"""

import asyncio
import logging
from dataclasses import dataclass, replace
from statistics import mean

from worker.checks import yes_or_no
from worker.of_a_book import as_told
from worker.told import NO_LINE, STATE

log = logging.getLogger(__name__)

WITHIN = 2.0  # seconds for all its requests together
A_SHARE = 0.15  # of one choice: a milestone with less is not looked at once more
TELLS_IT = 0.65  # tried on 138 questions, none of them of the measure: 76 of the 82 that a line tells had as much, and the surest of the 56 that none tells had 0.57
AT_MOST, OF_SOME_WEIGHT = 3, 0.05  # so many lines of a milestone are looked at once more, each with so much of the choice
BEFORE, AFTER = 3, 1  # lines that stand beside each of them, so that one sees who "he" is

NOWHERE = "nowhere"  # every line was looked at, and none tells it
DO_THEY_TELL_IT = (  # (what is asked, what counts as a yes, what as a no)
    (
        'A reader asked: "{question}" The book says: "{lines}" Does this answer the question?',
        "whoever has read this knows what was asked, be the answer a yes or a no: it tells it of the same person, and as something that is so.",
        "it tells of somebody else or of another matter, or says only what would be if something else were; or one still could only guess.",
    ),
    (
        '"{question}" Do the words "{lines}" tell the answer, so that a finger could be put on it?',
        "they say it, perhaps in other words, of the same person.",
        "they do not say it; one could only guess.",
    ),
    (
        'A reader asked: "{question}" and is shown this in the book: "{lines}" Has the reader got the answer now, or must the reader read on for it?',
        "the reader has got it: what was asked is told here.",
        "the reader must read on: what was asked is still open, or this is about something else.",
    ),
)


@dataclass(frozen=True)
class Place:
    night: int
    line: int  # the likeliest of those that tell it


async def where_told(told, ask, night, begin):
    """The Place where the book tells what was asked; NOWHERE; or None where nobody could look: it took too long, something went wrong, or no money is left. `begin`: as in `worker/rests.py`."""
    try:
        async with asyncio.timeout(WITHIN):
            return await _look(told, ask, night, begin)
    except Exception as problem:
        log.info("no look into what comes: %s", type(problem).__name__)
        return None


async def _look(told, ask, night, begin):
    whole = night.up_to(night.book_at(ask.line).nights[-1].last, "en")
    who, later = night.who_up_to(max(whole)), {number: words for number, words in whole.items() if number > ask.line}
    places = []
    for state, questions in replace(told, lines=later, who=who).answered_by():
        looks = await asyncio.shield(begin(state, questions))
        places += _places(looks["line"].probabilities, later, night)
    if not places:
        return NOWHERE
    places.sort(key=lambda lines: min(lines))  # where two milestones tell it, she comes to the first of them first
    near = {number: whole[number] for number in sorted({n for lines in places for line in lines for n in range(line - BEFORE, line + AFTER + 1)} & whole.keys())}
    asked = {name: one for k, lines in enumerate(places) for name, one in _do_they_tell_it(k, told.question, " ".join(whole[line] for line in sorted(lines))).items()}
    looks = await asyncio.shield(begin(STATE.format(who=who, lines=as_told(told.book, near)), asked))
    for k, lines in enumerate(places):
        if mean(looks[name].noul for name in _names(k)) >= TELLS_IT:
            likeliest = max(lines, key=lines.get)
            return Place(night.of(likeliest).number, likeliest)
    return NOWHERE


def _places(probabilities, later, night):
    """[{line: its share}] of one choice, for each milestone that has enough of it."""
    there = {}
    for name, share in probabilities.items():
        if name != NO_LINE and name.isdecimal() and int(name) in later:  # there was no other one to choose; this looks once more
            there.setdefault(night.of(int(name)).number, {})[int(name)] = share
    return [_the_best(lines) for lines in there.values() if sum(lines.values()) >= A_SHARE]


def _the_best(lines):
    first, *others = sorted(lines, key=lines.get, reverse=True)[:AT_MOST]
    return {line: lines[line] for line in (first, *(one for one in others if lines[one] >= OF_SOME_WEIGHT))}


def _names(k):
    return [f"there {k} {way}" for way in range(len(DO_THEY_TELL_IT))]


def _do_they_tell_it(k, question, lines):
    """{name: what is asked} of the lines of one milestone."""
    return {name: yes_or_no(asked.format(question=question, lines=lines), yes, no) for name, (asked, yes, no) in zip(_names(k), DO_THEY_TELL_IT)}
