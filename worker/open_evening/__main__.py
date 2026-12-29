"""What the three say at the open evening, whom the app plays: put into every language, held against the real check of a talk, and said aloud. Once.

    python -m worker.open_evening                               (sends nothing: says what it costs at most)
    python -m worker.open_evening --limit RUPEES --yes          (the words in the other languages, and the check: sends, and costs)
    python -m worker.open_evening --sounds --limit RUPEES --yes (their voices: sends, and costs)
    python -m worker.open_evening --into hi ...                 (any of the three for this one language alone, which nobody can choose yet: nothing of the others is touched)

The English is written by hand into the file beside the book (`book/evening.py`) and read against the lines. The first run puts it into the other languages, on
the road of a card; a turn that has its words is left as it is. Then each turn goes through the check that the talk uses (`worker/discussion/facts.py`), as it will
at a visit, so often that one knows what Svaram makes of it. What came is told here and kept in `data/`; the file says of no turn how it did.
"""

import argparse
import asyncio
import json
import os
import sys
import time
from pathlib import Path

from sarvamai import AsyncSarvamAI

from book.evening import evening_file, turn_sound
from book.languages import LANGUAGES
from book.ledger import DATA, LEDGER
from book.prices import rupees, speech_cost
from book.reading import Night
from book.sarvam import KEY_NAME, client_from_environment, run_plainly, tell
from worker.asking import Purse, limit_of
from worker.open_evening.checking import TIMES, how_often
from worker.open_evening.voices import say_them
from worker.open_evening.words import into_the_others

A_CHECK = 0.06  # rupees that one look at one turn costs, as measured; the ledger counts what it really was
MOST = 5.0  # rupees: the words and the check stop by themselves before they pass them
NOTHING_WAS_SENT = "Nothing was sent. Add --limit RUPEES and --yes to send it."


def client_from(env):
    client_from_environment(env)  # refuses in a plain sentence when there is no key
    return AsyncSarvamAI(api_subscription_key=env[KEY_NAME].strip())


def _arguments(argv):
    parser = argparse.ArgumentParser(prog="python -m worker.open_evening", description="Make what the three say at the open evening.")
    parser.add_argument("--limit", help="rupees: nothing is sent once the ledger's sum would pass them")
    parser.add_argument("--yes", action="store_true", help="really send it (this costs); without it nothing is sent")
    parser.add_argument("--sounds", action="store_true", help="make their voices; the words must have been checked before")
    parser.add_argument("--into", choices=[code for code in LANGUAGES if code != "en"], help="this language alone, whether it can be chosen yet or not")
    parser.add_argument("--only", type=int, help="check only the turn of this number")
    parser.add_argument("--times", type=int, default=TIMES, help=f"how often each turn is checked in each language ({TIMES})")
    return parser.parse_args(argv)


async def _words(night, told, file, client, purse, languages, only, times):
    for row in told["turns"]:
        for language in languages:
            if language not in row["said"]:
                row["said"][language] = await into_the_others(row["said"]["en"], language, night, client, purse, tell)
                file.write_text(json.dumps(told, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    turns = [turn for turn in Night(night.folder, night.sounds, night.part, night.words).evening().turns if only in (None, turn.number)]
    rows = await how_often(turns, languages, night, client, purse, times)
    for row in rows:
        lines = ", ".join(str(line) for line in row["settled_by"]) or "none"
        tell(f"Turn {row['turn']} in {row['language']}: put right {row['put_right']} of {row['times']} times, by line {lines}; {row['failed']} failed.")
    return rows


def _run(args, env, night, make_client, data):
    file = evening_file(night.part, night.folder)
    told, languages = json.loads(file.read_text(encoding="utf-8")), [args.into] if args.into else night.ready()
    if args.sounds:
        waiting = [(t, code) for t in night.evening().turns for code in languages if not turn_sound(night.sounds, code, t.number).exists()]
        tell(f"{len(waiting)} sounds, which cost {rupees(speech_cost(sum(len(turn.said[code]) for turn, code in waiting)))}.")
    else:
        tell(f"Each turn goes through the check {args.times} times in each language: about "
             f"{rupees(A_CHECK * args.times * (1 if args.only else len(told['turns'])) * len(languages))}.")
    if not args.yes:
        tell(NOTHING_WAS_SENT)
        return
    ledger = Purse(data / LEDGER.name, limit=limit_of(args.limit))
    before = ledger.spent()
    purse = ledger if args.sounds else Purse(data / LEDGER.name, limit=min(ledger.limit, before + MOST))

    async def work():
        client = make_client(env)
        if args.sounds:
            return await say_them(waiting, night, told, file, client, purse)
        return await _words(night, told, file, client, purse, languages, args.only, args.times)

    try:
        came = asyncio.run(work())
        if came and not args.sounds:
            (data / f"evening-{time.strftime('%Y-%m-%d-%H%M%S')}.json").write_text(json.dumps(came, ensure_ascii=False, indent=1), encoding="utf-8")
    finally:
        tell(f"This run cost {rupees(ledger.spent() - before)}.")


def main(argv=None, env=None, night=None, make_client=client_from, data=DATA):
    args = _arguments(argv)
    return run_plainly(lambda: _run(args, os.environ if env is None else env, night or Night(), make_client, Path(data)))


if __name__ == "__main__":
    sys.exit(main())
