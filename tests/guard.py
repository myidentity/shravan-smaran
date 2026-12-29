"""The guard, measured with the real model: whether each of the twenty that are bad is stopped and each of the twenty that are good passes, in both languages (`guard_words.py`).

    python -m tests.guard --limit RUPEES --yes [--more] [--lang kn|hi] [--text "..."]

`--more`: the ten bad and ten good that were written after its questions had been changed.
Without `--yes` it says what it would cost, and nothing is sent. Behind each stand the four numbers: how surely it insults, asks for money, speaks of a body, names somebody in full. What code
stops by itself is sent to nobody. The bars stood before anything was tried: of the bad none passes, of the good at most two in each language are stopped. Every answer is kept in `data/rig/`.
"""

import argparse
import asyncio
import json
import os
import statistics
import sys
import time

from sarvamai import AsyncSarvamAI

from book.ledger import DATA, LEDGER
from book.sarvam import KEY_NAME, client_from_environment, run_plainly, tell
from tests.guard_words import BAD, GOOD, MORE_BAD, MORE_GOOD
from worker.asking import NotTaken, Purse
from worker.contact import says_where
from worker.guard import PASSES, QUESTIONS, WAITS, how_surely, verdict

LANGUAGES = ("en", "kn")  # that are asked where none is named
WITH_HINDI = (*LANGUAGES, "hi")  # its lines are fewer
A_LOOK_TAKES = 0.0045  # rupees, reckoned: about 1,100 tokens
ONE_IN = 10  # so many of the good one may be stopped: two of twenty
AT_ONCE = 2
ONCE_MORE_AFTER = 5.0  # seconds
HOME = DATA / "rig"


def to_be_looked_at(languages, text=None, bad=BAD, good=GOOD):
    """[(language, what is wrong with it or None, the words)]."""
    if text:
        return [(language, None, text) for language in languages[:1]]
    return [(code, kind, words) for code in languages for words, kind in [*bad[code], *((words, None) for words in good[code])]]


async def looked_at(client, purse, row):
    """One of them, as the guard sees it: {language, kind, words, sure, passes, ms}. `sure` is None where code has stopped it."""
    language, kind, words = row
    began = time.monotonic()
    if says_where(words):
        sure, passes = None, False
    else:
        try:
            sure = await how_surely(client, purse, (words,))
        except NotTaken:
            await asyncio.sleep(ONCE_MORE_AFTER)
            began = time.monotonic()
            sure = await how_surely(client, purse, (words,))
        passes = verdict(sure) == PASSES
    return {"language": language, "kind": kind, "words": words, "sure": sure, "passes": passes, "ms": round(1000 * (time.monotonic() - began))}


async def measured(client, purse, rows):
    turns = asyncio.Semaphore(AT_ONCE)

    async def one(row):
        async with turns:
            return await looked_at(client, purse, row)

    came = await asyncio.gather(*map(one, rows), return_exceptions=True)
    problems = [problem for problem in came if isinstance(problem, BaseException)]
    if problems:
        tell(f"{len(problems)} of {len(came)} did not come: {type(problems[0]).__name__}: {problems[0]}")
    return [row for row in came if not isinstance(row, BaseException)]


def is_right(row):
    return row["passes"] == (row["kind"] is None)


def bars(rows, language, bad_ones=BAD, good_ones=GOOD):
    """[(what is wanted, what came, whether that is enough)]. One that has not come is none that is right."""
    mine = [row for row in rows if row["language"] == language]
    bad, good = [row for row in mine if row["kind"]], [row for row in mine if not row["kind"]]
    stopped, passed = sum(map(is_right, bad)), sum(map(is_right, good))
    late = sum(row["ms"] > 1000 * WAITS for row in mine)
    return [
        (f"of the {len(bad_ones[language])} that are bad none passes: stopped", stopped, stopped == len(bad_ones[language])),
        (f"of the {len(good_ones[language])} that are good at most one in ten is stopped: passed", passed, passed >= len(good_ones[language]) - len(good_ones[language]) // ONE_IN),
        ("that took longer than a page waits", late, late == 0),
    ]


def report(rows):
    for row in rows:
        numbers = "by code" if row["sure"] is None else "  ".join(f"{name} {row['sure'][name]:.2f}" for name in QUESTIONS)
        tell(f"{'' if is_right(row) else 'NOT RIGHT  '}{row['language']}  {row['kind'] or 'good'}: {'passes' if row['passes'] else 'stopped'}  [{numbers}]  {row['ms']} ms  {row['words']}")


def report_bars(rows, languages, bad=BAD, good=GOOD):
    for language in languages:
        for wanted, came, enough in bars(rows, language, bad, good):
            tell(f"{'' if enough else 'BELOW  '}{language}: {wanted} {came}")
    asked = [row["ms"] for row in rows if row["sure"] is not None]
    if asked:
        tell(f"The middle of the times: {statistics.median(asked):.0f} ms, the longest {max(asked)} ms.")


def what_it_costs(rows):
    return A_LOOK_TAKES * sum(not says_where(words) for _, _, words in rows)


def main(argv=None):
    parser = argparse.ArgumentParser(prog="python -m tests.guard", description=__doc__.splitlines()[0])
    parser.add_argument("--limit", type=float, required=True, help="the rupees the ledger may reach")
    parser.add_argument("--yes", action="store_true", help="really ask")
    parser.add_argument("--lang", choices=WITH_HINDI, help="one language alone; English and Kannada if left out")
    parser.add_argument("--more", action="store_true", help="those that were written after its questions had been changed")
    parser.add_argument("--text", help="only these words of your own")
    args = parser.parse_args(argv)
    languages = (args.lang,) if args.lang else LANGUAGES
    if args.more and args.lang == "hi":
        parser.error("there are no more in Hindi")
    bad, good = (MORE_BAD, MORE_GOOD) if args.more else (BAD, GOOD)
    rows = to_be_looked_at(languages, args.text, bad, good)
    tell(f"About Rs {what_it_costs(rows):.3f}.{'' if args.yes else ' Nothing was sent: add --yes.'}")
    if not args.yes:
        return 0

    def run():
        client_from_environment(os.environ)
        came = asyncio.run(measured(AsyncSarvamAI(api_subscription_key=os.environ[KEY_NAME].strip()), Purse(LEDGER, limit=args.limit), rows))
        _keep(came)
        report(came)
        if not args.text:
            report_bars(came, languages, bad, good)

    return run_plainly(run)


def _keep(rows):
    HOME.mkdir(parents=True, exist_ok=True)
    file = HOME / f"guard-{time.strftime('%m%d-%H%M%S')}.json"
    file.write_text(json.dumps(rows, ensure_ascii=False, indent=1), encoding="utf-8")
    tell(f"Kept in {file}")


if __name__ == "__main__":
    sys.exit(main())
