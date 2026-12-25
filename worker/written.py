"""Questions in writing, answered in the server's process: `MESSAGES.md`, "A question in writing". It opens no call and needs no
LiveKit. This is the only code outside of the worker's own program that sees a private question.
"""

import asyncio
import logging
from dataclasses import dataclass

from sarvamai import AsyncSarvamAI

from book.ledger import LEDGER
from book.sarvam import KEY_NAME, client_from_environment
from server.db import open_db
from worker.asking import OutOfMoney, Purse, limit_of
from worker.in_writing import answer_in_writing, as_told, without_an_answer
from worker.judge import Judge
from worker.notebook import Notebook
from worker.quiet_log import keep_words_out
from worker.turns import Turns

log = logging.getLogger(__name__)

WAITS_FOR_ITS_TURN = 15.0  # seconds, then it gets the fixed sentence
OVER = {"kind": "over", "text": "", "book": None, "sound": None}  # no answer: the money came to its end on the way


@dataclass(frozen=True)
class Whose:
    """For whom a request to Sarvam is paid. Every row of the ledger that a question makes holds both."""

    room: str  # the name of their own room (`server.settings.own_room`): every store has a person 1
    mark: str | None  # of the address they came from, or None where it is not known


@dataclass(frozen=True)
class _Question:
    """One that has no answer yet."""

    person: int
    whose: Whose
    tell: list  # everybody who waits for the answer


class WrittenAnswers:
    """`client` is Sarvam's kit, `limits` a `server.limits.Limits`. Everything is used inside one running loop."""

    def __init__(self, *, db_path, night, client, purse, limits, clock):
        self._db, self._night, self._client, self._purse = open_db(db_path), night, client, purse
        self._limits, self._clock = limits, clock
        self._turns = Turns(limits.requests_at_once)
        self._under_way = {}  # {the number of its press: _Question}
        self._judges, self._tasks = set(), set()

    def refuses(self, person, whose):
        """Whether a new question of theirs is taken now: None, or why not: "all" (no rupees are left for it), "busy" (one of theirs, or
        too many from their address, are under way, or too many stand in line)."""
        if self.over(whose) == "all":
            return "all"
        theirs = [one for one in self._under_way.values() if one.person == person]
        from_there = [one for one in self._under_way.values() if whose.mark is not None and one.whose.mark == whose.mark]
        limits = self._limits
        busy = len(theirs) >= limits.typed_a_person or len(from_there) >= limits.typed_an_address
        return "busy" if busy or self._turns.waiting >= limits.typed_in_turn else None

    def take(self, person, ask, text, whose, tell):
        """Take a question and return at once, when it stands in `questions`. `ask`: the number of its row in `asks`, which the server has
        written. `tell(message)` is called once, later, with the `written` of `MESSAGES.md` but for `q`, which the server adds from its own row,
        never before this has returned.
        The same `ask` again asks and pays for nothing new: its answer is told, or will be. Raises nothing for what goes wrong at Sarvam."""
        if ask in self._under_way:
            self._under_way[ask].tell.append(tell)
            return
        notebook = Notebook(self._db, person)
        press = notebook.ask(ask)
        if press is None:
            raise LookupError("there is no such press of theirs")
        number, text = notebook.question_of(press) or (notebook.write_question(press, text), text)
        if answered := notebook.answered(number):
            asyncio.get_running_loop().call_soon(_tell, tell, as_told(self._night, press, answered))
            return
        self._under_way[ask] = _Question(person, whose, [tell])
        task = asyncio.get_running_loop().create_task(self._think(self._turns.next(), notebook, press, number, text))
        self._tasks.add(task)
        task.add_done_callback(self._tasks.discard)

    async def _think(self, turn, notebook, press, number, text):
        judge = Judge(turn.client(self._client), self._purse, self._night, notebook)
        self._judges.add(judge)
        told = await self._answer(turn, judge, notebook, press, number, text)
        turn.end()
        for tell in self._under_way.pop(press.number).tell:
            _tell(tell, told)
        await judge.at_rest()
        self._judges.discard(judge)

    async def _answer(self, turn, judge, notebook, press, number, text):
        try:
            await turn.comes(WAITS_FOR_ITS_TURN)
            return await answer_in_writing(judge, self._night, notebook, press, number, text)
        except OutOfMoney:
            return OVER
        except Exception as problem:  # its text may hold her words, so only its kind is logged
            log.warning("question %s has no answer: %s", number, type(problem).__name__)
        return without_an_answer(self._night, notebook, press, number)

    def over(self, whose):
        """What is used up for them today: None, "talk" or "all". Cheap enough to be asked for each message to a page."""
        return None

    async def sound(self, word):
        """The sound at `/said/<word>` as (content type, an async iterator of bytes that begins as soon as there is sound), or None for a word
        that stands under no answer. Raises `worker.voice.VoiceFailed`, or `worker.asking.OutOfMoney`."""
        raise NotImplementedError

    async def close(self):
        """End what is under way: whoever asked is told nothing more, and asks again."""
        tasks = list(self._tasks)
        for task in tasks:
            task.cancel()
        await asyncio.gather(*tasks, *(judge.close() for judge in self._judges), return_exceptions=True)
        self._db.close()


def _tell(tell, told):
    try:
        tell({"t": "written", **told})
    except Exception as problem:  # the others are told all the same
        log.error("an answer could not be told: %s", type(problem).__name__)


def written_answers(env, *, db_path, night, limit, limits, clock):
    """A `WrittenAnswers` for the server's program: Sarvam's kit with the key of `env`, and the one ledger with `limit` rupees over
    everything it holds. Raises `Plain`, one sentence, without a key or without a limit."""
    limit = limit_of(limit)
    client_from_environment(env)  # refuses in a plain sentence when there is no key
    keep_words_out()
    client = AsyncSarvamAI(api_subscription_key=env[KEY_NAME].strip())
    return WrittenAnswers(db_path=db_path, night=night, client=client, purse=Purse(LEDGER, limit=limit), limits=limits, clock=clock)
