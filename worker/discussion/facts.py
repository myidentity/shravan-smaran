"""A remark in a discussion, and whether Svaram may say what the book has instead. Nobody is put right who is not surely wrong:
several checks must all say so, a line that has been read must settle it, and code decides. No LiveKit in here.
"""

import logging
import re
from dataclasses import dataclass, replace

from worker.asking import OutOfMoney
from worker.discussion import words
from worker.discussion.echo import is_in_other_letters
from worker.discussion.first_person import says_i
from worker.discussion.memory import is_a_memory
from worker.discussion.names import everyday_words, put_names_right, story_names
from worker.discussion.requests import all_of
from worker.discussion.rows import sentences_in, without_opening
from worker.discussion.told import A_FACT, BEFORE, CHOICE, CLAIM, KIND, LINE, NO_LINE, YES_OR_NO
from worker.told import sentences
from worker.whose_mother import calls_her_ours
from worker.writer import can_be_spoken

log = logging.getLogger(__name__)

CLAIMS, WRONG, WRONG_IN_ALL, RIGHT_AT_MOST, SAME_AGAIN = 0.5, 0.9, 0.9, 0.3, 0.5  # measured
# How it is asked whether a remark tells a fact of the story, by the language in which it was SAID: with a bar, or the likeliest of the kinds.
CLAIM_ASKED = {"en": YES_OR_NO, "kn": YES_OR_NO}  # each as the measure has it (`tests/facts.py`)
ENGLISH_SILENT = 5.0  # seconds: everything that is said after it waits for it
HOLDS = 0.5  # what each sentence of a fact needs
SENTENCES = (1, 2, 3)
REPEATED = 6  # words in a row
POINTS_BACK = re.compile(r"(?:It|This|That|These|Those)\b")  # alone, nobody knows what such a sentence is about


@dataclass(frozen=True)
class Looks:
    """What the checks make of one remark."""

    claim: float | None  # it tells a fact of the story; None: that was not asked with yes or no
    kinds: dict | None  # {what kind of remark it is: how likely}; None: that was not asked
    wrong: float  # by the lines that have been read
    wrong_in_all: float  # by the whole night's
    right: float  # by the whole night's
    lines: tuple  # for each stretch of the night: (the likeliest line, how likely, how likely it is none)
    before: tuple = ()  # for each fact that was put right here: it is the same mistake again
    wrong_as_said: float | None = None  # by the whole night's, in the language in which it was said; None: that was not asked
    right_as_said: float | None = None

    @property
    def line(self):
        """The line that settles it, or None."""
        number, sure, none = max(self.lines, key=lambda one: one[1])
        return number if sure > none else None

    @property
    def kind(self):
        """The likeliest."""
        return max(self.kinds, key=self.kinds.get)


def what_stops(looks, up_to, way):
    """The checks that keep Svaram silent, by their names. `up_to`: the discussion's line. `way`: how it was asked for a fact of the story."""
    holds = {
        "claim": looks.kind == A_FACT if way == CHOICE else looks.claim >= CLAIMS,
        "wrong": looks.wrong >= WRONG,
        "wrong in all": looks.wrong_in_all >= WRONG_IN_ALL,
        "right": looks.right <= RIGHT_AT_MOST,
        "line": looks.line is not None and looks.line <= up_to,
        "before": all(again < SAME_AGAIN for again in looks.before),
        "wrong as said": looks.wrong_as_said is None or looks.wrong_as_said >= WRONG_IN_ALL,
        "right as said": looks.right_as_said is None or looks.right_as_said <= RIGHT_AT_MOST,
    }
    return [name for name, it_holds in holds.items() if not it_holds]


def puts_right(looks, up_to, way):
    """The line with which Svaram puts the remark right, or None: nothing may stop it."""
    return None if what_stops(looks, up_to, way) else looks.line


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

    async def what_settles(self, here, remark, heard, language):
        """The line of the book with which this remark may be put right, or None. `heard`: the same as it was said, in `language`.
        Raises OutOfMoney, and nothing else."""
        try:
            way = CLAIM_ASKED[language]
            looks = await self.looks(here, remark, heard, language, (way,))
            return looks and puts_right(looks, here.line, way)
        except OutOfMoney:
            raise
        except Exception as problem:  # whatever went wrong: what was not checked is not put right
            log.warning("a remark was not checked: %s", type(problem).__name__)
            return None

    async def looks(self, here, remark, heard, language, ways):
        """The three checks of a remark, and the one more that what was not said in English needs before it is put right. None for a memory:
        that is never put right, and nothing is asked. `ways`: how to ask for a fact of the story; the measure asks in both."""
        if is_a_memory(remark, self._names):
            return None
        looks = await self._first_looks(here, remark, ways)
        if language == "en" or not any(puts_right(looks, here.line, way) for way in ways):
            return looks
        said = await self.requests.check(*here.as_it_was_said(heard))
        return replace(looks, wrong_as_said=said["wrong"].noul, right_as_said=said["right"].noul)

    async def _first_looks(self, here, remark, ways):
        """Asked at the same moment."""
        ask = self.requests.check
        *told, read, whole = await all_of(
            *(ask(*here.claim(remark, way)) for way in ways), ask(*here.lines_read(remark)), ask(*here.whole_night(remark))
        )
        told = {name: answer for one in told for name, answer in one.items()}
        return Looks(
            claim=told[CLAIM].noul if CLAIM in told else None,
            kinds=dict(told[KIND].probabilities) if KIND in told else None,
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
            kept = await self._that_hold(here, remark, said) if 1 in said else None
        except OutOfMoney:
            raise
        except Exception as problem:
            log.warning("a fact could not be written or checked: %s", type(problem).__name__)
            kept = None
        if not kept:
            return words.the_line_alone(self.night, line, languages)
        return words.fact(self.night, line, {code: tuple(said[number][code] for number in kept) for code in languages})

    async def _written(self, here, remark, line, languages):
        """{number: {language: sentence}} of those that are whole and without a fault in every language. A fault is asked about once more;
        what was whole before is kept, whatever comes then."""
        openings = {code: sentences(self.night, code).get("opening") for code in languages}
        if not all(openings.values()):
            return {}
        asked = here.fact(remark, line, languages)
        written = await self.requests.write(asked, len(languages))
        said = sentences_in(written, languages)
        whole = _whole(said, openings)
        if len(whole) == len(SENTENCES):
            return whole
        ours = _ours(said)
        return whole | await self._once_more(here.fact_once_more(asked, written, ours) if ours else asked, openings)

    async def _once_more(self, asked, openings):
        try:
            return _whole(sentences_in(await self.requests.write(asked, len(openings)), openings), openings)
        except OutOfMoney:
            raise
        except Exception as problem:
            log.warning("a fact was not written once more: %s", type(problem).__name__)
            return {}

    async def _that_hold(self, here, remark, said):
        """The numbers of the sentences that may be said: the first, and one other. None if the first does not hold."""
        english = {number: rows["en"] for number, rows in said.items()}
        looks = await self.requests.check(*here.proof_of_fact(remark, english))
        if looks["so_1"].noul < HOLDS:
            return None
        for number in sorted(english)[1:]:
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


def _whole(said, openings):
    """The sentences that are there in every language, without a fault in any. `openings`: {language: what the first begins with}."""
    return {
        number: said[number]
        for number in SENTENCES
        if set(said.get(number, {})) == set(openings) and not _ours({number: said[number]}) and not _is_empty(said[number], openings)
    }


def _is_empty(rows, openings):
    """Whether a row says nothing to those who read it: only the opening stands there, or the English in the letters of their language."""
    told = {code: without_opening(text, openings[code]) for code, text in rows.items()}
    return not all(told.values()) or any(is_in_other_letters(told["en"], text) for code, text in told.items() if code != "en")


def _ours(said):
    """The words that make somebody's mother Svaram's own or the listeners', or in which Svaram itself says "I" or "our"; or None."""
    found = (look(text, code) for look in (calls_her_ours, says_i) for rows in said.values() for code, text in rows.items())
    return next((words for words in found if words), None)
