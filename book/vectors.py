"""The books of the shelf as numbers, so that a request in free words finds those that lie near it.

    python -m book.vectors                       (sends nothing: shows the count and the cost)
    python -m book.vectors --yes --limit 40      (sends, and costs)

Each row is put into words once, in English, and Sarvam's embeddinggemma-2 gives its vector, which is kept in `shelf_vectors.json` with a mark of the words that it was made
of. When a row changes its mark is another one, and the old vector is not used any more: run this again.
"""

import argparse
import asyncio
import hashlib
import json
import os
import sys
import time
from pathlib import Path

import httpx

from book.ledger import DATA, Ledger, add_limit_argument
from book.prices import rupees, vectors_cost
from book.sarvam import KEY_NAME, NUMBERS, PATIENT, VECTOR_MODEL, Plain, ask, client_from_environment, run_plainly, tell, vectors_of
from book.shelf import load_shelf

VECTORS = Path(__file__).parent / "shelf_vectors.json"
A_BOOK, A_REQUEST = "title: none | text: ", "task: search result | query: "  # Sarvam's page: without them it finds worse
PATIENCE = 20.0  # seconds for one request
PLACES = 6  # after the point: as many as tell two books apart


class Vectors:
    """The way to the model for whoever has the key. It keeps its line to Sarvam open between two requests, which saves a request a tenth of a second."""

    def __init__(self, key, transport=None):
        self._key, self._client = key, httpx.AsyncClient(timeout=PATIENCE, transport=transport)

    async def of(self, texts):
        """([the vector of each], the tokens they were)."""
        return await vectors_of(self._client, self._key, texts)

    async def close(self):
        await self._client.aclose()


def words_of(book):
    """All that a request may find a book by, in English."""
    also = f" Also called {', '.join(book.also)}." if book.also else ""
    return f"{A_BOOK}{book.name['en']}.{also} By {book.writer['en']}. Written in {book.tongue['en']}. {book.says['en']} {book.moods}."


def _mark_of(words):
    return hashlib.sha256(f"{VECTOR_MODEL}\n{words}".encode()).hexdigest()[:16]


def load_vectors(shelf, path=VECTORS):
    """{the id of a book: its vector}, of every book of the shelf; `Plain` when one is missing or was made of other words than its row has now."""
    try:
        kept = json.loads(Path(path).read_text(encoding="utf-8"))
    except FileNotFoundError:
        kept = {}
    for book in shelf.books:
        if kept.get(book.id, {}).get("made_of") != _mark_of(words_of(book)):
            raise Plain(f"The shelf has no vector of today's row of {book.id}: run python -m book.vectors.")
    return {book.id: kept[book.id]["vector"] for book in shelf.books}


def nearest(vector, vectors, most=None):
    """The ids of the books that lie nearest, the nearest first. Every vector has the length 1, so what two have in common is the sum of their products."""
    in_common = {one: sum(a * b for a, b in zip(vector, theirs, strict=True)) for one, theirs in vectors.items()}
    return sorted(in_common, key=lambda one: -in_common[one])[:most]


def _write(path, shelf, vectors):
    """A book a line, so that a change of one is a change of one line."""
    rows = [f'"{book.id}": ' + json.dumps({"made_of": _mark_of(words_of(book)), "vector": [round(number, PLACES) for number in vector]}) for book, vector in zip(shelf.books, vectors)]
    Path(path).write_text("{\n" + ",\n".join(rows) + "\n}\n", encoding="utf-8")


def _make(args, env, data, path, transport, sleep):
    shelf = load_shelf()
    texts = [words_of(book) for book in shelf.books]
    most = vectors_cost(sum(len(text.encode("utf-8")) for text in texts))  # one token for every byte: more than it can be
    tell(f"{len(texts)} books of the shelf in {NUMBERS} numbers each, by {VECTOR_MODEL}: at most {rupees(most)}.")
    if not args.yes:
        tell("Nothing was sent. Add --yes to send it.")
        return
    client_from_environment(env)  # refuses in a plain sentence when there is no key
    ledger = Ledger(data / "ledger.jsonl", args.limit)

    async def send():
        way = Vectors(env[KEY_NAME].strip(), transport)
        try:
            return await way.of(texts)
        finally:
            await way.close()

    with ledger.hold("vectors", VECTOR_MODEL, most) as entry:
        vectors, tokens = ask(lambda: asyncio.run(send()), sleep, waits=PATIENT)
        entry.settle(f"{tokens} tokens", vectors_cost(tokens))
    _write(path, shelf, vectors)
    tell(f"{len(vectors)} vectors are kept in {Path(path).name}: {tokens} tokens, {rupees(vectors_cost(tokens))}; the ledger holds Rs {ledger.spent():.2f}.")


def main(argv=None, env=None, data=DATA, path=VECTORS, transport=None, sleep=time.sleep):
    parser = argparse.ArgumentParser(prog="python -m book.vectors", description="Turn each book of the shelf into numbers, once.")
    add_limit_argument(parser)
    args = parser.parse_args(argv)
    env = os.environ if env is None else env
    return run_plainly(lambda: _make(args, env, Path(data), path, transport, sleep))


if __name__ == "__main__":
    sys.exit(main())
