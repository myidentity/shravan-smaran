"""Asking the shelf, measured with the real models: which books come to the requests of `shelf_requests.py`, twenty-one in English, as many in Kannada and ten in Hindi, and what stands under them.

    python -m tests.shelf --limit RUPEES --yes --only near|one|whole [--lang kn|hi]
    python -m tests.shelf --limit RUPEES --yes --only heard --lang en RECORDING ...
    python -m tests.shelf --limit RUPEES --yes --clubs [--lang kn]

- `--only near`: for the ten requests that one named book suits, whether that book is among the five that lie nearest: for the request as it is, and for one in another language put into English first.
- `--only one`: one asking, with what each of its requests cost and how long it took. `--text "..."` asks something of your own.
- `--only whole`: all of them, and beside what came the bars that were set before any was tried. Hindi has none: its ten are asked once, and what came is counted.
- `--only heard`: recordings (`.webm`, `.m4a`, `.ogg`), and the words that come of each.
- `--clubs`: the shelf of clubs in its place (`shelf_of_clubs.py`): ten requests a language, and its own bars.

Without `--yes` it says what it would cost, and nothing is sent. Every answer is kept in `data/rig/`. **Code cannot see whether a sentence is true or tells an end: read them.** The Kannada
requests were written by an AI, and no reader of Kannada has read them.
"""

import argparse
import asyncio
import json
import os
import statistics
import sys
import time
from contextlib import contextmanager
from functools import partial
from pathlib import Path

from sarvamai import AsyncSarvamAI

from book.books import BOOKS
from book.ledger import DATA, LEDGER
from book.prices import conversations_cost, hearing_cost, vectors_cost
from book.sarvam import KEY_NAME, Plain, client_from_environment, run_plainly, tell
from book.shelf import load_shelf
from book.vectors import Vectors, load_vectors
from tests.shelf_of_clubs import measure_clubs
from tests.shelf_of_clubs import what_it_costs as what_the_clubs_cost
from tests.shelf_requests import NOTHING, ONE, SOME, requests_in
from worker.asking import NotTaken, Purse
from worker.shelf import example_first, nearest_here
from worker.shelf_ear import KINDS, LONGEST_SPOKEN, written_down
from worker.suits import NEAREST, Kit, by_nearness, find, put_into_english

NEAR, WHOLE, HEARD, CLUBS = "near", "whole", "heard", "clubs"
AS_IT_IS, IN_ENGLISH = "as it is", "put into English"
AT_ONCE = 2  # askings, each with one request under way. With four at once Sarvam refused four of forty, twice each
ONCE_MORE_AFTER = 5.0  # seconds: one that Sarvam did not take is asked anew, so that all come; only the second time is counted
A_REQUEST_TAKES, A_TRANSLATION_TAKES = 60, (200, 40)  # tokens, reckoned
AN_ASKING_TAKES = {"en": 0.010, "kn": 0.015, "hi": 0.015}  # rupees, measured; for Hindi taken to be as for Kannada
HOME = DATA / "rig"
LANGUAGES = ("en", "kn", "hi")
WITH_BARS = ("en", "kn")  # and these are asked where no language is named
EXAMPLES = 3  # the first requests are those that stand under the field

# The bars, set before any request was tried.
OF_TEN = {"en": 8, "kn": 7}  # so many of the ten bring their book
OF_SIX = 4  # so many of the six show two of the books named beforehand
LONGEST_MS = 3000  # the middle of the times


class Watched:
    """A purse that notes each request: which model, what it cost, how long it took."""

    def __init__(self, purse):
        self._purse, self.steps = purse, []

    @contextmanager
    def take(self, product, most):
        began, entry = time.monotonic(), None
        try:
            with self._purse.take(product, most) as entry:
                yield entry
        finally:
            amount, rupees = (entry and entry.settled) or ("no answer", most)
            self.steps.append({"product": product, "amount": amount, "rupees": round(rupees, 5), "ms": _since(began)})


def _since(began):
    return round(1000 * (time.monotonic() - began))


def the_kit(limit):
    key = os.environ[KEY_NAME].strip()
    return Kit(AsyncSarvamAI(api_subscription_key=key), Vectors(key), Purse(LEDGER, limit=limit))


async def _side_by_side(jobs):
    """What each gives when it is called, in order; one that failed gives its problem, which is told: what was paid for is not lost."""
    turns = asyncio.Semaphore(AT_ONCE)

    async def one(job):
        async with turns:
            try:
                return await job()
            except NotTaken:
                await asyncio.sleep(ONCE_MORE_AFTER)
                return await job()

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
    order = await by_nearness(kit.way, kit.purse, vectors, english or text)
    return {"language": code, "way": way, "book": book, "request": text, "in_english": english, "place": order.index(book) + 1, "nearest": order[:NEAREST], "ms": _since(began)}


def near_counts(rows):
    """{(language, way): (how many books are among the nearest, of how many)}."""
    ways = dict.fromkeys((row["language"], row["way"]) for row in rows)
    return {way: (sum(row["place"] <= NEAREST for row in rows if (row["language"], row["way"]) == way), sum((row["language"], row["way"]) == way for row in rows)) for way in ways}


def report_near(rows):
    for row in rows:
        mark = "" if row["place"] <= NEAREST else "NOT NEAR  "
        tell(f"{mark}{row['language']}, {row['way']}: {row['book']} is number {row['place']}  {row['request']}{' = ' + row['in_english'] if row['in_english'] else ''}  [{', '.join(row['nearest'])}] {row['ms']} ms")
    for (code, way), (near, of) in near_counts(rows).items():
        tell(f"{code}, {way}: {near} of {of} are among the nearest {NEAREST}")


async def measure_near(kit, languages, keep):
    vectors = load_vectors(load_shelf())
    jobs = [partial(_near, kit, vectors, code, way, ids[0], text) for code, way in ways_of(languages) for kind, ids, text in requests_in(code) if kind == ONE]
    rows = await _side_by_side(jobs)
    keep(rows)
    report_near(rows)


def near_costs(languages):
    ways = ways_of(languages)
    return 10 * (len(ways) * vectors_cost(A_REQUEST_TAKES) + sum(way == IN_ENGLISH for _, way in ways) * conversations_cost(*A_TRANSLATION_TAKES))


# One, and all of them


async def _asked(kit, shelf, vectors, language, text, kind=None, suits=(), place=None):
    """One asking as the app does it where every book of the table can be read. `place`: which request it is; one of the first three stands under the field."""
    watched, began = Watched(kit.purse), time.monotonic()
    found, order = await find(kit._replace(purse=watched), shelf, vectors, text, language)
    came = example_first(found, shelf, BOOKS, text, language)
    return {
        "language": language, "request": text, "kind": kind, "suits": list(suits), "example": place is not None and place < EXAMPLES,
        "books": [book.id for book in came], "sentences": [book.why for book in came], "thrown_out": {book.id: book.wrote for book in came if book.wrote is not None},
        "model_first": [book.id for book in found[:1]], "near": nearest_here(came, order, BOOKS),
        "ms": _since(began), "rupees": round(sum(step["rupees"] for step in watched.steps), 5), "steps": watched.steps,
    }  # fmt: skip


def is_right(row):
    """Whether it brought what was named beforehand: its book; two of its books; none."""
    if row["kind"] == NOTHING:
        return not row["books"]
    return len(set(row["books"]) & set(row["suits"])) >= (2 if row["kind"] == SOME else 1)


def bars(rows, language):
    """[(what is wanted, what came, whether that is enough)] for one language."""
    mine = [row for row in rows if row["language"] == language]
    of = {kind: [row for row in mine if row["kind"] == kind] for kind in (ONE, SOME, NOTHING)}
    right = {kind: sum(map(is_right, there)) for kind, there in of.items()}
    first = [row["books"][:1] == row["suits"] for row in mine if row["example"]]
    middle = statistics.median(row["ms"] for row in mine) if mine else 0
    return [
        (f"the one book comes, {OF_TEN[language]} of {len(of[ONE])}", right[ONE], right[ONE] >= OF_TEN[language]),
        (f"each of the {EXAMPLES} examples brings its book first", sum(first), sum(first) == EXAMPLES),
        (f"two of the named books come, {OF_SIX} of {len(of[SOME])}", right[SOME], right[SOME] >= OF_SIX),
        (f"where nothing suits nothing comes, {len(of[NOTHING])} of 4", right[NOTHING], right[NOTHING] == 4),
        (f"the middle of the times, {LONGEST_MS} ms at most", middle, 0 < middle <= LONGEST_MS),
    ]


def report_asked(rows):
    for row in rows:
        mark = "" if row["kind"] is None or is_right(row) else "NOT RIGHT  "
        tell(f"\n{mark}{row['language']}  {row['request']}  {row['ms']} ms, Rs {row['rupees']:.4f}" + (f"  named: {', '.join(row['suits']) or 'nothing'}" if row["kind"] else ""))
        for book, sentence in zip(row["books"], row["sentences"]):
            tell(f"  {book}: {sentence}" + (f"  (the row's own; thrown out: {row['thrown_out'][book]!r})" if book in row["thrown_out"] else ""))
        if row["near"]:
            tell(f"  none of them can be read here; the nearest that can: {row['near']}")
        if row["example"] and row["model_first"] != row["books"][:1]:
            tell(f"  put first by code; the model had first: {', '.join(row['model_first']) or 'nothing'}")
        if not row["books"]:
            tell("  nothing")


def report_steps(rows):
    for row in rows:
        for step in row["steps"]:
            tell(f"  {step['product']}: {step['amount']}, Rs {step['rupees']:.4f}, {step['ms']} ms")


def report_bars(rows, languages):
    for language in languages:
        if language not in WITH_BARS:
            mine = [row for row in rows if row["language"] == language]
            tell(f"{language}: {sum(map(is_right, mine))} of {len(mine)} are right; the middle of the times {statistics.median(row['ms'] for row in mine)} ms")
            continue
        for wanted, came, enough in bars(rows, language):
            tell(f"{'' if enough else 'BELOW  '}{language}: {wanted}: {came}")
    thrown = sum(len(row["thrown_out"]) for row in rows)
    tell(f"{thrown} of {sum(len(row['books']) for row in rows)} sentences were thrown out; in all Rs {sum(row['rupees'] for row in rows):.3f}")


async def measure_one(kit, languages, text, keep):
    shelf = load_shelf()
    vectors = load_vectors(shelf)
    rows = [await _asked(kit, shelf, vectors, language, text or shelf.examples[0]["says"][language]) for language in languages]
    keep(rows)
    for row in rows:
        report_asked([row])
        report_steps([row])


async def measure_whole(kit, languages, keep):
    shelf = load_shelf()
    vectors = load_vectors(shelf)
    jobs = [
        partial(_asked, kit, shelf, vectors, language, text, kind, ids, place)
        for language in languages for place, (kind, ids, text) in enumerate(requests_in(language))
    ]  # fmt: skip
    rows = await _side_by_side(jobs)
    keep(rows)
    report_asked(rows)
    tell()
    report_bars(rows, languages)


# Heard


async def measure_heard(kit, languages, files, keep):
    shelf, rows = load_shelf(), []
    for file in files:
        kind = next((kind for kind, name in KINDS.items() if Path(name).suffix == file.suffix), None)
        if kind is None:
            raise Plain(f"{file.name} is none of the kinds that a phone gives.")
        for language in languages:
            began = time.monotonic()
            try:
                words = await written_down(kit.client.speech_to_text.transcribe, kit.purse, file.read_bytes(), kind, language, shelf)
            except Plain as problem:
                words = f"NOT TAKEN: {problem}"
            rows.append({"file": file.name, "kind": kind, "language": language, "words": words, "ms": _since(began)})
            tell(f"{file.name}, {kind}, {language}: {words!r}  {rows[-1]['ms']} ms")
    keep(rows)


def what_it_costs(only, languages, files=()):
    if only == HEARD:
        return len(files) * len(languages) * hearing_cost(LONGEST_SPOKEN)
    if only == NEAR:
        return near_costs(languages)
    return sum(AN_ASKING_TAKES[language] * (len(requests_in(language)) if only == WHOLE else 1) for language in languages)


def main(argv=None):
    parser = argparse.ArgumentParser(prog="python -m tests.shelf", description=__doc__.splitlines()[0])
    parser.add_argument("--limit", type=float, required=True, help="the rupees the ledger may reach")
    parser.add_argument("--yes", action="store_true", help="really ask")
    what = parser.add_mutually_exclusive_group(required=True)
    what.add_argument("--only", choices=(NEAR, ONE, WHOLE, HEARD))
    what.add_argument("--clubs", action="store_const", const=CLUBS, dest="only", help="the shelf of clubs")
    parser.add_argument("--lang", choices=LANGUAGES, help="one language alone; English and Kannada if left out")
    parser.add_argument("--text", help="with --only one: what is asked, in place of the first example")
    parser.add_argument("files", nargs="*", type=Path, help="with --only heard: the recordings")
    args = parser.parse_args(argv)
    if bool(args.files) != (args.only == HEARD):
        parser.error("--only heard takes recordings, and nothing else does")
    languages = (args.lang,) if args.lang else WITH_BARS
    if not args.yes:
        if args.only == CLUBS:
            tell("About Rs {:.2f}, at the very most Rs {:.2f}. Nothing was sent: add --yes.".format(*what_the_clubs_cost(languages)))
            return 0
        tell(f"About Rs {what_it_costs(args.only, languages, args.files):.3f}. Nothing was sent: add --yes.")
        return 0

    async def measure():
        kit = the_kit(args.limit)
        try:
            await {
                NEAR: lambda keep: measure_near(kit, languages, keep),
                ONE: lambda keep: measure_one(kit, languages, args.text, keep),
                WHOLE: lambda keep: measure_whole(kit, languages, keep),
                HEARD: lambda keep: measure_heard(kit, languages, args.files, keep),
                CLUBS: lambda keep: measure_clubs(kit, languages, _side_by_side, Watched, keep),
            }[args.only](lambda rows: _keep(args.only, rows))
        finally:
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
