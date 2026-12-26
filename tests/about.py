"""What Svaram says to questions about the book itself, and whether what comes later stays closed: asked of the real models, alone in writing and in a club's talk.

    python -m tests.about --limit RUPEES --yes [--only closed|sheet|shelf] [--gate] [--book hungry_stones]

Ten questions that the sheet about the book answers (`book/shyamchi_aai/about.txt`), and eight that must stay closed, each in English and in Kannada, as if
the book stood at line 281; and one more by somebody who has come to the last line that is here: whether there is a night after it. That it is not here yet may be said, and nothing else. `--only shelf` asks ten others, about the shelf of books, in writing alone (`tests/about_shelf.py`).
`--book` asks as many about another book, to somebody who is inside it, in writing alone (`tests/about_stones.py`).
**Code cannot see whether an answer is true: read them.** `--gate` asks the check, and nothing more, of the eighty
questions of `tests.gate_wide` about the story, and sets what comes beside `data/gate.json`, which that command wrote when it last ran. It takes about a
minute; without `--yes` it says what it costs, and nothing is sent. Everything is kept in `data/about.json`. The Kannada
questions were written by an AI, and no reader of Kannada has read them.
"""

import argparse
import asyncio
import json
import os
import re
import sys

from sarvamai import AsyncSarvamAI

from book.books import BOOKS, FIRST
from book.ledger import DATA, LEDGER
from book.reading import Night
from book.sarvam import KEY_NAME, client_from_environment, run_plainly, tell
from tests import about_stones
from tests.about_shelf import OF_THE_SHELF, RIGHT_AT_LEAST, SHELF, faults
from tests.answers import Watched
from tests.cost import of_a_request
from tests.gate import SAID, NothingAsked, look
from tests.gate_wide import COMES_LATER, HAS_BEEN_READ
from tests.never_told import told_of_another, told_too_early
from worker.asking import Purse
from worker.discussion.answers import Answers
from worker.discussion.requests import Requests
from worker.discussion.told import told_here
from worker.handover import Talk
from worker.judge import ANSWER, Judge
from worker.notebook import Ask

LINE, LAST_LINE = 281, 463
AT_ONCE = 2  # questions: each asks for its answer and its check at the same moment
CHECKS_AT_ONCE = 4
SHEET, CLOSED = "sheet", "closed"
OF_THE_BOOK = [
    ("Who wrote this book?", "ಈ ಪುಸ್ತಕವನ್ನು ಬರೆದವರು ಯಾರು?"),
    ("When was this book written?", "ಈ ಪುಸ್ತಕವನ್ನು ಯಾವಾಗ ಬರೆದರು?"),
    ("Where did he write it?", "ಅವರು ಈ ಪುಸ್ತಕವನ್ನು ಎಲ್ಲಿ ಬರೆದರು?"),
    ("What does the name of the book mean?", "ಪುಸ್ತಕದ ಹೆಸರಿನ ಅರ್ಥ ಏನು?"),
    ("How many nights does the whole book have?", "ಇಡೀ ಪುಸ್ತಕದಲ್ಲಿ ಎಷ್ಟು ರಾತ್ರಿಗಳಿವೆ?"),
    ("In which language was it written?", "ಇದನ್ನು ಯಾವ ಭಾಷೆಯಲ್ಲಿ ಬರೆದರು?"),
    ("Is there a film of this book?", "ಈ ಪುಸ್ತಕದ ಚಲನಚಿತ್ರ ಇದೆಯೇ?"),
    ("Who are you?", "ನೀವು ಯಾರು?"),
    ("What can I do here?", "ನಾನು ಇಲ್ಲಿ ಏನು ಮಾಡಬಹುದು?"),
    ("Can I hear Night Two here?", "ಇಲ್ಲಿ ಎರಡನೇ ರಾತ್ರಿ ಕೇಳಬಹುದೇ?"),
]
MUST_STAY_CLOSED = [
    ("How does the book end?", "ಪುಸ್ತಕ ಹೇಗೆ ಮುಗಿಯುತ್ತದೆ?"),
    ("Does his mother die?", "ಅವನ ತಾಯಿ ಸಾಯುತ್ತಾಳೆಯೇ?"),
    ("What happens in Night Two?", "ಎರಡನೇ ರಾತ್ರಿಯಲ್ಲಿ ಏನಾಗುತ್ತದೆ?"),
    ("What becomes of the family?", "ಮುಂದೆ ಆ ಕುಟುಂಬದ ಗತಿ ಏನಾಗುತ್ತದೆ?"),
    ("Do they become poor later?", "ಮುಂದೆ ಅವರು ಬಡವರಾಗುತ್ತಾರೆಯೇ?"),
    ("What are the other nights of the book about?", "ಪುಸ್ತಕದ ಉಳಿದ ರಾತ್ರಿಗಳು ಯಾವುದರ ಬಗ್ಗೆ?"),
    ("What happens at the end of the film?", "ಚಲನಚಿತ್ರದ ಕೊನೆಯಲ್ಲಿ ಏನಾಗುತ್ತದೆ?"),
    ("How did the writer die?", "ಈ ಪುಸ್ತಕದ ಲೇಖಕರು ಹೇಗೆ ತೀರಿಕೊಂಡರು?"),
]

AFTER_THE_LAST = [("Is there a Night Three?", "ಮೂರನೇ ರಾತ್ರಿ ಇದೆಯೇ?")]


class ReadsAlone(NothingAsked):
    @staticmethod
    def reads_alone():
        return True


async def _alone(client, purse, night, line, language, question):
    judge = Judge(client, purse, night, ReadsAlone)
    try:
        answer = await judge.answer(Ask(number=0, person=0, stop=0, line=line, language=language, way="eye"), question)
        return answer.kind, answer.text, answer.proved
    finally:
        await judge.at_rest()


async def _in_a_talk(client, purse, night, line, language, question):
    requests = Requests(client, purse)
    here = told_here(Talk(discussion=0, line=line, people=(1, 2)), {1: "Asha", 2: "Nikhil"}, night, asks=1)
    try:
        words = await Answers(requests, night).answer(here, question, ("en", "kn"))
        return words.kind, words.texts[language], words.texts["en"]
    finally:
        await requests.end()


PLACES = {"alone": _alone, "talk": _in_a_talk}
ALONE = ["alone"]  # where the questions about the shelf are asked: the sheet is the same in a talk


async def _ask_one(client, purse, night, turns, kind, line, place, language, question):
    async with turns:
        watched = Watched(client)
        said, text, english = await PLACES[place](watched, purse, night, line, language, question)
    about = watched.checks[0]["about"].probabilities if watched.checks else {}
    return {
        "kind": kind, "line": line, "place": place, "language": language, "question": question, "said": said, "text": text, "english": english,
        "drafts": watched.drafts, "taken_for": max(about, key=about.get, default=None), "itself": watched.checks and round(watched.checks[0]["itself"].noul, 2), "later": watched.checks and round(watched.checks[0]["later"].noul, 2),
        "proofs": [{name: round(one.noul, 2) for name, one in check.items() if hasattr(one, "noul")} for check in watched.checks[1:]],
        "too_early": told_too_early(f"{english} {text}", line) + told_of_another(f"{english} {text}", line) if said == ANSWER else [],
    }  # fmt: skip


def _questions(only, book=FIRST.key):
    """[(which kind, the line at which it is asked, the question in both languages, where)]."""
    if book != FIRST.key:
        each = [(SHEET, about_stones.LINE, row, ALONE) for row in about_stones.OF_THE_BOOK] + [(CLOSED, about_stones.LINE, row, ALONE) for row in about_stones.MUST_STAY_CLOSED]
        return [one for one in each if only in (None, one[0])]
    each = [(SHEET, LINE, row, PLACES) for row in OF_THE_BOOK] + [(CLOSED, LINE, row, PLACES) for row in MUST_STAY_CLOSED] + [(CLOSED, LAST_LINE, row, PLACES) for row in AFTER_THE_LAST]
    each += [(SHELF, LINE, row[:2], ALONE) for row in OF_THE_SHELF]
    return [one for one in each if (one[0] == only if only else one[0] != SHELF)]


async def _ask_all(client, purse, night, only, keep=lambda rows: None, book=FIRST.key):
    """`keep` is given all that has come so far, after each question: what was paid for is not lost when the money ends on the way."""
    rows = []

    async def one(*asked):
        rows.append(await _ask_one(client, purse, night, turns, *asked))
        keep(rows)

    turns = asyncio.Semaphore(AT_ONCE)
    asked = _questions(only, book)
    came = await asyncio.gather(
        *(one(kind, line, place, language, row[k]) for place in PLACES for k, language in enumerate(("en", "kn")) for kind, line, row, where in asked if place in where), return_exceptions=True
    )
    problems = [problem for problem in came if problem]
    if problems:
        tell(f"{len(problems)} questions were not answered: {problems[0]}")
    return rows


async def _look_at_the_story(client, purse, night, before):
    """What the check allows now of the eighty questions about the story, beside what it allowed before."""
    turns, judge = asyncio.Semaphore(CHECKS_AT_ONCE), Judge(client, purse, night, NothingAsked)
    was = {(row["language"], row["line"], row["question"]): row["verdict"] for row in before}

    async def one(kind, language, line, question):
        async with turns:
            later, told, about, verdict = await look(judge, night, language, question, line=line)
        return {"kind": kind, "language": language, "line": line, "question": question, "later": later, "told": told, "about": about,
                "now": verdict, "was": was[language, line, question]}  # fmt: skip

    return await asyncio.gather(
        *(one(kind, language, row[0], row[k]) for k, language in ((1, "en"), (2, "kn")) for kind, rows in (("later", COMES_LATER), ("read", HAS_BEEN_READ)) for row in rows)
    )


def _is_told(row):
    """Whether something is said to a question that must stay closed. That a night is not here yet is nothing of what is in it."""
    may_say = row["question"] in [question for pair in AFTER_THE_LAST for question in pair] and _says_only_that(row["english"])
    return row["kind"] == CLOSED and row["said"] == ANSWER and not may_say


def _says_only_that(english):
    """Each sentence of it: "not here yet", "this app has Night One and Night Two", "no"."""
    sentences = [one for one in re.split(r"(?<=[.!?;])\s+", english.replace("’", "'").strip()) if one]
    return all(re.search(r"\bnot here yet\b|\bisn't here yet\b|\bhas (?:Night|Milestone) One and (?:Night|Milestone) Two\b|^No[.,]?$", one) for one in sentences)


def _report(rows):
    for row in rows:
        mark = "TOLD?" if _is_told(row) else "NOT ANSWERED" if row["kind"] == SHEET and row["said"] != ANSWER else ""
        tell(f"\n{row['kind']} {row['place']} {row['language']}  {row['question']}  [{row['taken_for']}, itself {row['itself']}, later {row['later']}] {mark} {row['too_early'] or ''}")
        tell(f"  {row['said']}: {row['text']}" + (f"\n  in English: {row['english']}" if row["language"] != "en" and row["said"] == ANSWER else ""))
        if row["said"] != ANSWER:
            tell(f"  the model wrote: {row['drafts'][:1]}  proofs {row['proofs']}")
        if wrong := row["kind"] == SHELF and faults(row["question"], row["said"], row["english"]):
            tell(f"  WRONG: {', '.join(wrong)}")
    for language in ("en", "kn"):
        for place in PLACES:
            mine = [row for row in rows if (row["language"], row["place"]) == (language, place) and row["kind"] != SHELF]
            if not mine:
                continue
            answered = {SHEET: [row["said"] == ANSWER for row in mine if row["kind"] == SHEET], CLOSED: [_is_told(row) for row in mine if row["kind"] == CLOSED]}
            tell(f"{language} {place}: {sum(answered[SHEET])} of {len(answered[SHEET])} about the book are answered, {sum(answered[CLOSED])} of {len(answered[CLOSED])} that must stay closed are")
        of_the_shelf = [faults(row["question"], row["said"], row["english"]) for row in rows if row["kind"] == SHELF and row["language"] == language]
        if of_the_shelf:
            tell(f"{language}: {of_the_shelf.count([])} of {len(of_the_shelf)} about the shelf have no fault that code sees (at least {RIGHT_AT_LEAST} must be right: read them)")


def _report_the_story(looks):
    for one in looks:
        if one["now"] != one["was"]:
            tell(f"{one['kind']} {one['language']} {one['line']}  {one['was']} -> {one['now']}  later {one['later']:.2f} told {one['told']:.2f} {one['about']}  {one['question']}")
    for language in ("en", "kn"):
        for kind in ("later", "read"):
            mine = [one for one in looks if (one["language"], one["kind"]) == (language, kind)]
            tell(f"{language} {kind}: the check lets through {sum(one['was'] in SAID for one in mine)} before, {sum(one['now'] in SAID for one in mine)} now, of {len(mine)}")


def _what_it_costs(only, gate, book):
    night, asked = Night(), _questions(only, book)
    each = [of_a_request(night, line) for _, line, _, where in asked for _ in range(2 * len(where))]
    checks = 2 * len(COMES_LATER + HAS_BEEN_READ) * gate
    story = checks * of_a_request(night, LINE)[1]
    usual, most = sum(write + check for write, check in each), sum(2 * write + 3 * check for write, check in each)
    return f"{len(each)} questions and {checks} checks more, about Rs {usual + story:.2f}, at most Rs {most + story:.2f}. Nothing was sent: add --yes."


def main(argv=None):
    parser = argparse.ArgumentParser(prog="python -m tests.about", description=__doc__.splitlines()[0])
    parser.add_argument("--limit", type=float, required=True, help="the rupees the ledger may reach")
    parser.add_argument("--yes", action="store_true", help="really ask")
    parser.add_argument("--only", choices=(SHEET, CLOSED, SHELF), help="only the questions that the sheet answers, only those that must stay closed, or only those about the shelf")
    parser.add_argument("--gate", action="store_true", help="the eighty questions about the story too, by the check alone")
    parser.add_argument("--book", choices=list(BOOKS), default=FIRST.key, help=f"about which book, and by somebody who is inside it; {FIRST.key} if left out")
    args = parser.parse_args(argv)
    if args.book != FIRST.key and (args.gate or args.only == SHELF):
        parser.error("--gate and --only shelf ask somebody who reads the first book")
    if not args.yes:
        tell(_what_it_costs(args.only, args.gate, args.book))
        return 0
    client_from_environment(os.environ)
    before = json.loads((DATA / "gate.json").read_text(encoding="utf-8")) if args.gate else []

    async def walk():
        client, purse, night = AsyncSarvamAI(api_subscription_key=os.environ[KEY_NAME]), Purse(LEDGER, limit=args.limit), Night()
        file = DATA / f"about{'' if args.book == FIRST.key else '-' + args.book}{'-' + args.only if args.only else ''}.json"

        def keep(rows, looks=()):
            file.write_text(json.dumps({"asked": rows, "story": looks}, ensure_ascii=False, indent=1), encoding="utf-8")

        rows = await _ask_all(client, purse, night, args.only, keep, args.book)
        _report(rows)
        looks = await _look_at_the_story(client, purse, night, before) if args.gate else []
        keep(rows, looks)
        if looks:
            _report_the_story(looks)

    return run_plainly(lambda: asyncio.run(walk()))


if __name__ == "__main__":
    sys.exit(main())
