"""Stand-ins for the worker's tests: a made-up clock, a store with people in it, Sarvam's two models. Nothing is paid."""

import asyncio
from types import SimpleNamespace

from book.ledger import Ledger
from server.db import new_number, open_db
from tests.stand_in import refused, written
from worker.asking import Purse
from worker.notebook import Notebook

ANNA, BINA, CHITRA = 1, 2, 3  # three people of one club
CLUB, LINK = 7, "link"


class MadeUpTime(asyncio.SelectorEventLoop):
    """An event loop whose clock jumps to the next thing that is due, so that a minute passes at once."""

    def __init__(self):
        super().__init__()
        self._made_up = 1000.0

    def time(self):
        return self._made_up

    def _run_once(self):
        due = [timer.when() for timer in self._scheduled if not timer.cancelled()]
        if not self._ready and due:
            self._made_up = max(self._made_up, min(due))
        super()._run_once()


def play(walk):
    """Run one walk to its end by the made-up clock."""
    loop = MadeUpTime()
    try:
        return loop.run_until_complete(asyncio.wait_for(walk, 100_000))
    finally:
        loop.run_until_complete(_end_the_rest())
        loop.close()


async def _end_the_rest():
    left = asyncio.all_tasks() - {asyncio.current_task()}
    for task in left:
        task.cancel()
    await asyncio.gather(*left, return_exceptions=True)


def now():
    return asyncio.get_running_loop().time()


def club_in(folder):
    """The store with one club, three people and no question yet."""
    db = open_db(folder / "club.db")
    db.execute("INSERT INTO clubs (id, link, name, inviter_key_hash, made_at) VALUES (?, ?, 'Club', 'hash', 0)", (CLUB, LINK))
    for person, language in ((ANNA, "en"), (BINA, "kn"), (CHITRA, "en")):
        db.execute(
            "INSERT INTO people (id, club, language, colour, line, furthest, in_book, stop, place) VALUES (?, ?, ?, ?, 7, 7, 1, 1, 'asking')",
            (person, CLUB, language, person),
        )
    return db


def press(db, person, line=7, stop=1, language=None, way="ear", typed=None):
    """One press on "Ask a question", as the server writes it; gives back its number."""
    language = language or db.execute("SELECT language FROM people WHERE id = ?", (person,)).fetchone()[0]
    number = new_number()
    row = "INSERT INTO asks (number, person, stop, line, language, pressed_at, way, typed) VALUES (?, ?, ?, ?, ?, 0, ?, ?)"
    db.execute(row, (number, person, stop, line, language, way, typed))
    return number


def purse_in(folder, limit=100.0):
    return Purse(folder / "ledger.jsonl", limit=limit)


def spend_everything(folder):
    """A ledger whose limit is what is spent already."""
    with Ledger(folder / "ledger.jsonl", limit=100).hold("test", "something", 5.0) as entry:
        entry.settle("something", 5.0)
    return purse_in(folder, limit=5.0)


def notebook_of(db, person):
    return Notebook(db, person)


def looks(later=0.05, told=0.9, about="story", sure=0.9, itself=0.05):
    """What the check gives back. `itself`: how surely the question is about the book itself."""
    others = [name for name in ("story", "world", "view", "friends") if name != about]
    probabilities = {about: sure} | {name: (1 - sure) / len(others) for name in others}
    kinds = SimpleNamespace(probabilities=probabilities)
    return _decided(later=SimpleNamespace(noul=later), told=SimpleNamespace(noul=told), about=kinds, itself=SimpleNamespace(noul=itself))


def proof(tells=0.9, adds=0.1, gives=0.9):
    return _decided(tells=SimpleNamespace(noul=tells), adds=SimpleNamespace(noul=adds), gives=SimpleNamespace(noul=gives))


def same(noul=0.9):
    """What comes back when it is asked whether an answer says the same in two languages."""
    return _decided(same=SimpleNamespace(noul=noul))


def stands_on(lines, none=0.1):
    """What comes back when it is asked which line an answer rests on. `lines`: {number, or a name as it is: likelihood}."""
    numbers = {name if isinstance(name, str) else f"{name:03}": sure for name, sure in lines.items()}
    return _decided(line=SimpleNamespace(probabilities=numbers | {"none": none}))


def _decided(**answers):
    return SimpleNamespace(answers=answers, usage=SimpleNamespace(input_tokens=1000))


NO_LINE_ANSWERS_IT = stands_on({5: 0.05}, none=0.9)  # what comes back, if a test says nothing else, when it is asked which line answers the question itself
AT_ONCE = 5  # requests; Sarvam refuses the sixth


class Sarvam:
    """Stands in for Sarvam's client. Each list holds what comes back, in order: a value, an error, or (seconds, either). Like
    the real one it refuses a request that comes while five are under way."""

    def __init__(self, checks=(), writings=()):
        self.checks, self.writings = list(checks), list(writings)
        self.under_way = self.most_at_once = self.too_many = 0
        self.asked_to_check, self.asked_to_write = [], []
        self.decisions = SimpleNamespace(create=self._check)
        self.chat = SimpleNamespace(completions=self._write)

    async def _check(self, **request):
        self.asked_to_check.append(request)
        usual = {"tells": proof(), "same": same(), "line": NO_LINE_ANSWERS_IT if "answers this" in repr(request["questions"].get("line")) else stands_on({5: 0.9})}
        return await self._next(self.checks, next((usual[name] for name in request["questions"] if name in usual), looks()))

    async def _write(self, **request):
        self.asked_to_write.append(request)
        return await self._next(self.writings, written("He hid it under the mat."))

    async def _next(self, answers, usual):
        if self.under_way == AT_ONCE:
            self.too_many += 1
            raise refused(429)
        self.under_way += 1
        self.most_at_once = max(self.most_at_once, self.under_way)
        try:
            answer = answers.pop(0) if answers else usual
            seconds, answer = answer if isinstance(answer, tuple) else (0.1, answer)
            await asyncio.sleep(seconds)
        finally:
            self.under_way -= 1
        if isinstance(answer, Exception):
            raise answer
        return answer

    @property
    def everything_asked(self):
        return repr(self.asked_to_check) + repr(self.asked_to_write)


FRAME_SECONDS = 0.05
A_WORD = 0.4  # seconds that one made-up spoken word takes


class Frame:
    def __init__(self, word, duration=FRAME_SECONDS):
        self.word, self.duration = word, duration


class Synthesis:
    """Stands in for Sarvam's voice: each word is eight frames, made much quicker than they play."""

    def __init__(self, first_after=0.17, fails=False, breaks_after=None):
        self.first_after, self.fails, self.breaks_after = first_after, fails, breaks_after
        self.asked = []

    async def __call__(self, text, language):
        self.asked.append((text, language))
        await asyncio.sleep(self.first_after)
        if self.fails:
            raise ConnectionError(text)
        for number, word in enumerate(text.split()):
            if number == self.breaks_after:
                raise ConnectionError(text)
            for _ in range(round(A_WORD / FRAME_SECONDS)):
                yield Frame(word)
            await asyncio.sleep(0.01)


class Loudspeaker:
    """Stands in for the room's sound: plays a frame in its own time, one second ahead at the most."""

    def __init__(self):
        self.played = []  # (when it was heard, word)
        self._ahead = 0.0

    async def play(self, frame):
        starts = max(self._ahead, now())
        self._ahead = starts + frame.duration
        self.played.append((starts, frame.word))
        await asyncio.sleep(max(0.0, self._ahead - now() - 1.0))

    async def played_out(self):
        await asyncio.sleep(max(0.0, self._ahead - now()))

    def clear(self):
        self.played = [(at, word) for at, word in self.played if at < now()]
        self._ahead = now()

    @property
    def text(self):
        """The words that were heard, each once for a run of its frames."""
        words = []
        for at, word in self.played:
            if not words or words[-1] != word:
                words.append(word)
        return " ".join(words)
