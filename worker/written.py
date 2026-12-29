"""Questions in writing, answered in the server's process: `MESSAGES.md`, "A question in writing". It opens no call and needs no
LiveKit. This and the cards of what somebody asked (`worker/smaran/own.py`) are the only code outside of the worker's own program that sees a private
question.
"""

import asyncio
import logging
from contextlib import asynccontextmanager
from dataclasses import dataclass

from sarvamai import AsyncSarvamAI

from book.ledger import LEDGER
from book.sarvam import KEY_NAME, client_from_environment
from book.shelf import can_be_read
from book.vectors import Vectors
from server.db import open_db
from worker.asking import OutOfMoney, Purse, limit_of
from worker.clubs_asked import ClubsAsked
from worker.guard import Guard
from worker.in_writing import answer_in_writing, as_told, without_an_answer
from worker.judge import Judge
from worker.letters import LetterRoad
from worker.notebook import Notebook, answer_at
from worker.quiet_log import keep_words_out
from worker.said import Sounds
from worker.shelf import Asking
from worker.smaran.own import Again, read_aloud
from worker.spending import Spending, Whose, most_of_a_question
from worker.turns import Turns
from worker.voice import SarvamVoice

log = logging.getLogger(__name__)

WAITS_FOR_ITS_TURN = 15.0  # seconds, then it gets the fixed sentence
OVER = {"kind": "over", "text": "", "book": None, "sound": None}  # no answer: the money came to its end on the way


@dataclass(frozen=True)
class _Question:
    """One that has no answer yet."""

    person: int
    whose: Whose
    tell: list  # everybody who waits for the answer


class WrittenAnswers:
    """`client` is Sarvam's kit, `limits` a `server.limits.Limits`, `synthesize` Svaram's voice, Sarvam's if none is given; `way`: a
    `book.vectors.Vectors`, without which nobody can ask the shelf. Everything is used inside one running loop."""

    def __init__(self, *, db_path, night, client, purse, limits, clock, synthesize=None, way=None):
        self._db, self._night, self._client, self._limits = open_db(db_path), night, client, limits
        self._spending = Spending(purse, limits, clock, most_of_a_question(night))
        self._synthesis = synthesize or SarvamVoice()
        self._sounds = Sounds(self._synthesis)
        self._turns = Turns(limits.requests_at_once)
        # The road of letters into other languages. It stands here because it shares this line of requests, and there is one of it: it counts its own seconds.
        self.letters = LetterRoad(client, self._turns, self._spending, night)
        self.shelf = way and Asking(client, way, self._turns, self._spending, limits.typed_in_turn, here={code: can_be_read(night, code) for code in night.ready()})  # it too shares the line, and nothing else of this
        self.clubs = way and ClubsAsked(client, way, self._turns, self._spending, limits.typed_in_turn)
        self.guard = Guard(client, self._turns, self._spending)  # so does this
        self._under_way = {}  # {the number of its press: _Question}
        self._judges, self._tasks = set(), set()
        self._nobody_types = asyncio.Event()  # no question in writing is under way
        self._nobody_types.set()
        self._again = Again(self._db, self._judged, self._nobody_types)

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

    def a_visit_is_left(self, open_ones):
        """Whether the rupees of one more visit to the open evening are left: `worker/spending.py`."""
        return self._spending.a_visit_is_left(open_ones)

    def take(self, person, ask, text, whose, tell):
        """Take a question and return at once, when it stands in `questions`. `ask`: the number of its row in `asks`, which the server has
        written. `tell(message)` is called once, later, with the `written` of `MESSAGES.md` but for `q`, which the server adds from its own row,
        never before this has returned.
        The same `ask` again asks and pays for nothing new: its answer is told, or will be. Raises nothing for what goes wrong at Sarvam."""
        under_way = self._under_way.get(ask)
        if under_way and under_way.person == person:
            under_way.tell.append(tell)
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
        self._nobody_types.clear()
        task.add_done_callback(self._ended)

    async def _think(self, turn, notebook, press, number, text):
        whose = self._under_way[press.number].whose
        judge = self._judge(turn, notebook, lambda: whose)
        told = await self._answer(turn, judge, notebook, press, number, text)
        turn.end()
        for tell in self._under_way.pop(press.number).tell:
            _tell(tell, told)
        await judge.at_rest()
        self._judges.discard(judge)

    def _judge(self, turn, notebook, whose):
        purse = self._spending.purse(whose, typed=True, alone=notebook.reads_alone())
        judge = Judge(turn.client(self._client), purse, self._night, notebook, self._limits.only_the_book())
        self._judges.add(judge)
        return judge

    def _ended(self, task):
        self._tasks.discard(task)
        if not self._tasks:
            self._nobody_types.set()

    async def _answer(self, turn, judge, notebook, press, number, text):
        try:
            await turn.comes(WAITS_FOR_ITS_TURN)
            return await answer_in_writing(judge, self._night, notebook, press, number, text)
        except OutOfMoney:
            return OVER
        except Exception as problem:  # its text may hold her words, so only its kind is logged
            log.warning("question %s has no answer: %s", number, type(problem).__name__)
        return without_an_answer(self._night, notebook, press, number)

    def ask_again(self, person, questions, told):
        """For their cards: ask these questions of theirs, which were answered aloud, once more in writing. Returns at once; `told()` is called
        whenever one has been asked. They wait behind every question in writing, and one that was asked again before is not asked."""
        self._again.ask(person, questions, told)

    @asynccontextmanager
    async def _judged(self, notebook):
        """A judge whose turn has come, for a question that is asked again."""
        turn = self._turns.next()
        judge = self._judge(turn, notebook, notebook.whose)
        try:
            await turn.comes(WAITS_FOR_ITS_TURN)
            yield judge
        finally:
            turn.end()
            await judge.at_rest()
            self._judges.discard(judge)

    def over(self, whose):
        """What is used up for them today: None, "talk" or "all". Cheap enough to be asked for each message to a page."""
        return self._spending.over(whose)

    async def sound(self, word):
        """The sound at `/said/<word>` as (content type, an async iterator of bytes that begins as soon as there is sound), or None for a word
        that stands under no answer. One side of a card of what somebody asked is `<word of the card>/front` or `/back`. Raises
        `worker.voice.VoiceFailed`, or `worker.asking.OutOfMoney`."""
        card, _, side = word.partition("/")
        found = read_aloud(self._db, self._night, card, side, self._limits.only_the_book()) if side else answer_at(self._db, word)
        if found is None:
            return None
        person, text, language = found
        theirs = Notebook(self._db, person)
        purse = self._spending.purse(theirs.whose, typed=False, alone=theirs.reads_alone())
        return await self._sounds.sound(word, text, language, purse)

    async def close(self):
        """End what is under way: whoever asked is told nothing more, and asks again."""
        tasks = list(self._tasks)
        for task in tasks:
            task.cancel()
        shelf = [self.shelf.close(), self.clubs.close()] if self.shelf else []
        voice = [self._synthesis.close()] if isinstance(self._synthesis, SarvamVoice) else []
        judges = [judge.close() for judge in self._judges]
        await asyncio.gather(*tasks, *judges, self._again.close(), self._sounds.close(), self.guard.close(), *shelf, *voice, return_exceptions=True)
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
    key = env[KEY_NAME].strip()
    return WrittenAnswers(
        db_path=db_path, night=night, client=AsyncSarvamAI(api_subscription_key=key), purse=Purse(LEDGER, limit=limit), limits=limits,
        clock=clock, synthesize=SarvamVoice(key=key), way=Vectors(key),
    )
