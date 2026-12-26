"""What Svaram may say to a question in a discussion. As in a private talk the answer is written and checked at the same time,
and code decides, in a fixed order, before anything is given back.
"""

import logging

from worker.asking import OutOfMoney
from worker.discussion import words
from worker.discussion.rows import NOT_KNOWN as SAYS_NOT_KNOWN
from worker.discussion.rows import NOT_TOLD as SAYS_NOT_TOLD
from worker.discussion.rows import PRIVATE as SAYS_PRIVATE
from worker.discussion.rows import answer_in
from worker.judge import ANSWER, HELD, ITSELF, LATER, NO_CHECK, NOT_KNOWN, NOT_TOLD, THE_BOOK, THE_WORLD, TO_PROVE, decide, holds
from worker.not_met import named_too_early, names_a_stranger
from worker.whose_mother import calls_her_ours
from worker.writer import first_sentence

log = logging.getLogger(__name__)

PRIVATE, SAID = "private", "said"
PRIVATE_FROM = 0.5


def decide_here(later, told, about):
    """What the check allows: a kind, TO_PROVE or THE_WORLD, as in a private talk; SAID: it asks for what was said here."""
    if about[PRIVATE] >= PRIVATE_FROM:
        return PRIVATE
    others = {kind: sure for kind, sure in about.items() if kind != PRIVATE}
    if max(others, key=others.get) == SAID:
        return SAID
    return decide(later, told, others | {"friends": 0.0})


class Answers:
    def __init__(self, requests, night):
        self.requests, self.night = requests, night

    async def answer(self, here, question, languages):
        """The one thing that may be said to this question, as it was heard. Raises OutOfMoney, and nothing else."""
        asked = here.answer(question, languages)
        writing = self.requests.write(asked, len(languages))
        checking = self.requests.check(*here.question(question))
        try:
            kind, texts = await self._decided(here, question, languages, asked, checking, writing)
        except OutOfMoney:
            raise
        except Exception as problem:  # whatever went wrong: an answer that was not checked is not said
            log.warning("no check or no answer: %s", type(problem).__name__)
            kind, texts = NO_CHECK, None
        finally:
            _let_go(writing)
        if kind != ANSWER:
            return words.fixed(kind, self.night, languages)
        return words.Words(ANSWER, {code: (texts[code],) for code in languages})

    async def _decided(self, here, question, languages, asked, checking, writing):
        looks = await checking
        kind = decide_here(looks["later"].noul, looks["told"].noul, looks["about"].probabilities)
        if kind not in (PRIVATE, SAID) and (looks["itself"].noul >= ITSELF or here.about.is_asked_of(question)):
            kind = THE_BOOK
        if kind in (HELD, NOT_TOLD) and await _says_private(writing, languages):
            return PRIVATE, None
        if kind in (PRIVATE, HELD, NOT_TOLD):
            return kind, None
        written = await writing
        texts, may_quote = answer_in(written, languages), kind == SAID and _somebody_said_so(here)
        ours, early = None if may_quote else _ours(texts), self._too_early(here, question, texts)
        if ours or early or len(texts) < len(languages):
            again = here.once_more(asked, written, ours) if ours else here.without(asked, written, early) if early else asked
            texts = answer_in(await self.requests.write(again, len(languages)), languages)
            if (not may_quote and _ours(texts)) or self._too_early(here, question, texts):
                return NOT_TOLD, None
        if len(texts) < len(languages):
            return NO_CHECK, None
        unknown = _unknown_of(here.about, question, looks["later"].noul, languages)
        if texts["en"] in (SAYS_NOT_TOLD, SAYS_NOT_KNOWN, SAYS_PRIVATE):
            if texts["en"] == SAYS_NOT_KNOWN or (kind == THE_BOOK and texts["en"] == SAYS_NOT_TOLD):
                return unknown
            return (NOT_TOLD if texts["en"] == SAYS_NOT_TOLD else PRIVATE), None
        if kind == THE_BOOK or (kind != SAID and here.about.is_spoken_of(texts["en"], "en")):
            texts = await self._by_the_sheet(here, question, texts)
            return (ANSWER, texts) if texts else unknown
        if self._must_be_proved(here, kind, texts["en"]) and not await self._proved(here, question, texts["en"]):
            return NOT_TOLD, None
        return ANSWER, texts

    def _too_early(self, here, question, texts):
        """A name in it, in whichever language, that this talk has not come to and that nobody has said in it, or None."""
        said = f"{here.talk}\n{question}"
        return next((name for code, text in texts.items() if (name := named_too_early(self.night, here.line, text, code, said))), None)

    def _must_be_proved(self, here, kind, english):
        """What was said here is told from the talk. Else of somebody who comes only in a later night the lines must tell it, whoever brought the name."""
        if kind != SAID and names_a_stranger(self.night, here.line, english, "en"):
            return True
        return kind == TO_PROVE or (kind == THE_WORLD and self.night.names_somebody(english, "en", here.line))

    async def _proved(self, here, question, answer):
        return holds(await self.requests.check(*here.proof_of_answer(question, answer)))

    async def _by_the_sheet(self, here, question, texts):
        """The answer about the book itself as far as the sheet has it: whole, or its first sentence where every language has more than one, or None."""
        firsts = {code: first_sentence(text) for code, text in texts.items()}
        for some in (texts, firsts) if all(firsts[code] != texts[code] for code in texts) else (texts,):
            if not here.about.is_wrong_about_the_shelf(question, some["en"]) and holds(await self.requests.check(*here.proof_by_the_sheet(question, some["en"]))):
                return some
        return None


def _unknown_of(about, question, later, languages):
    """(the kind, the texts) where the sheet does not have it. Of another book nothing comes when one reads on: of the one that was named code says what is true."""
    if about.instead(question, "en"):
        return ANSWER, {code: about.instead(question, code) for code in languages}
    return (HELD if later >= LATER and not about.is_of_the_shelf(question) else NOT_KNOWN), None


async def _says_private(writing, languages):
    """Whether the model that writes has seen that the question is about a private talk. If it does not come, it has not."""
    try:
        return SAYS_PRIVATE in answer_in(await writing, languages).values()
    except OutOfMoney:
        raise
    except Exception:
        return False


def _let_go(writing):
    """Nobody waits for it any more. It comes to its end by itself."""
    if not writing.cancel() and not writing.cancelled():
        writing.exception()  # looked at here, so that asyncio does not write it into the log


def _somebody_said_so(here):
    """A friend may speak of her own mother, and be quoted."""
    return calls_her_ours(here.talk, "en") is not None


def _ours(texts):
    found = (calls_her_ours(text, code) for code, text in texts.items())
    return next((said for said in found if said), None)
