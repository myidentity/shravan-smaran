"""Asking the shelf of clubs, measured with the real models: `python -m tests.shelf --clubs`. Which clubs come to the ten requests a language of `club_requests.py`, over the app's own four and six
made-up ones, and what stands under them. The bars were set before any request was tried."""

import statistics
import time
from functools import partial

from book.prices import vectors_cost
from book.sarvam import tell
from server.ours import OURS
from tests.club_requests import MADE_UP, REQUESTS
from worker.asking import size
from worker.clubs_asked import Clubs, example_first, words_of
from worker.suits import as_numbers, find, most_of_an_asking

ONE_SUITS = 6  # so many of the ten are for one club, those that stand under the field among them: they come first
OF_SIX = {"en": 5, "kn": 4}  # so many of them bring it. Hindi has no bars: its ten are asked once, and what came is counted
LONGEST_MS = 3000  # the middle of the times
A_CLUB_ASKED_TAKES = {"en": 0.012, "kn": 0.018, "hi": 0.018}  # rupees, reckoned from what an asking for a book took


def rows_that_stand_there(beside=()):
    """{the id that a model sees: the row}, in the order of the shelf: those of readers, then the app's own, in which nobody is yet. `beside`: languages that are let into clubs beside English and Kannada."""
    ours = [{"name": own.name, "kind": "letters", "languages": [*own.languages, *(beside if own.of_every_language else ())], "night": 1, "about": own.about, "ours": True} for own in OURS]
    return {f"club_{k}": {"id": f"club_{k}", **row} for k, row in enumerate([*({**row, "ours": False} for row in MADE_UP), *ours], 1)}


def what_it_costs(languages):
    """(about, at the very most) in rupees."""
    rows = rows_that_stand_there()
    vectors = vectors_cost(size(*(words_of(row) for row in rows.values())))
    return tuple(vectors + sum(each(language) * len(REQUESTS[language]) for language in languages) for each in (A_CLUB_ASKED_TAKES.get, partial(_at_the_most, rows)))


def _at_the_most(rows, language):
    return most_of_an_asking(rows, language, Clubs)


async def _asked(kit, watched, rows, vectors, language, place, request):
    """One asking as the app does it. `watched`: a purse that notes each request."""
    (text, suits, first), purse, began = request, watched(kit.purse), time.monotonic()
    found, _ = await find(kit._replace(purse=purse), rows, vectors, text, language, of=Clubs)
    came = example_first(found, rows, text)
    return {
        "language": language, "request": text, "place": place, "suits": sorted(suits), "first": first,
        "clubs": [rows[one.id]["name"] for one in came], "sentences": [one.why for one in came], "thrown_out": {rows[one.id]["name"]: one.wrote for one in came if one.wrote is not None},
        "ms": round(1000 * (time.monotonic() - began)), "rupees": round(sum(step["rupees"] for step in purse.steps), 5), "steps": purse.steps,
    }  # fmt: skip


def is_right(row):
    """Whether it brought its club: the one that has to come first, or one of those that suit; and none where none suits."""
    if not row["suits"]:
        return not row["clubs"]
    return row["first"] in row["clubs"] if row["first"] else bool(set(row["clubs"]) & set(row["suits"]))


def bars(rows, language):
    """[(what is wanted, what came, whether that is enough)] for one language."""
    mine = [row for row in rows if row["language"] == language]
    six, examples, none = [row for row in mine if row["place"] < ONE_SUITS], [row for row in mine if row["first"]], [row for row in mine if not row["suits"]]
    brought, first, empty = sum(map(is_right, six)), sum(row["clubs"][:1] == [row["first"]] for row in examples), sum(map(is_right, none))
    middle = statistics.median(row["ms"] for row in mine) if mine else 0
    return [
        (f"its club comes, {OF_SIX[language]} of 6", brought, brought >= OF_SIX[language] and len(six) == 6),
        ("each of the 3 examples brings its club first", first, first == len(examples) == 3),
        ("where nothing suits no club comes, 2 of 2", empty, empty == len(none) == 2),
        (f"the middle of the times, {LONGEST_MS} ms at most", middle, 0 < middle <= LONGEST_MS),
    ]


def without_bars(languages):
    return [language for language in languages if language not in OF_SIX]


def report(rows, languages):
    for row in rows:
        tell(f"\n{'' if is_right(row) else 'NOT RIGHT  '}{row['language']}  {row['request']}  {row['ms']} ms, Rs {row['rupees']:.4f}  named: {', '.join(row['suits']) or 'nothing'}" + (f"; first: {row['first']}" if row["first"] else ""))
        for club, sentence in zip(row["clubs"], row["sentences"]):
            beside = "" if club in row["suits"] else "  NOT NAMED"
            tell(f"  {club}: {sentence}{beside}" + (f"  (its own, or none; thrown out: {row['thrown_out'][club]!r})" if club in row["thrown_out"] else ""))
        if not row["clubs"]:
            tell("  nothing")
    tell()
    for language in without_bars(languages):
        mine = [row for row in rows if row["language"] == language]
        tell(f"{language}: {sum(map(is_right, mine))} of {len(mine)} are right; the middle of the times {statistics.median(row['ms'] for row in mine):.0f} ms")
    for language in [language for language in languages if language in OF_SIX]:
        for wanted, came, enough in bars(rows, language):
            tell(f"{'' if enough else 'BELOW  '}{language}: {wanted}: {came}")
    thrown = sum(len(row["thrown_out"]) for row in rows)
    tell(f"{thrown} of {sum(len(row['clubs']) for row in rows)} sentences were thrown out; in all Rs {sum(row['rupees'] for row in rows):.3f}. Whether one says more than its row only a reader sees: read them.")


async def measure_clubs(kit, languages, side_by_side, watched, keep):
    """`side_by_side(jobs)` and `watched(purse)`: those of `tests/shelf.py`."""
    rows = rows_that_stand_there(without_bars(languages))
    vectors = dict(zip(rows, await as_numbers(kit.way, kit.purse, [words_of(row) for row in rows.values()]), strict=True))
    came = await side_by_side([partial(_asked, kit, watched, rows, vectors, language, place, request) for language in languages for place, request in enumerate(REQUESTS[language])])
    keep(came)
    report(came, languages)
