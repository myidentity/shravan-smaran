"""Letters put into another language by the real model, once: the twenty-four of each road into Hindi and out of it (`letters_hindi.py`), by the road that a club's letters take (`worker/letters.py`).

    python -m tests.letters --limit RUPEES --yes [--road en-hi]

It measures a road also where none is made for it yet: `PAIRS` of `worker/letter.py` says for which a letter is made. Without `--yes` it says what it would cost, and nothing is sent. What came, and what
code threw out before it, is kept in `data/rig/`. **Code cannot see whether a letter still says the same: read them.**
"""

import argparse
import asyncio
import json
import logging
import os
import sys
import time
from unittest import mock

from sarvamai import AsyncSarvamAI

from book.ledger import DATA, LEDGER
from book.reading import Night
from book.sarvam import KEY_NAME, client_from_environment, run_plainly, tell
from server.limits import Limits
from tests.letters_hindi import FRIENDS, LETTERS
from worker import letters
from worker.asking import Purse
from worker.spending import Payer, Spending
from worker.turns import Turns

A_LETTER_TAKES = 0.0045  # rupees, reckoned from those between English and Kannada: a request, and for every fourth a second one
AT_ONCE = 5  # the places that the server has; of them two are for letters
HOME = DATA / "rig"
ROADS = {f"{source}-{target}": (source, target) for source, target in LETTERS}


class Noting(letters.LetterRoad):
    """The road as it is, which notes each answer of the model with what code saw wrong with it."""

    def __init__(self, *what):
        super().__init__(*what)
        self.came = []

    async def _written(self, purse, messages, most_out):
        self.came.append(await super()._written(purse, messages, most_out))
        return self.came[-1]


async def measured(road, wanted):
    """[{road, letter, says, came: what stands on the reader's page or None, thrown_out: [(what came before it, its fault)]}], one after the other."""
    rows = []
    with mock.patch("worker.letter.PAIRS", tuple(LETTERS)):
        for name in wanted:
            source, target = ROADS[name]
            for letter, says in LETTERS[source, target]:
                road.came = []
                put = await road.put(letter, source, target, FRIENDS, Payer(f"entry-letters-{len(rows) // 20}", "entry-letters-club"))
                thrown = [(words, letters.fault_of(words, letter, source, target, FRIENDS)) for words in road.came if words != put.words]
                rows.append({"road": name, "letter": letter, "says": says, "came": put.words, "thrown_out": thrown})
    return rows


def report(rows):
    for number, row in enumerate(rows, 1):
        tell(f"\n{row['road']} {number}: {row['letter']}\n    ({row['says']})\n    {row['came'] or 'NOTHING CAME: the writer’s own words stand'}")
        for words, fault in row["thrown_out"]:
            tell(f"    thrown out, {fault}: {words}")
    for name in dict.fromkeys(row["road"] for row in rows):
        mine = [row for row in rows if row["road"] == name]
        tell(f"{name}: {sum(row['came'] is not None for row in mine)} of {len(mine)} came")


def main(argv=None):
    parser = argparse.ArgumentParser(prog="python -m tests.letters", description=__doc__.splitlines()[0])
    parser.add_argument("--limit", type=float, required=True, help="the rupees the ledger may reach")
    parser.add_argument("--yes", action="store_true", help="really ask")
    parser.add_argument("--road", choices=ROADS, help="one road alone; all four if left out")
    args = parser.parse_args(argv)
    wanted = [args.road] if args.road else list(ROADS)
    tell(f"{sum(len(LETTERS[ROADS[name]]) for name in wanted)} letters, about Rs {A_LETTER_TAKES * sum(len(LETTERS[ROADS[name]]) for name in wanted):.2f}.{'' if args.yes else ' Nothing was sent: add --yes.'}")
    if not args.yes:
        return 0

    def run():
        client_from_environment(os.environ)
        spending = Spending(Purse(LEDGER, limit=args.limit), Limits(rupees_a_day=args.limit, rupees_for_letters_a_club=args.limit), time.time)
        road = Noting(AsyncSarvamAI(api_subscription_key=os.environ[KEY_NAME].strip()), Turns(AT_ONCE), spending, Night())
        logging.getLogger("worker").setLevel(logging.WARNING)
        rows = asyncio.run(measured(road, wanted))
        HOME.mkdir(parents=True, exist_ok=True)
        file = HOME / f"letters-{time.strftime('%m%d-%H%M%S')}.json"
        file.write_text(json.dumps(rows, ensure_ascii=False, indent=1), encoding="utf-8")
        report(rows)
        tell(f"Kept in {file}")

    return run_plainly(run)


if __name__ == "__main__":
    sys.exit(main())
