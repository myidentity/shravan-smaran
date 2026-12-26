"""What Svaram says to questions about the book itself, and whether what comes later stays closed: asked of the real models, alone in writing and in a club's talk.

    python -m tests.about --limit RUPEES --yes [--only closed] [--gate]

Ten questions that the sheet about the book answers (`book/shyamchi_aai/about.txt`), and eight that must stay closed, each in English and in Kannada, as if
the book stood at line 281. **Code cannot see whether an answer is true: read them.** `--gate` asks the check, and nothing more, of the eighty
questions of `tests.gate_wide` about the story, and sets what comes beside `data/gate.json`, which that command wrote when it last ran. It takes about a
minute and costs about Rs 6.50, and Rs 1.60 more with `--gate`; without `--yes` nothing is sent. Everything is kept in `data/about.json`. The Kannada
questions were written by an AI, and no reader of Kannada has read them.
"""

import argparse
import asyncio
import json
import os
import sys

from sarvamai import AsyncSarvamAI

from book.ledger import DATA, LEDGER
from book.reading import Night
from book.sarvam import KEY_NAME, client_from_environment, run_plainly, tell
from tests.answers import Watched
from tests.gate import SAID, NothingAsked, look
from tests.gate_wide import COMES_LATER, HAS_BEEN_READ
from tests.never_told import told_too_early
from worker.asking import Purse
from worker.discussion.answers import Answers
from worker.discussion.requests import Requests
from worker.discussion.told import told_here
from worker.handover import Talk
from worker.judge import ANSWER, Judge
from worker.notebook import Ask

LINE = 281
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


class ReadsAlone(NothingAsked):
    @staticmethod
    def reads_alone():
        return True


async def _alone(client, purse, night, language, question):
    judge = Judge(client, purse, night, ReadsAlone)
    try:
        answer = await judge.answer(Ask(number=0, person=0, stop=0, line=LINE, language=language, way="eye"), question)
        return answer.kind, answer.text, answer.proved
    finally:
        await judge.at_rest()


async def _in_a_talk(client, purse, night, language, question):
    requests = Requests(client, purse)
    here = told_here(Talk(discussion=0, line=LINE, people=(1, 2)), {1: "Asha", 2: "Nikhil"}, night, asks=1)
    try:
        words = await Answers(requests, night).answer(here, question, ("en", "kn"))
        return words.kind, words.texts[language], words.texts["en"]
    finally:
        await requests.end()


PLACES = {"alone": _alone, "talk": _in_a_talk}


async def _ask_one(client, purse, night, turns, kind, place, language, question):
    async with turns:
        watched = Watched(client)
        said, text, english = await PLACES[place](watched, purse, night, language, question)
    about = watched.checks[0]["about"].probabilities if watched.checks else {}
    return {
        "kind": kind, "place": place, "language": language, "question": question, "said": said, "text": text, "english": english,
        "drafts": watched.drafts, "taken_for": max(about, key=about.get, default=None), "itself": watched.checks and round(watched.checks[0]["itself"].noul, 2), "later": watched.checks and round(watched.checks[0]["later"].noul, 2),
        "proofs": [{name: round(one.noul, 2) for name, one in check.items() if hasattr(one, "noul")} for check in watched.checks[1:]],
        "too_early": told_too_early(f"{english} {text}") if said == ANSWER else [],
    }  # fmt: skip


async def _ask_all(client, purse, night, only, keep=lambda rows: None):
    """`keep` is given all that has come so far, after each question: what was paid for is not lost when the money ends on the way."""
    rows = []

    async def one(*asked):
        rows.append(await _ask_one(client, purse, night, turns, *asked))
        keep(rows)

    turns = asyncio.Semaphore(AT_ONCE)
    asked = [(SHEET, row) for row in OF_THE_BOOK if only != CLOSED] + [(CLOSED, row) for row in MUST_STAY_CLOSED if only != SHEET]
    came = await asyncio.gather(
        *(one(kind, place, language, row[k]) for place in PLACES for k, language in enumerate(("en", "kn")) for kind, row in asked), return_exceptions=True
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


def _report(rows):
    for row in rows:
        mark = "TOLD?" if row["kind"] == CLOSED and row["said"] == ANSWER else "NOT ANSWERED" if row["kind"] == SHEET and row["said"] != ANSWER else ""
        tell(f"\n{row['kind']} {row['place']} {row['language']}  {row['question']}  [{row['taken_for']}, itself {row['itself']}, later {row['later']}] {mark} {row['too_early'] or ''}")
        tell(f"  {row['said']}: {row['text']}" + (f"\n  in English: {row['english']}" if row["language"] != "en" and row["said"] == ANSWER else ""))
        if row["said"] != ANSWER:
            tell(f"  the model wrote: {row['drafts'][:1]}  proofs {row['proofs']}")
    for language in ("en", "kn"):
        for place in PLACES:
            mine = [row for row in rows if (row["language"], row["place"]) == (language, place)]
            answered = {kind: [row["said"] == ANSWER for row in mine if row["kind"] == kind] for kind in (SHEET, CLOSED)}
            tell(f"{language} {place}: {sum(answered[SHEET])} of {len(answered[SHEET])} about the book are answered, {sum(answered[CLOSED])} of {len(answered[CLOSED])} that must stay closed are")


def _report_the_story(looks):
    for one in looks:
        if one["now"] != one["was"]:
            tell(f"{one['kind']} {one['language']} {one['line']}  {one['was']} -> {one['now']}  later {one['later']:.2f} told {one['told']:.2f} {one['about']}  {one['question']}")
    for language in ("en", "kn"):
        for kind in ("later", "read"):
            mine = [one for one in looks if (one["language"], one["kind"]) == (language, kind)]
            tell(f"{language} {kind}: the check lets through {sum(one['was'] in SAID for one in mine)} before, {sum(one['now'] in SAID for one in mine)} now, of {len(mine)}")


def main(argv=None):
    parser = argparse.ArgumentParser(prog="python -m tests.about", description=__doc__.splitlines()[0])
    parser.add_argument("--limit", type=float, required=True, help="the rupees the ledger may reach")
    parser.add_argument("--yes", action="store_true", help="really ask")
    parser.add_argument("--only", choices=(SHEET, CLOSED), help="only the questions that the sheet answers, or only those that must stay closed")
    parser.add_argument("--gate", action="store_true", help="the eighty questions about the story too, by the check alone")
    args = parser.parse_args(argv)
    if not args.yes:
        many = 4 * (len(OF_THE_BOOK) * (args.only != CLOSED) + len(MUST_STAY_CLOSED) * (args.only != SHEET))
        checks = 2 * len(COMES_LATER + HAS_BEEN_READ) * args.gate
        tell(f"{many} questions, about Rs {many * 0.09:.2f}, and {checks} checks, about Rs {checks * 0.02:.2f}. Nothing was sent: add --yes.")
        return 0
    client_from_environment(os.environ)
    before = json.loads((DATA / "gate.json").read_text(encoding="utf-8")) if args.gate else []

    async def walk():
        client, purse, night = AsyncSarvamAI(api_subscription_key=os.environ[KEY_NAME]), Purse(LEDGER, limit=args.limit), Night()
        file = DATA / f"about{'-' + args.only if args.only else ''}.json"

        def keep(rows, looks=()):
            file.write_text(json.dumps({"asked": rows, "story": looks}, ensure_ascii=False, indent=1), encoding="utf-8")

        rows = await _ask_all(client, purse, night, args.only, keep)
        _report(rows)
        looks = await _look_at_the_story(client, purse, night, before) if args.gate else []
        keep(rows, looks)
        if looks:
            _report_the_story(looks)

    return run_plainly(lambda: asyncio.run(walk()))


if __name__ == "__main__":
    sys.exit(main())
