"""Stands in for the model that the guard asks, no kinder than the real one: it gives four numbers for the four questions and nothing else, may be late, break, or leave one out. And for the whole
guard, where a test is about what the server does with each of its four answers."""

import asyncio
from types import SimpleNamespace

from tests.worker_stand_ins import Sarvam
from worker.guard import PASSES, QUESTIONS


def saw(tokens=600, **sure):
    """What the checking model gives back. `sure`: {the name of a question: how surely the answer is yes}; 0.05 where nothing is said."""
    assert set(sure) <= set(QUESTIONS)
    return SimpleNamespace(answers={name: SimpleNamespace(noul=sure.get(name, 0.05)) for name in QUESTIONS}, usage=SimpleNamespace(input_tokens=tokens))


class Prism(Sarvam):
    """`checks`: what comes back, in order, as in `Sarvam`; after them everything passes."""

    async def _check(self, **request):
        self.asked_to_check.append(request)
        return await self._next(self.checks, saw())


class MadeGuard:
    """`looks`: every look that was asked for, as (texts, asker). `answer`: what each gives, but for the texts of `of`: {a text: what comes of it}. `hold()`: from now on none is answered before `let_go()`. `known`: texts of which it knows the answer."""

    def __init__(self, answer=PASSES):
        self.answer, self.of, self.looks, self.known = answer, {}, [], set()
        self._go = asyncio.Event()
        self._go.set()

    def hold(self):
        self._go.clear()

    def let_go(self):
        self._go.set()

    def knows(self, texts):
        return tuple(texts) in self.known

    async def look(self, texts, asker):
        self.looks.append((tuple(texts), asker))
        await self._go.wait()
        return self.of.get(texts[0], self.answer)

    async def close(self):
        pass
