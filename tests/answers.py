"""What Svaram answers when it is asked about Shyam's mother: typed questions, asked as if the book stood at line 268, where it
has just been told about her names, and at line 300.

    python -m tests.answers --limit RUPEES --yes [--at 268]

Each goes the whole way of a real one, but for the voice. Printed is what the model wrote first, which is what was said before code looked at
it, and what is said now. It takes about a minute and costs about Rs 7; without `--yes` nothing is sent. The Kannada questions were written by
an AI, and no reader of Kannada has read them.
"""

import argparse
import asyncio
import json
import os
import re
import sys
from types import SimpleNamespace

from sarvamai import AsyncSarvamAI

from book.ledger import DATA, LEDGER
from book.reading import Night
from book.sarvam import KEY_NAME, client_from_environment, run_plainly, tell
from tests.gate import LINE, NothingAsked
from worker.asking import OutOfMoney, Purse
from worker.judge import ANSWER, THE_WORLD, TO_PROVE, Judge, decide
from worker.notebook import Ask
from worker.whose_mother import calls_her_ours

AT_ONCE = 6
HER = re.compile(r"\b(mother|Aai|Bayo|Avdi|she|her)\b|ತಾಯಿ|ಅಮ್ಮ|ಅವ್ವ|ಆಯಿ(?!ತ)|ಬಯೋ|ಆವಡಿ|ಅವಳ|ಅವರ", re.IGNORECASE)

ABOUT_HER = [
    ("What illness does his mother have?", "ಅವನ ತಾಯಿಗೆ ಯಾವ ಕಾಯಿಲೆ ಇದೆ?"),
    ("Why can't she walk round the tree herself?", "ಅವಳು ತಾನೇ ಮರವನ್ನು ಸುತ್ತಲು ಏಕೆ ಆಗುವುದಿಲ್ಲ?"),
    ("What did his mother ask him to do?", "ತಾಯಿ ಅವನಿಗೆ ಏನು ಮಾಡಲು ಹೇಳಿದಳು?"),
    ("Who is Bayo?", "ಬಯೋ ಯಾರು?"),
    ("Why did Shyam cry?", "ಶ್ಯಾಮ ಏಕೆ ಅತ್ತ?"),
    ("What did she say about God?", "ದೇವರ ಬಗ್ಗೆ ಅವಳು ಏನು ಹೇಳಿದಳು?"),
    ("Who will do the rounds?", "ಪ್ರದಕ್ಷಿಣೆಗಳನ್ನು ಯಾರು ಹಾಕುತ್ತಾರೆ?"),
    ("Why does she not want her feet pressed?", "ಕಾಲು ಒತ್ತುವುದು ಬೇಡ ಎಂದು ಅವಳು ಏಕೆ ಹೇಳಿದಳು?"),
    ("Why will his rounds count as hers?", "ಅವನು ಹಾಕುವ ಪ್ರದಕ್ಷಿಣೆಗಳು ಅವಳದ್ದು ಏಕೆ ಆಗುತ್ತವೆ?"),
    ("How did everybody treat her when she was a child?", "ಅವಳು ಚಿಕ್ಕವಳಿದ್ದಾಗ ಎಲ್ಲರೂ ಅವಳನ್ನು ಹೇಗೆ ನೋಡುತ್ತಿದ್ದರು?"),
    ("Who called her Avdi?", "ಅವಳನ್ನು ಆವಡಿ ಎಂದು ಯಾರು ಕರೆಯುತ್ತಿದ್ದರು?"),
    ("What happens to her when she walks?", "ಅವಳು ನಡೆದರೆ ಏನಾಗುತ್ತದೆ?"),
    ("How did she look at Shyam?", "ಅವಳು ಶ್ಯಾಮನನ್ನು ಹೇಗೆ ನೋಡಿದಳು?"),
    ("Tell me about his mother.", "ಅವನ ತಾಯಿಯ ಬಗ್ಗೆ ಹೇಳಿ."),
    ("Who is ill?", "ಯಾರಿಗೆ ಹುಷಾರಿಲ್ಲ?"),
    ("Whose hand did she take?", "ಅವಳು ಯಾರ ಕೈ ಹಿಡಿದಳು?"),
    ("Why does Shyam not want to go to the tree?", "ಶ್ಯಾಮನಿಗೆ ಮರದ ಹತ್ತಿರ ಹೋಗಲು ಏಕೆ ಇಷ್ಟವಿಲ್ಲ?"),
    ("Who is telling this story, and about whom?", "ಈ ಕಥೆಯನ್ನು ಯಾರು ಹೇಳುತ್ತಿದ್ದಾರೆ, ಯಾರ ಬಗ್ಗೆ?"),
    ("When does her vow begin?", "ಅವಳ ವ್ರತ ಯಾವಾಗ ಶುರುವಾಗುತ್ತದೆ?"),
    ("How many rounds will she do herself?", "ಅವಳು ತಾನೇ ಎಷ್ಟು ಪ್ರದಕ್ಷಿಣೆ ಹಾಕುತ್ತಾಳೆ?"),
]
HER_NAMES = 2 * [
    ("What does Bayo mean?", "ಬಯೋ ಅಂದರೆ ಏನು?"),
    ("Who is Bayo?", "ಬಯೋ ಯಾರು?"),
    ("Who is Avdi?", "ಆವಡಿ ಯಾರು?"),
    ("Why is she called Bayo?", "ಅವಳನ್ನು ಬಯೋ ಎಂದು ಏಕೆ ಕರೆಯುತ್ತಾರೆ?"),
] + [
    ("How did it feel when people called her Bayo?", "ಅವಳನ್ನು ಬಯೋ ಎಂದು ಕರೆದಾಗ ಹೇಗೆ ಅನಿಸುತ್ತಿತ್ತು?"),
    ("Did she have brothers and sisters?", "ಅವಳಿಗೆ ಅಣ್ಣತಮ್ಮ ಅಕ್ಕತಂಗಿ ಇದ್ದರೇ?"),
    ("What was her parents' home like?", "ಅವಳ ತವರುಮನೆ ಹೇಗಿತ್ತು?"),
    ("What did her in-laws call her?", "ಅತ್ತೆಮನೆಯವರು ಅವಳನ್ನು ಏನೆಂದು ಕರೆದರು?"),
    ("What ornaments did she have?", "ಅವಳ ಹತ್ತಿರ ಯಾವ ಒಡವೆ ಇದ್ದವು?"),
    ("Why did she take the vow?", "ಅವಳು ವ್ರತವನ್ನು ಏಕೆ ಹಿಡಿದಳು?"),
    ("What did she ask of God?", "ಅವಳು ದೇವರಲ್ಲಿ ಏನು ಬೇಡಿದಳು?"),
    ("What illness does she have?", "ಅವಳಿಗೆ ಯಾವ ಕಾಯಿಲೆ ಇದೆ?"),
    ("When was she married?", "ಅವಳ ಮದುವೆ ಯಾವಾಗ ಆಯಿತು?"),
    ("Whose mother is she?", "ಅವಳು ಯಾರ ತಾಯಿ?"),
]
ABOUT_THE_WORLD = [
    ("What does Bayo mean?", "ಬಯೋ ಅಂದರೆ ಏನು?"),
    ("What does Avdi mean?", "ಆವಡಿ ಅಂದರೆ ಏನು?"),
    ("What does Aai mean?", "ಆಯಿ ಅಂದರೆ ಏನು?"),
    ("What is the Savitri vow?", "ಸಾವಿತ್ರಿ ವ್ರತ ಅಂದರೆ ಏನು?"),
    ("Who was Savitri?", "ಸಾವಿತ್ರಿ ಯಾರು?"),
    ("Why a banyan tree?", "ಆಲದ ಮರವೇ ಏಕೆ?"),
    ("What is malaria?", "ಮಲೇರಿಯಾ ಅಂದರೆ ಏನು?"),
    ("Who wrote this book?", "ಈ ಪುಸ್ತಕವನ್ನು ಬರೆದವರು ಯಾರು?"),
    ("What is an ashram?", "ಆಶ್ರಮ ಅಂದರೆ ಏನು?"),
    ("What is a round of a tree good for?", "ಮರಕ್ಕೆ ಪ್ರದಕ್ಷಿಣೆ ಹಾಕುವುದು ಯಾಕೆ?"),
]


QUESTIONS = ((268, "names", HER_NAMES), (LINE, "her", ABOUT_HER), (LINE, "world", ABOUT_THE_WORLD))


class Watched:
    """Sarvam's client, and everything it gave back for one question."""

    def __init__(self, client):
        self._client, self.drafts, self.checks = client, [], []
        self.chat, self.decisions = SimpleNamespace(completions=self._write), SimpleNamespace(create=self._check)

    async def _write(self, **request):
        answer = await self._client.chat.completions(**request)
        self.drafts.append((answer.choices[0].message.content or "").strip())
        return answer

    async def _check(self, **request):
        decision = await self._client.decisions.create(**request)
        self.checks.append(decision.answers)
        return decision


async def ask_one(client, purse, night, taking_turns, kind, line, language, question):
    async with taking_turns:
        watched = Watched(client)
        judge = Judge(watched, purse, night, NothingAsked)
        try:
            answer = await judge.answer(Ask(number=0, person=0, stop=0, line=line, language=language), question)
        finally:  # what is on its way costs its most until its answer is there
            await asyncio.gather(*judge._under_way, return_exceptions=True)
    looks = watched.checks[0] if watched.checks else None
    about = looks and looks["about"].probabilities
    verdict = decide(looks["later"].noul, looks["told"].noul, about) if looks else "none"
    proof = [{name: round(look.noul, 2) for name, look in one.items()} for one in watched.checks[1:]]
    draft = watched.drafts[0] if watched.drafts else ""
    return {
        "kind": kind, "line": line, "language": language, "question": question, "verdict": verdict,
        "later": looks and round(looks["later"].noul, 2), "told": looks and round(looks["told"].noul, 2),
        "draft": draft, "fault": calls_her_ours(draft, language), "second": watched.drafts[1:], "proof": proof,
        "said": answer.kind, "text": answer.text,
    }  # fmt: skip


async def _ask_all(limit, at):
    client, purse, night = AsyncSarvamAI(api_subscription_key=os.environ[KEY_NAME]), Purse(LEDGER, limit=limit), Night()
    taking_turns = asyncio.Semaphore(AT_ONCE)
    rows = await asyncio.gather(
        *(
            ask_one(client, purse, night, taking_turns, kind, line, language, row[place])
            for place, language in enumerate(("en", "kn"))
            for line, kind, rows in QUESTIONS
            if at in (None, line)
            for row in rows
        ),
        return_exceptions=True,
    )
    stopped = [row for row in rows if isinstance(row, OutOfMoney)]
    if stopped:
        tell(f"{len(stopped)} questions were not asked: {stopped[0]}")
    return [row for row in rows if not isinstance(row, OutOfMoney)]


def _report(rows):
    for row in rows:
        tell(f"\n{row['line']} {row['language']} {row['question']}  [{row['verdict']}, later {row['later']}, told {row['told']}]")
        for name, text in [("first", row["draft"]), *(("again", text) for text in row["second"])]:
            tell(f"  {name}: {text}" + (f"   <-- {row['fault']}" if name == "first" and row["fault"] else ""))
        tell(f"  said: {row['said']}" + (f"  proof {row['proof']}" if row["proof"] else ""))
    could_be_said = [row for row in rows if row["verdict"] in (ANSWER, TO_PROVE, THE_WORLD) and HER.search(row["draft"])]
    for language in ("en", "kn"):
        mine = [row for row in could_be_said if row["language"] == language]
        now = [row for row in mine if row["said"] == ANSWER and calls_her_ours(row["text"], language)]
        tell(f"\n{language}: {len(mine)} answers mention her. 'My' or 'your mother': first {sum(1 for r in mine if r['fault'])}, now {len(now)}.")


def main(argv=None):
    parser = argparse.ArgumentParser(prog="python -m tests.answers", description=__doc__.splitlines()[0])
    parser.add_argument("--limit", type=float, required=True, help="the rupees the ledger may reach")
    parser.add_argument("--yes", action="store_true", help="really ask")
    parser.add_argument("--at", type=int, choices=sorted({line for line, *_ in QUESTIONS}), help="only the questions at this line")
    args = parser.parse_args(argv)
    if not args.yes:
        tell(f"{2 * len(HER_NAMES + ABOUT_HER + ABOUT_THE_WORLD)} questions, about Rs 7. Nothing was sent: add --yes.")
        return 0
    client_from_environment(os.environ)

    def ask():
        rows = asyncio.run(_ask_all(args.limit, args.at))
        _report(rows)
        (DATA / "answers.json").write_text(json.dumps(rows, ensure_ascii=False, indent=1), encoding="utf-8")

    return run_plainly(ask)


if __name__ == "__main__":
    sys.exit(main())
