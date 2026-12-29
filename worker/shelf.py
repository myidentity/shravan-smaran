"""Asking the shelf, in the server's process: `MESSAGES.md`, "Asking the shelf". Here stands who waits for an answer, what it may cost and how long it may take; how the books are found stands in
`suits.py`, how speech becomes words in `shelf_ear.py`; that the clubs are asked for in the same way, in `clubs_asked.py`. It takes its turns in the line of requests of the questions in writing (`written.py`), and has nothing else of theirs.

Kept nowhere: no store is opened here, a log holds only the kind of an error, the ledger only what a request cost. For a minute the words are held in memory, so that the same ones are not paid twice.
"""

import asyncio
import logging
from functools import partial
from types import SimpleNamespace

from book.prices import hearing_cost
from book.sarvam import Plain
from book.shelf import load_shelf
from book.vectors import load_vectors
from worker.asking import OutOfMoney
from worker.shelf_ear import LONGEST_SPOKEN, written_down
from worker.suits import ABOUT_WORDS, MOST_BROUGHT, Brought, Kit, find, most_of_an_asking

log = logging.getLogger(__name__)

TOO_LONG = 10.0  # seconds after it was taken an asking has failed, and whatever is under way for it ends
A_MINUTE = 60.0  # so long the same words from the same address are the same asking
FOUND, NONE, OVER, FAILED = "found", "none", "over", "failed"


class _Asked:
    """One request in words, and everybody who waits for what comes of it."""

    def __init__(self):
        self.waits, self.told, self.task = [], None, None


class Asking:
    """`client`: Sarvam's kit; `way`: `book.vectors.Vectors`; `turns`: the line of requests; `spending`: a `worker.spending.Spending`; `most_in_line`: how many may stand in it before nobody is
    taken any more; `here`: {language: the ids of the books that whoever reads it can read here} (`book.shelf.can_be_read`). An `asker` is a `worker.spending.AtTheShelf`. Everything is used inside one running loop."""

    called = "books"  # what is brought, in what is told

    def __init__(self, client, way, turns, spending, most_in_line, shelf=None, vectors=None, here=None):
        self._client, self._way, self._turns, self._spending, self._most_in_line = client, way, turns, spending, most_in_line
        self._shelf = shelf or load_shelf()
        self._vectors = _of_today(self._shelf) if vectors is None else vectors
        self._here = here or {}
        self._needs = self._most_of_one()
        self._asked = {}  # {(address, language, words): _Asked} of the last minute
        self._tasks = set()  # what thinks, and each request that is under way

    def _most_of_one(self):
        """The rupees that one asking can need."""
        return max(most_of_an_asking(self._shelf, language) for language in ABOUT_WORDS)

    async def _find(self, kit, text, language, each):
        """(the `worker.suits.Brought` of a request, the id of what is named beside them as the nearest, or None)."""
        found, order = await find(kit, self._shelf, self._vectors, text, language, each=each)
        here = self._here.get(language, ())
        found = example_first(found, self._shelf, here, text, language)
        return found, nearest_here(found, order, here)

    def is_open(self):
        """Whether anybody can ask at all today."""
        return self._vectors is not None and self._spending.shelf_is_open(self._needs)

    def refuses(self, asker, speaks=False):
        """Whether a new asking of theirs is taken now: None, "all" (no rupees are left for it), or "busy" (too many stand in line). `speaks`: it is to be written down first."""
        if self._vectors is None or self._spending.shelf_is_over(asker, self._needs + (hearing_cost(LONGEST_SPOKEN) if speaks else 0.0)):
            return "all"
        return "busy" if self._turns.waiting >= self._most_in_line else None

    def knows(self, text, language, asker):
        """Whether these words were asked from there within a minute: then they cost nothing more."""
        return _key(text, language, asker) in self._asked

    def take(self, text, language, asker, tell):
        """Take a request and return at once, with a function that takes it back. `tell({"how": ..., "books": [...]})`, or `"clubs"`, is called once, later, never before this has returned, and not at all
        when it was taken back. Raises nothing for what goes wrong at Sarvam."""
        loop, key = asyncio.get_running_loop(), _key(text, language, asker)
        one = self._asked.get(key)
        if one is None:
            one = self._asked[key] = _Asked()
            one.task = self._begin(self._think(key, one, text, language, asker, loop.time() + TOO_LONG))
            loop.call_later(A_MINUTE, self._forget, key, one)
        if one.told is not None:
            loop.call_soon(_tell, tell, one.told)
            return lambda: None
        one.waits.append(tell)
        return partial(self._take_back, key, one, tell)

    def _take_back(self, key, one, tell):
        if tell in one.waits:
            one.waits.remove(tell)
            if not one.waits and one.told is None:
                one.task.cancel()
                self._forget(key, one)

    def _forget(self, key, one):
        if self._asked.get(key) is one:
            del self._asked[key]

    async def _think(self, key, one, text, language, asker, until):
        how, brought, near = FAILED, [], None
        turn = self._turns.next(places=1)
        try:
            await turn.comes(TOO_LONG)
            kit = Kit(turn.client(self._client), SimpleNamespace(of=turn.counted(self._way.of)), self._spending.shelf_purse(asker))
            came, near = await self._find(kit, text, language, partial(self._to_its_end, until))
            how, brought = FOUND if came else NONE, [{"id": found.id, "why": found.why} for found in came]
        except OutOfMoney:
            how = OVER
        except Exception as problem:  # its text may hold her words, so only its kind is logged
            log.warning("the shelf gave no answer: %s", type(problem).__name__)
        finally:
            turn.end()
        one.told = {"how": how, self.called: brought} | ({"near": near} if near else {})
        if how not in (FOUND, NONE):
            self._forget(key, one)  # asked again it is tried again
        for tell in one.waits:
            _tell(tell, one.told)
        one.waits = []

    async def hear(self, sound, kind, language, asker):
        """The words of a recording, empty where nobody spoke, or None when none came."""
        until = asyncio.get_running_loop().time() + TOO_LONG
        turn = self._turns.next(places=1)
        try:
            await turn.comes(TOO_LONG)
            transcribe = turn.counted(self._client.speech_to_text.transcribe)
            return await self._to_its_end(until, written_down(transcribe, self._spending.shelf_purse(asker), sound, kind, language, self._shelf))
        except Exception as problem:
            log.warning("what was said to the shelf did not come in words: %s", type(problem).__name__)
            return None
        finally:
            turn.end()

    async def _to_its_end(self, until, request):
        """A request that was sent is paid. So whoever is not waited for any more leaves it to end by itself, and the ledger holds what it cost, not what it could have; only its time ends it."""

        async def in_its_time():
            async with asyncio.timeout_at(until):
                return await request

        sent = self._begin(in_its_time())
        await asyncio.wait({sent})
        return sent.result()

    def _begin(self, what):
        task = asyncio.get_running_loop().create_task(what)
        self._tasks.add(task)
        task.add_done_callback(self._ended)
        return task

    def _ended(self, task):
        self._tasks.discard(task)
        if not task.cancelled():
            task.exception()  # looked at here, or asyncio writes the whole of it into the log

    async def close(self):
        """End what is under way: whoever asked is told nothing more."""
        tasks = list(self._tasks)
        for task in tasks:
            task.cancel()
        await asyncio.gather(*tasks, return_exceptions=True)
        await self._way.close()


def example_first(found, shelf, here, text, language):
    """What was found; where these words are an example of the shelf's, its book at the head, also when the model has left it out: the example was written for it. Without a sentence of the model's it
    has its row's own. Only while it can be read here, as the example itself is shown only then."""
    asked = " ".join(text.split())
    its = next((one["id"] for one in shelf.examples if one["id"] in here and asked in one["says"].values()), None)
    if its is None:
        return found
    first = next((one for one in found if one.id == its), None) or Brought(its, next(book for book in shelf.books if book.id == its).says[language], None)
    return [first, *(one for one in found if one.id != its)][:MOST_BROUGHT]


def nearest_here(found, order, here):
    """The id of the nearest book that can be read here, where books were found and none of them can be; else None. `order`: the ids of all of them, the nearest first."""
    if not found or any(one.id in here for one in found):
        return None
    return next((one for one in order if one in here), None)


def _key(text, language, asker):
    return asker.mark or asker.person, language, " ".join(text.split())


def _of_today(shelf):
    """The kept vectors, or None: then nobody can ask, and whoever runs the server is told why."""
    try:
        return load_vectors(shelf)
    except Plain as problem:
        log.error("the shelf cannot be asked: %s", problem)
        return None


def _tell(tell, told):
    try:
        tell(told)
    except Exception as problem:  # the others are told all the same
        log.error("what the shelf brought could not be told: %s", type(problem).__name__)
