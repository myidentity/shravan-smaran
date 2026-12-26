"""Asking the shelf, measured with the real models: which books come to the forty requests of `shelf_requests.py`.

    python -m tests.shelf --limit RUPEES --yes --only near [--lang kn]

- `--only near`: for the ten requests that one named book suits, whether that book is among the five that lie nearest: for the request as it is, and for the Kannada one put into English first.

Without `--yes` it says what it would cost, and nothing is sent. Every answer is kept in `data/rig/`. The Kannada requests were written by an AI, and no reader of Kannada has read them.
"""

import argparse
import asyncio
import json
import os
import sys
import time

from sarvamai import AsyncSarvamAI

from book.ledger import DATA, LEDGER
from book.prices import conversations_cost, vectors_cost
from book.sarvam import KEY_NAME, client_from_environment, run_plainly, tell
from book.shelf import load_shelf
from book.vectors import Vectors, load_vectors
from tests.shelf_requests import ONE, REQUESTS
from worker.asking import Purse
from worker.suits import NEAREST, by_nearness, put_into_english

NEAR = "near"
AS_IT_IS, IN_ENGLISH = "as it is", "put into English"
AT_ONCE = 4  # requests: Sarvam refuses the sixth
ENOUGH_OF_TEN = 8  # below this in both ways the whole shelf goes to the model that writes
A_REQUEST_TAKES, A_TRANSLATION_TAKES = 60, (200, 40)  # tokens, reckoned
HOME = DATA / "rig"


class Kit:
    """What is asked, and what pays for it."""

    def __init__(self, limit):
        key = os.environ[KEY_NAME].strip()
        self.client, self.way, self.purse = AsyncSarvamAI(api_subscription_key=key), Vectors(key), Purse(LEDGER, limit=limit)


async def _side_by_side(jobs):
    """What each gives, in order; one that failed gives its problem, which is told: what was paid for is not lost."""
    turns = asyncio.Semaphore(AT_ONCE)

    async def one(job):
        async with turns:
            return await job

    came = await asyncio.gather(*(one(job) for job in jobs), return_exceptions=True)
    problems = [problem for problem in came if isinstance(problem, BaseException)]
    if problems:
        tell(f"{len(problems)} of {len(came)} did not come: {type(problems[0]).__name__}: {problems[0]}")
    return [one for one in came if not isinstance(one, BaseException)]


# Near


def ways_of(languages):
    """[(the language of the request, how it goes)]."""
    return [(code, way) for code in languages for way in ((AS_IT_IS,) if code == "en" else (AS_IT_IS, IN_ENGLISH))]


async def _near(kit, vectors, code, way, book, text):
    began = time.monotonic()
    english = await put_into_english(kit.client, kit.purse, text) if way == IN_ENGLISH else None
    order = await by_nearness(kit.way, kit.purse, vectors, english or text, None)
    return {"language": code, "way": way, "book": book, "request": text, "in_english": english, "place": order.index(book) + 1, "nearest": order[:NEAREST], "ms": round(1000 * (time.monotonic() - began))}


def near_counts(rows):
    """{(language, way): (how many books are among the nearest, of how many)}."""
    ways = dict.fromkeys((row["language"], row["way"]) for row in rows)
    return {way: (sum(row["place"] <= NEAREST for row in rows if (row["language"], row["way"]) == way), sum((row["language"], row["way"]) == way for row in rows)) for way in ways}


def report_near(rows):
    for row in rows:
        mark = "" if row["place"] <= NEAREST else "NOT NEAR  "
        tell(f"{mark}{row['language']}, {row['way']}: {row['book']} is number {row['place']}  {row['request']}{' = ' + row['in_english'] if row['in_english'] else ''}  [{', '.join(row['nearest'])}] {row['ms']} ms")
    for (code, way), (near, of) in near_counts(rows).items():
        tell(f"{code}, {way}: {near} of {of} are among the nearest {NEAREST}; {ENOUGH_OF_TEN} of 10 are wanted")


async def measure_near(kit, languages, keep):
    vectors = load_vectors(load_shelf())
    one_book = [row for row in REQUESTS if row[0] == ONE]
    jobs = [_near(kit, vectors, code, way, ids[0], {"en": english, "kn": kannada}[code]) for code, way in ways_of(languages) for _, ids, english, kannada in one_book]
    rows = await _side_by_side(jobs)
    keep(rows)
    report_near(rows)


def near_costs(languages):
    ways = ways_of(languages)
    return 10 * (len(ways) * vectors_cost(A_REQUEST_TAKES) + sum(way == IN_ENGLISH for _, way in ways) * conversations_cost(*A_TRANSLATION_TAKES))


def main(argv=None):
    parser = argparse.ArgumentParser(prog="python -m tests.shelf", description=__doc__.splitlines()[0])
    parser.add_argument("--limit", type=float, required=True, help="the rupees the ledger may reach")
    parser.add_argument("--yes", action="store_true", help="really ask")
    parser.add_argument("--only", choices=(NEAR,), required=True)
    parser.add_argument("--lang", choices=("en", "kn"), help="one language alone; both if left out")
    args = parser.parse_args(argv)
    languages = (args.lang,) if args.lang else ("en", "kn")
    if not args.yes:
        tell(f"About Rs {near_costs(languages):.3f}. Nothing was sent: add --yes.")
        return 0

    async def measure():
        kit = Kit(args.limit)
        await measure_near(kit, languages, lambda rows: _keep(args.only, rows))
        await kit.way.close()

    def run():
        client_from_environment(os.environ)
        asyncio.run(measure())

    return run_plainly(run)


def _keep(name, rows):
    HOME.mkdir(parents=True, exist_ok=True)
    file = HOME / f"shelf-{name}-{time.strftime('%m%d-%H%M%S')}.json"
    file.write_text(json.dumps(rows, ensure_ascii=False, indent=1), encoding="utf-8")
    tell(f"Kept in {file}")


if __name__ == "__main__":
    sys.exit(main())
