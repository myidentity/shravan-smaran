"""Stands in for Sarvam's address that turns texts into numbers, over a made-up wire: like the real one it wants the key, the model and a list, gives 768 numbers of length 1 for each text with
its place, and refuses a request that comes while five are under way. What a text's numbers are, a test can say; nothing is paid."""

import asyncio
import hashlib
import json
import math
from types import SimpleNamespace

import httpx

from book.sarvam import NUMBERS
from book.shelf import load_shelf
from book.vectors import A_BOOK, A_REQUEST, Vectors
from tests.stand_in import written

KEY = "a-made-up-key"
AT_ONCE = 5


def direction(place, beside=None, share=0.0):
    """A vector of length 1 that points one way, or that way and a little (`share`) another."""
    numbers = [0.0] * NUMBERS
    numbers[place] = math.sqrt(1 - share**2)
    if beside is not None:
        numbers[beside] = share
    return numbers


class Wire:
    """`says`: {a part of a text: its vector}; every other text has numbers of its own, which are always the same. `goes_wrong` holds what comes instead of an answer, in order: a status, or an
    error of httpx."""

    def __init__(self, says=None, goes_wrong=(), later=0.0):
        self.says, self.goes_wrong, self.later = says or {}, list(goes_wrong), later
        self.asked = []  # the texts of each request
        self.under_way = 0
        self.transport = httpx.MockTransport(self._answer)

    def way(self):
        return Vectors(KEY, self.transport)

    async def _answer(self, request):
        assert str(request.url) == "https://api.sarvam.ai/v2/embeddings" and request.method == "POST"
        if request.headers.get("api-subscription-key") != KEY:
            return httpx.Response(403, json={"error": {"message": "Invalid API key"}})
        body = json.loads(request.content)
        assert set(body) == {"model", "input"} and body["model"] == "embeddinggemma-2" and body["input"]
        assert all(text.startswith((A_BOOK, A_REQUEST)) for text in body["input"])
        self.asked.append(body["input"])
        if self.under_way == AT_ONCE:
            return httpx.Response(429, json={"error": {"message": "Rate limit exceeded"}})
        self.under_way += 1
        try:
            await asyncio.sleep(self.later)
            if self.goes_wrong:
                wrong = self.goes_wrong.pop(0)
                if isinstance(wrong, Exception):
                    raise wrong
                return httpx.Response(wrong, json={"error": {"message": f"It is wrong: {body['input'][0]}"}})
        finally:
            self.under_way -= 1
        rows = [{"object": "embedding", "index": k, "embedding": self._numbers(text)} for k, text in enumerate(body["input"])]
        tokens = sum(len(text) // 4 for text in body["input"])
        return httpx.Response(200, json={"object": "list", "model": body["model"], "data": rows[::-1], "usage": {"prompt_tokens": tokens, "total_tokens": tokens, "completion_tokens": 0}})

    def _numbers(self, text):
        for part, vector in self.says.items():
            if part in text:
                return vector
        return direction(int(hashlib.sha256(text.encode()).hexdigest(), 16) % NUMBERS)


# What the two models give back


SHELF = load_shelf()
HERE = {book.id: direction(k) for k, book in enumerate(SHELF.books)}  # a vector of its own for each book: `beside` says which lie near a request


def beside(*ids):
    """The vector of a request that lies nearest to these books, in this order; all others lie far from it."""
    numbers = [0.0] * NUMBERS
    for k, one in enumerate(ids):
        numbers[list(HERE).index(one)] = 1.0 - k / 10
    length = math.sqrt(sum(number**2 for number in numbers))
    return [number / length for number in numbers]


def chose(*books):
    """What the model that chooses gives back: [(id, sentence)], as JSON."""
    return written(json.dumps({"books": [{"id": one, "why": why} for one, why in books]}, ensure_ascii=False))


def held(**sure):
    """What the checking model gives back: {id: how surely its sentence says no more than its row, or that the book suits}."""
    return SimpleNamespace(answers={one: SimpleNamespace(noul=noul) for one, noul in sure.items()}, usage=SimpleNamespace(input_tokens=700))
