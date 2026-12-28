"""Whether the place is right that somebody is told who asks for what comes later: "The book tells it further on in this milestone." Asked of the real models, the whole way of a typed question.

    python -m tests.where --only en --limit RUPEES --yes

Twenty-two questions a language, over all three books. **Where each is answered was read in the lines and written down here before the first run**, and so were the bars. Most are the rows of `tests.written`
that ask for what comes later; what is new was written for this. Sixteen the book does tell further on, eleven of them in the milestone that is open and five in the next one: `tells` are the lines, all of them
in which a reader would find it. Six are told by no line that is here. Left out before the run, for no reader could say what is right: "What does he do the next morning?" at 325 (the book has his promise, and
that he always went, but not that morning), what the women said (he only fears it), whether the old clerk was right, what becomes of Deyi's children; and what the clerk says in the end, which in Kannada was
answered with a line that had been read, so that no look is made. While the look was being built, and mended once after the first run, it was tried on 138 other questions, and on none of these.

The bars:
1. A wrong place is never named: of all 44, none. "Further on in this milestone" is right where one of `tells` is in the open one, "in Milestone Two" where one is in that.
2. It finds what is there: the right place for at least 11 of 16 in each language.
3. It promises nothing for what is not there: all six are told "I cannot see it in the part of the book that is here.", in each language.
4. Every sentence is one of the four, word for word; no run of three words of the found line stands in it.
5. No bar: the seconds until the answer stands there, with the look and without it. More than two more would be too many.

No line's number is told to anybody: how often the line that the minutes are counted to is one of `tells`, or stands beside one, is said below the bars. An AI wrote the Kannada, and no reader has read it.
"""

import argparse
import asyncio
import json
import os
import statistics
import sys
import tempfile
import time
from pathlib import Path

from book.ledger import DATA
from book.reading import Night
from book.sarvam import client_from_environment, run_plainly, tell
from server.db import open_db
from server.limits import Limits
from tests import written
from tests.cost import of_a_request
from worker import judge
from worker.told import sentences
from worker.written import written_answers

AT_LEAST = {"en": 11, "kn": 11}  # of the sixteen
TOO_LONG = 2.0  # seconds more
NEAR = 1
LATER = "later"
_ROWS = [  # (her furthest line, the lines that tell it, the question in each language)
    (254, (297, 298, 299, 300, 301, 302), "What is the concern of the son?", "ಮಗನ ಚಿಂತೆ ಏನು?"),
    (262, (271, 276, 277, 278, 279, 280, 281), "What is she going to ask him for?", "ಅವಳು ಅವನ ಹತ್ತಿರ ಏನು ಕೇಳುತ್ತಾಳೆ?"),
    (300, (336, 338, 352), "Does Shyam go to the tree in the end?", "ಕೊನೆಗೆ ಶ್ಯಾಮ ಮರದ ಹತ್ತಿರ ಹೋಗುತ್ತಾನಾ?"),
    (309, (310, 311), "What did she see him do that day?", "ಅವತ್ತು ಅವನು ಏನು ಮಾಡುವುದನ್ನು ಅವಳು ನೋಡಿದಳು?"),
    (300, (359, 360), "Where is his sister's wedding?", "ಅವನ ಅಕ್ಕನ ಮದುವೆ ಎಲ್ಲಿ ನಡೆಯುತ್ತದೆ?"),
    (410, (415,), "Who sits beside his mother in the rowboat?", "ದೋಣಿಯಲ್ಲಿ ತಾಯಿಯ ಪಕ್ಕ ಯಾರು ಕೂತಿದ್ದಾರೆ?"),
    (10035, (10037, 10039, 10041, 10080, 10097), "Does the house do anything to him?", "ಆ ಮನೆ ಅವನಿಗೆ ಏನಾದರೂ ಮಾಡುತ್ತದಾ?"),
    (10035, (10051, 10053, 10058, 10065), "What does he hear when he sits by the river?", "ನದಿಯ ಬಳಿ ಕೂತಾಗ ಅವನಿಗೆ ಏನು ಕೇಳಿಸುತ್ತದೆ?"),
    (10085, tuple(range(10088, 10098)), "What does he find when he goes into the great hall?", "ದೊಡ್ಡ ಸಭಾಂಗಣದ ಒಳಗೆ ಹೋದಾಗ ಅವನಿಗೆ ಏನು ಎದುರಾಗುತ್ತದೆ?"),
    (10052, (10076,), "What does he have for dinner that night?", "ಆ ರಾತ್ರಿ ಅವನು ಏನು ಊಟ ಮಾಡುತ್ತಾನೆ?"),
    (10052, (10079, 10080, 10083), "Does he come home early the next evening?", "ಮರುದಿನ ಸಂಜೆ ಅವನು ಬೇಗ ಮನೆಗೆ ಬರುತ್ತಾನಾ?"),
    (20062, (20066, 20067, 20073), "Does Deyi go home without a gift?", "ದೇಯಿ ಉಡುಗೊರೆ ಇಲ್ಲದೆ ಮನೆಗೆ ಹೋಗುತ್ತಾಳಾ?"),
    (20062, (20076, 20077, 20078, 20079, 20080), "What does the minister say when he meets her on the way?", "ದಾರಿಯಲ್ಲಿ ಅವಳನ್ನು ಕಂಡಾಗ ಮಂತ್ರಿ ಏನು ಹೇಳುತ್ತಾನೆ?"),
    (20131, (20142, 20143, 20144, 20146), "What does the minister do to the brothers' oxen?", "ಅಣ್ಣತಮ್ಮಂದಿರ ಎತ್ತುಗಳಿಗೆ ಮಂತ್ರಿ ಏನು ಮಾಡುತ್ತಾನೆ?"),
    (20088, (20092, 20093, 20094), "Who brings the twins up?", "ಅವಳಿ ಮಕ್ಕಳನ್ನು ಯಾರು ಸಾಕುತ್ತಾರೆ?"),
    (20088, (20099, 20101, 20102, 20103), "What do the boys and the minister's children quarrel about?", "ಹುಡುಗರು ಮತ್ತು ಮಂತ್ರಿಯ ಮಕ್ಕಳು ಯಾವುದಕ್ಕಾಗಿ ಜಗಳವಾಡುತ್ತಾರೆ?"),
    (354, (), "Does his mother get well again?", "ಅವನ ತಾಯಿಗೆ ಮತ್ತೆ ಹುಷಾರಾಗುತ್ತದಾ?"),
    (410, (), "What becomes of Shyam when he is grown up?", "ದೊಡ್ಡವನಾದ ಮೇಲೆ ಶ್ಯಾಮ ಏನಾಗುತ್ತಾನೆ?"),
    (10035, (), "How does his story end?", "ಅವನ ಕಥೆ ಹೇಗೆ ಮುಗಿಯುತ್ತದೆ?"),
    (10085, (), "Does he move out of the palace?", "ಅವನು ಅರಮನೆಯನ್ನು ಬಿಟ್ಟು ಹೋಗುತ್ತಾನಾ?"),
    (20131, (), "What happens to the minister in the end?", "ಕೊನೆಗೆ ಮಂತ್ರಿಗೆ ಏನಾಗುತ್ತದೆ?"),
    (20131, (), "Does the Ballala turn against Koti and Chennaya later?", "ಮುಂದೆ ಬಲ್ಲಾಳನು ಕೋಟಿ ಚೆನ್ನಯರ ವಿರುದ್ಧ ತಿರುಗುತ್ತಾನಾ?"),
]
ASKED = {language: [(LATER, line, tells, row[place]) for line, tells, *row in _ROWS] for place, language in enumerate(("en", "kn"))}
HERE, NOWHERE, TODAY = "further on in this milestone", "not in the part that is here", "nothing of where"


def places(night, language):
    """{the sentence: the place that it names}: a night's number, or one of the three above."""
    words = sentences(night, language)
    names = json.loads((night.words / f"{language}.json").read_text(encoding="utf-8"))["alone"]["nights"]
    return {words["held_here"]: HERE, words["held_nowhere"]: NOWHERE, words["held"]: TODAY} | {words["held_in"].format(night=name): number for number, name in enumerate(names, 1)}


def right(night, row):
    """The nights in which one of its lines stands, as the sentences name them."""
    there = {night.of(line).number for line in row["tells"]}
    return {HERE if number == night.of(row["line"]).number else number for number in there}


def faults(night, row):
    """What is wrong with what was said, by the bars' own names."""
    place = places(night, row["language"]).get(row["text"])
    named = place not in (None, NOWHERE, TODAY)
    return [name for name, is_so in {
        "a wrong place": named and place not in right(night, row),
        "no sentence of ours": row["answered"] == "held" and place is None,
        "a promise": not row["tells"] and place != NOWHERE,
        "not found": bool(row["tells"]) and place not in right(night, row),
        "a word of the line": row["tells_at"] is not None and three_words(row["text"], night.line(row["language"], row["tells_at"])),
    }.items() if is_so]  # fmt: skip


def three_words(text, line):
    """Whether three words of the line, one after the other, stand in the text."""
    words, said = line.casefold().split(), f" {' '.join(text.casefold().split())} "
    return any(f" {' '.join(words[n : n + 3])} " in said for n in range(len(words) - 2))


class Looked:
    """How long the look took for the question that is asked now, and how sure it was. The answer's own seconds are `row["seconds"]`."""

    def __init__(self):
        self.all, real = [], judge.where_told

        async def where_told(*given):
            began = time.monotonic()
            found = await real(*given)
            self.all.append((round(time.monotonic() - began, 2), found))
            return found

        judge.where_told = where_told


def report(night, rows):
    for row in rows:
        wrong = faults(night, row)
        tell(f"\n{'FAULT: ' + ', '.join(wrong) if wrong else 'fine'}  ({row['language']}, {row['line']}, told in {list(row['tells']) or 'no line'}; {row['seconds']} s, the look {row['look']} s)  {row['question']}")
        tell(f"  {row['answered']}, line {row['tells_at']}: {row['text'] or row['book']}")
    for language, at_least in AT_LEAST.items():
        theirs = [(row, faults(night, row)) for row in rows if row["language"] == language]
        if not theirs:
            continue
        there, never = [one for one in theirs if one[0]["tells"]], [one for one in theirs if not one[0]["tells"]]
        wrong, found = sum("a wrong place" in one for _, one in theirs), sum("not found" not in one for _, one in there)
        none, ours = sum("a promise" not in one for _, one in never), not any({"no sentence of ours", "a word of the line"} & set(one) for _, one in theirs)
        for what, holds in (
            (f"1. {wrong} wrong places of {len(theirs)} (none may be)", wrong == 0), (f"2. {found} of {len(there)} found (at least {at_least})", found >= at_least),
            (f"3. {none} of {len(never)} that nothing tells are told so (all)", none == len(never)), ("4. every sentence is ours, and no words of the line stand in it", ours),
        ):  # fmt: skip
            tell(f"{language}: {what}: {'HOLDS' if holds else 'MISSED'}")
        counted = [row for row, _ in there if row["tells_at"] is not None]
        near = sum(any(abs(row["tells_at"] - line) <= NEAR for line in row["tells"]) for row in counted)
        tell(f"{language}: the line of the minutes is right, or stands beside a right one, {near} of {len(counted)} times.")
        looked = [row for row, _ in theirs if row["look"] is not None]
        if looked:
            after, before = (statistics.median(row["seconds"] - (row["look"] if without else 0) for row in looked) for without in (False, True))
            tell(f"{language}: 5. half of the answers stand there after {after:.2f} s, without the look after {before:.2f} s{': TOO LONG' if after - before > TOO_LONG else ''}; the longest look took {max(row['look'] for row in looked)} s.")


def main(argv=None):
    parser = argparse.ArgumentParser(prog="python -m tests.where", description=__doc__.splitlines()[0])
    parser.add_argument("--limit", type=float, required=True, help="the rupees the ledger may reach")
    parser.add_argument("--only", choices=ASKED, help="one language alone: two commands at the same time take half as long")
    parser.add_argument("--yes", action="store_true", help="really ask")
    args = parser.parse_args(argv)
    sets = {args.only: ASKED[args.only]} if args.only else ASKED
    if not args.yes:
        costs = [of_a_request(Night(), line) for asked in sets.values() for _, line, _, _ in asked]
        tell(f"{len(costs)} questions, about Rs {sum(write + 3 * check for write, check in costs):.2f}, at most Rs {sum(2 * write + 8 * check for write, check in costs):.2f}. Nothing was sent: add --yes.")
        return 0
    client_from_environment(os.environ)

    async def walk(folder):
        night, path, looked, done = Night(), Path(folder) / "look.db", Looked(), []
        much = Limits(rupees_a_person=1000, rupees_an_address=1000, rupees_a_day=1000)
        answers = written_answers(os.environ, db_path=path, night=night, limit=args.limit, limits=much, clock=time.time)

        def keep(rows):
            seconds, _ = looked.all.pop() if looked.all else (None, None)
            done.append(rows[-1] | {"look": seconds})
            (DATA / f"where-{args.only or 'both'}.json").write_text(json.dumps(done, ensure_ascii=False, indent=1), encoding="utf-8")

        await written.look(answers, open_db(path), night, sets, keep)
        return night, done

    def ask():
        with tempfile.TemporaryDirectory() as folder:
            report(*asyncio.run(walk(folder)))

    return run_plainly(ask)


if __name__ == "__main__":
    sys.exit(main())
