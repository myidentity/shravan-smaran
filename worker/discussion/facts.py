"""A remark in a discussion, and whether Svaram may say what the book has instead. Nobody is put right who is not surely wrong:
several checks must all say so, a line that has been read must settle it, and code decides. No LiveKit in here.
"""

import logging
import re
from dataclasses import dataclass

from worker.asking import OutOfMoney
from worker.discussion import words
from worker.discussion.names import everyday_words, put_names_right, story_names
from worker.discussion.requests import all_of
from worker.discussion.rows import sentences_in
from worker.discussion.told import BEFORE, LINE, NO_LINE
from worker.told import sentences
from worker.whose_mother import calls_her_ours
from worker.writer import can_be_spoken

log = logging.getLogger(__name__)

CLAIMS, WRONG, WRONG_IN_ALL, RIGHT_AT_MOST, SAME_AGAIN = 0.5, 0.9, 0.9, 0.3, 0.5  # measured
ENGLISH_SILENT = 5.0  # seconds: everything that is said after it waits for it
HOLDS = 0.5  # what each sentence of a fact needs
SENTENCES = (1, 2, 3)
REPEATED = 6  # words in a row
POINTS_BACK = re.compile(r"(?:It|This|That|These|Those)\b")  # alone, nobody knows what such a sentence is about


@dataclass(frozen=True)
class Looks:
    """What the checks make of one remark."""

    claim: float  # it tells a fact of the story
    wrong: float  # by the lines that have been read
    wrong_in_all: float  # by the whole night's
    right: float  # by the whole night's
    lines: tuple  # for each stretch of the night: (the likeliest line, how likely, how likely it is none)
    before: tuple = ()  # for each fact that was put right here: it is the same mistake again

    @property
    def line(self):
        """The line that settles it, or None."""
        number, sure, none = max(self.lines, key=lambda one: one[1])
        return number if sure > none else None


def puts_right(looks, up_to):
    """The line with which Svaram puts the remark right, or None: all of this must hold. `up_to`: the discussion's line."""
    holds = (
        looks.claim >= CLAIMS,
        looks.wrong >= WRONG,
        looks.wrong_in_all >= WRONG_IN_ALL,
        looks.right <= RIGHT_AT_MOST,
        looks.line is not None and looks.line <= up_to,
        all(again < SAME_AGAIN for again in looks.before),
    )
    return looks.line if all(holds) else None


class Facts:
    def __init__(self, requests, night):
        self.requests, self.night = requests, night
        self._names = story_names()
        self._everyday = everyday_words(night.lines("en").values())

    async def into_english(self, here, heard, language, people=()):
        """What was heard, in English. `people`: the names of those who talk, which are no misheard names of the story."""
        if language != "en":
            heard = await self._english_of(here, heard, language)
        return put_names_right(heard, self._names, self._everyday, people)

    async def _english_of(self, here, heard, language):
        asked = here.into_english(heard, language)
        for _ in range(2):
            english = await self.requests.write(asked, silent=ENGLISH_SILENT)
            if can_be_spoken(english, "en") and not _repeats(english, asked[-1]["content"]):
                return " ".join(english.split())
        raise LookupError("it did not come in English")

    async def what_settles(self, here, remark):
        """The line of the book with which this remark may be put right, or None. Raises OutOfMoney, and nothing else."""
        try:
            return puts_right(await self.looks(here, remark), here.line)
        except OutOfMoney:
            raise
        except Exception as problem:  # whatever went wrong: what was not checked is not put right
            log.warning("a remark was not checked: %s", type(problem).__name__)
            return None

    async def looks(self, here, remark):
        """The three checks of a remark, asked at the same moment."""
        ask = self.requests.check
        claim, read, whole = await all_of(
            ask(*here.claim(remark)), ask(*here.lines_read(remark)), ask(*here.whole_night(remark))
        )
        return Looks(
            claim=claim["claim"].noul,
            wrong=read["wrong"].noul,
            wrong_in_all=whole["wrong"].noul,
            right=whole["right"].noul,
            lines=tuple(_likeliest(which.probabilities) for name, which in whole.items() if name.startswith(LINE)),
            before=tuple(again.noul for name, again in read.items() if name.startswith(BEFORE)),
        )

    async def words(self, here, remark, line, languages):
        """What is said to everybody: the fact as the book has it, or the book's own line alone. Raises OutOfMoney, and nothing else."""
        try:
            said = await self._written(here, remark, line, languages)
            kept = said and await self._that_hold(here, remark, said)
        except OutOfMoney:
            raise
        except Exception as problem:
            log.warning("a fact could not be written or checked: %s", type(problem).__name__)
            kept = None
        if not kept:
            return words.the_line_alone(self.night, line, languages)
        return words.fact(self.night, line, {code: tuple(said[number][code] for number in kept) for code in languages})

    async def _written(self, here, remark, line, languages):
        """{number: {language: sentence}}, whole and without a fault, or None."""
        openings = {code: sentences(self.night, code).get("opening") for code in languages}
        if not all(openings.values()):
            return None
        asked = here.fact(remark, line, languages)
        written = await self.requests.write(asked, len(languages))
        said = sentences_in(written, languages)
        ours = _ours(said)
        if ours or not _is_whole(said, languages):
            again = here.once_more(asked, written, ours) if ours else asked
            said = sentences_in(await self.requests.write(again, len(languages)), languages)
        if _ours(said) or not _is_whole(said, languages):
            return None
        begins = all(said[1][code].lstrip("\"'“‘").startswith(opening) for code, opening in openings.items())
        return said if begins else None

    async def _that_hold(self, here, remark, said):
        """The numbers of the sentences that may be said: the first, and one other. None if the first does not hold."""
        english = {number: said[number]["en"] for number in SENTENCES}
        looks = await self.requests.check(*here.proof_of_fact(remark, english))
        if looks["so_1"].noul < HOLDS:
            return None
        for number in SENTENCES[1:]:
            holds = looks[f"so_{number}"].noul >= HOLDS and looks[f"same_{number}"].noul >= HOLDS
            if holds and not POINTS_BACK.match(english[number]):
                return 1, number
        return (1,)


def _repeats(text, instruction):
    """Whether so many words in a row stand in both that the model has given its instruction back."""
    words, told = text.split(), f" {' '.join(instruction.split())} "
    return any(f" {' '.join(words[start : start + REPEATED])} " in told for start in range(len(words) - REPEATED + 1))


def _likeliest(probabilities):
    number, sure = max(((number, sure) for number, sure in probabilities.items() if number != NO_LINE), key=lambda one: one[1])
    return int(number), sure, probabilities[NO_LINE]


def _is_whole(said, languages):
    return all(code in said.get(number, {}) for number in SENTENCES for code in languages)


def _ours(said):
    """The words that make somebody's mother Svaram's own or the listeners', or None."""
    found = (calls_her_ours(text, code) for rows in said.values() for code, text in rows.items())
    return next((words for words in found if words), None)
