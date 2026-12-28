"""A letter of somebody in a club, on its way into another reader's language: one request, code's look at what came, and what it may cost. It runs in the
server's process, as `written.py` does, and stands in the same line of requests. It is given the letter and names, and opens no store.
"""

import asyncio
import logging
import re
import unicodedata
from types import SimpleNamespace
from typing import NamedTuple

from book.languages import LANGUAGES
from book.names import JOINERS, LETTERS, load_names, spelling_pattern
from worker.asking import NotTaken, OutOfMoney
from worker.letter import ENGLISH, LETTER, asked_to_put_a_letter
from worker.of_a_book import from_english
from worker.told import sentences
from worker.writer import NotWhole, write

log = logging.getLogger(__name__)

ASKED = 2  # times in one try, if what came first is not right
GIVEN_UP_AFTER = 20.0  # seconds from the sending of a request
APART = 1.0  # seconds from one request for a letter to the next: Sarvam answered 429 to a quarter of those that came without a pause (measured)
AT_ONCE = 2  # letters under way: when Sarvam is silent, the other places stay free for questions
TIMES_AS_LONG, LETTERS_MORE = 2, 40  # what comes may be so much longer than the letter
BYTES_A_LETTER = 3  # of an Indian script. No token is less than a byte, so with as many tokens nothing is cut off that the look would let pass
# In the names file these are also words of every day in some language ("मांग" is a demand): with an ending they are not taken for a name.
ALSO_WORDS = ("office", "community")
WORDS_OF_THE_TASK = [" ".join(line.split()) for line in LETTER.splitlines() if len(line) > 30 and "{" not in line]


class Put(NamedTuple):
    """What came of one try."""

    words: str | None  # the letter in the reader's language, or None
    tried: bool  # False: too many at once, no connection or no money: no try was used up
    spent: bool  # the money for letters has ended: the person's, the club's or everybody's of the day


class LetterRoad:
    """`client` is Sarvam's kit, `turns` the line of requests of the questions in writing, `spending` a `worker.spending.Spending`. There is one for a
    server: it keeps its letters a second apart."""

    def __init__(self, client, turns, spending, night):
        self._client, self._turns, self._spending, self._night = client, turns, spending, night
        self._places = asyncio.Semaphore(AT_ONCE)
        self._next_at = 0.0  # by the loop's clock
        self._paced = SimpleNamespace(chat=SimpleNamespace(completions=self._send))

    async def put(self, words, source, target, friends, payer):
        """The letter `words` in the language `target`, as a `Put`. `friends`: the first names of the club's people, as typed. `payer`: a
        `worker.spending.Payer`. Raises nothing for what goes wrong."""
        try:
            return await self._try(words, source, target, friends, payer)
        except OutOfMoney:
            return Put(None, tried=False, spent=True)
        except NotTaken:
            return Put(None, tried=False, spent=False)
        except Exception as problem:  # its text may hold her words, so only its kind is logged
            log.warning("a letter did not come into %s: %s", target, type(problem).__name__)
        return Put(None, tried=True, spent=False)

    async def _try(self, words, source, target, friends, payer):
        messages = asked_to_put_a_letter(words, source, target, self._words_of_the_book(source, target), standing_in(friends, words))
        purse, most_out = self._spending.letters_purse(payer), BYTES_A_LETTER * _longest(words)
        async with self._places:
            turn = self._turns.next(places=1)
            try:
                await turn.comes(None)
                for _ in range(ASKED):
                    came = await self._written(purse, messages, most_out)
                    fault = fault_of(came, words, source, target, friends)
                    if fault is None:
                        return Put(came, tried=True, spent=False)
                    log.info("a letter did not come right into %s: %s", target, fault)
            finally:
                turn.end()
        return Put(None, tried=True, spent=False)

    def _words_of_the_book(self, source, target):
        """What an answer is given of the words file, and not the rows that only a card needs: they are everyday words in a letter, and "Oh, poor thing!" came as "what a sin!". The file
        stands between English and one other language; between two others it has nothing to say."""
        if ENGLISH not in (source, target):
            return []
        return from_english(sentences(self._night, target if source == ENGLISH else source), self._night.book)["words"]

    async def _written(self, purse, messages, most_out):
        try:
            return await write(self._paced, purse, messages, most_out)
        except NotWhole:
            return None

    async def _send(self, **request):
        """One request, also one that follows a 429: in its second, and given up when nothing comes."""
        now = asyncio.get_running_loop().time()
        at = max(now, self._next_at)
        self._next_at = at + APART
        await asyncio.sleep(at - now)
        return await asyncio.wait_for(self._client.chat.completions(**request), GIVEN_UP_AFTER)


def standing_in(friends, words):
    """Those of these first names that stand in the letter as words of their own: Ann is not in "Annual"."""
    words = JOINERS.sub("", words)
    return [friend for friend in friends if friend.strip() and re.search(as_a_word(friend), words)]


def fault_of(result, sent, source, target, names):
    """What code sees wrong with a letter that came back, without its words, or None. `result`: None if it was cut off. `names`: the first names of the
    club's people. A line break, a heart and a friend's name in either script are nothing wrong."""
    if not result or not result.strip():
        return "nothing whole"
    if " ".join(result.split()) == " ".join(sent.split()) or script_of(target) not in scripts_in(result):
        if _has_words(sent, source, target, names):
            return "not put into it"
    if scripts_in(result) - scripts_in(sent) - {script_of(target)}:
        return "another script"
    if any(line in " ".join(result.split()) for line in WORDS_OF_THE_TASK):
        return "the task"
    spellings = {source, target, ENGLISH}  # people write a name in Latin letters in any language
    if not names_of_the_story(sent, spellings) <= _loosely(result, spellings) or not names_of_the_story(result, spellings) <= _loosely(sent, spellings):
        return "names"
    if len(result) > _longest(sent):
        return "too long"
    return None


def _longest(sent):
    return TIMES_AS_LONG * len(sent) + LETTERS_MORE


def script_of(language):
    return LANGUAGES[language].script_name.upper()


def scripts_in(text):
    """The scripts of its letters, as Unicode names them. A mark is no letter: that of a heart belongs to none."""
    return {unicodedata.name(character, "").split(" ")[0] for character in text if unicodedata.category(character).startswith("L")}


def _has_words(sent, source, target, names):
    """Whether there is anything in it to be put into another language: a letter of names, numbers or emoji alone may come back as it was."""
    rest = JOINERS.sub("", sent)
    for name in names:
        if name.strip():
            rest = re.sub(as_a_word(name), " ", rest)
    for name in load_names():
        for language in {source, target, ENGLISH}:
            rest = re.sub(as_a_word(name.spelled[language]), " ", rest, flags=re.IGNORECASE)
    return bool(scripts_in(rest))


def as_a_word(name):
    """The name where it begins a word. In Latin letters it ends there too, or before an 's; an Indian language puts an ending on it."""
    name = JOINERS.sub("", name.strip())
    ends = rf"(?![{LETTERS}])" if name.isascii() else ""
    return rf"(?<![{LETTERS}]){re.escape(name)}{ends}"


def names_of_the_story(text, languages):
    """The names that surely stand in it: Ram is not in "ramble", nor in the Kannada word for comfort. The longest is looked for first."""
    text, found = JOINERS.sub("", text), set()
    for name in sorted(load_names(), key=lambda one: -len(one.spelled[ENGLISH])):
        for language in languages:
            whole = language == ENGLISH or name.kind in ALSO_WORDS
            ends = rf"(?:['’]?s)?(?![{LETTERS}])" if whole else ""
            pattern = re.compile(rf"(?<![{LETTERS}])(?:{spelling_pattern(name, language).pattern}){ends}", re.IGNORECASE)
            text, times = pattern.subn(" ", text)
            if times:
                found.add(name)
    return found


def _loosely(text, languages):
    """The names that may stand in it, also as a part of a word: a name is not missed because of its ending, nor Ram beside the Ramayana."""
    text = JOINERS.sub("", text)
    return {name for name in load_names() if any(spelling_pattern(name, language).search(text) for language in languages)}
