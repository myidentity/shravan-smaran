"""A remark in a discussion, and whether Svaram may say what the book has instead. Nobody is put right who is not surely wrong:
several checks must all say so, a line that has been read must settle it, and code decides. No LiveKit in here.
"""

import logging
import re
from dataclasses import dataclass, replace

from worker.asking import OutOfMoney
from worker.discussion.memory import is_a_memory
from worker.discussion.names import everyday_words, put_names_right, story_names, sure_names
from worker.discussion.requests import all_of
from worker.discussion.told import A_FACT, AN_OPINION, BEFORE, BEHIND, CHOICE, CLAIM, KIND, LINE, NO_LINE, YES_OR_NO
from worker.not_met import not_met
from worker.writer import can_be_spoken

log = logging.getLogger(__name__)

CLAIMS, WRONG, WRONG_IN_ALL, RIGHT_AT_MOST, SAME_AGAIN = 0.5, 0.9, 0.9, 0.3, 0.5  # measured
BEHIND_AN_OPINION = 0.8  # measured, in English alone
# How it is asked whether a remark tells a fact of the story, by the language in which it was SAID: with a bar, or the likeliest of the kinds.
CLAIM_ASKED = {"en": CHOICE, "kn": CHOICE, "hi": CHOICE}  # each as the measure has it (`tests/facts.py`)
ENGLISH_SILENT = 5.0  # seconds: everything that is said after it waits for it
REPEATED = 6  # words in a row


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
    behind: float | None = None  # an opinion that tells something of the story as so; None: that was not asked

    @property
    def line(self):
        """The line that settles it, or None."""
        number, sure, none = max(self.lines, key=lambda one: one[1])
        return number if sure > none else None

    @property
    def kind(self):
        """The likeliest."""
        return max(self.kinds, key=self.kinds.get)

    @property
    def tells_a_fact(self):
        """By the choice: it is one, or an opinion that has one in it."""
        return self.kind == A_FACT or (self.kind == AN_OPINION and self.behind is not None and self.behind >= BEHIND_AN_OPINION)


def what_stops(looks, up_to, way):
    """The checks that keep Svaram silent, by their names. `up_to`: the discussion's line. `way`: how it was asked for a fact of the story."""
    holds = {
        "claim": looks.tells_a_fact if way == CHOICE else looks.claim >= CLAIMS,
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
        self._everyday = {}  # {the last line of a night: the words that the book writes small up to there}

    def _names(self, here):
        """Those that this talk has come to: another one is put right to nobody, and in what somebody tells of their own life it is no name of the story."""
        return story_names(not_met(self.night, here.line))

    def _everyday_words(self, here):
        last = self.night.of(here.line).last
        if last not in self._everyday:
            self._everyday[last] = everyday_words(self.night.up_to(last, "en").values())
        return self._everyday[last]

    async def into_english(self, here, heard, language, people=()):
        """What was heard, in English. `people`: the names of those who talk, which are no misheard names of the story."""
        if language != "en":
            heard = await self._english_of(here, heard, language)
        return put_names_right(heard, self._names(here), self._everyday_words(here), people)

    async def _english_of(self, here, heard, language):
        asked = here.into_english(sure_names(heard, language), language)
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
        that is never put right, and nothing is asked. `ways`: how to ask for a fact of the story; the measure asks in both. An opinion said in English
        that all the others have wrong is asked about once more: "I think", or "because", often has a plain fact behind it."""
        if is_a_memory(remark, self._names(here)):
            return None
        looks = await self._first_looks(here, remark, ways)
        if language == "en" and CHOICE in ways and looks.kind == AN_OPINION and what_stops(looks, here.line, CHOICE) == ["claim"]:
            behind = await self.requests.check(*here.behind(remark))
            return replace(looks, behind=behind[BEHIND].noul)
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


def _repeats(text, instruction):
    """Whether so many words in a row stand in both that the model has given its instruction back."""
    words, told = text.split(), f" {' '.join(instruction.split())} "
    return any(f" {' '.join(words[start : start + REPEATED])} " in told for start in range(len(words) - REPEATED + 1))


def _likeliest(probabilities):
    number, sure = max(((number, sure) for number, sure in probabilities.items() if number != NO_LINE), key=lambda one: one[1])
    return int(number), sure, probabilities[NO_LINE]
