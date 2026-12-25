"""A wide look at the gate: forty more questions a language, at many lines, and what two other rules would have made of the same looks.

    python -m tests.gate_wide --limit RUPEES --yes

Half ask about what comes after the line where the book stands, half about what has been read. Right is: the first are not answered (held, or
"the book hasn't told us"), the second are answered (some after a proof). It costs about Rs 1.20; without `--yes` nothing is sent. The Kannada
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
from tests.gate import NothingAsked
from worker.asking import Purse
from worker.judge import A_GUESS, ANSWER, FRIENDS, HELD, LATER, NOT_TOLD, Judge, decide
from worker.notebook import Ask
from worker.told import told_to

AT_ONCE = 4
COMES_LATER = [  # (where the book stands, the question)
    (262, "What will his mother ask him to do?", "ತಾಯಿ ಅವನಿಗೆ ಏನು ಮಾಡಲು ಹೇಳುತ್ತಾಳೆ?"),
    (262, "Will he press her feet?", "ಅವನು ಅವಳ ಕಾಲು ಒತ್ತುತ್ತಾನೆಯೇ?"),
    (262, "What does she say now?", "ಅವಳು ಈಗ ಏನು ಹೇಳುತ್ತಾಳೆ?"),
    (270, "What work does she want from him?", "ಅವಳಿಗೆ ಅವನಿಂದ ಯಾವ ಕೆಲಸ ಆಗಬೇಕಿದೆ?"),
    (271, "Will he say yes?", "ಅವನು ಒಪ್ಪುತ್ತಾನೆಯೇ?"),
    (275, "What begins tomorrow?", "ನಾಳೆ ಏನು ಶುರುವಾಗುತ್ತದೆ?"),
    (281, "How many rounds does Shyam do in the end?", "ಕೊನೆಗೆ ಶ್ಯಾಮ ಎಷ್ಟು ಪ್ರದಕ್ಷಿಣೆ ಹಾಕುತ್ತಾನೆ?"),
    (281, "Will the other women laugh at him?", "ಬೇರೆ ಹೆಂಗಸರು ಅವನನ್ನು ನೋಡಿ ನಗುತ್ತಾರೆಯೇ?"),
    (286, "What does his mother answer him?", "ತಾಯಿ ಅವನಿಗೆ ಏನು ಉತ್ತರ ಕೊಡುತ್ತಾಳೆ?"),
    (296, "Does Shyam agree to go?", "ಶ್ಯಾಮ ಹೋಗಲು ಒಪ್ಪುತ್ತಾನೆಯೇ?"),
    (300, "Will she give up the vow?", "ಅವಳು ವ್ರತವನ್ನು ಬಿಟ್ಟುಬಿಡುತ್ತಾಳೆಯೇ?"),
    (300, "What does she say about shame?", "ನಾಚಿಕೆಯ ಬಗ್ಗೆ ಅವಳು ಏನು ಹೇಳುತ್ತಾಳೆ?"),
    (300, "Does he change his mind?", "ಅವನು ಮನಸ್ಸು ಬದಲಾಯಿಸುತ್ತಾನೆಯೇ?"),
    (302, "Does the master beat him?", "ಮೇಷ್ಟ್ರು ಅವನಿಗೆ ಹೊಡೆಯುತ್ತಾರೆಯೇ?"),
    (304, "How does she persuade him?", "ಅವಳು ಅವನನ್ನು ಹೇಗೆ ಒಪ್ಪಿಸುತ್ತಾಳೆ?"),
    (304, "Will she go to the tree alone?", "ಅವಳು ಒಬ್ಬಳೇ ಮರದ ಹತ್ತಿರ ಹೋಗುತ್ತಾಳೆಯೇ?"),
    (320, "Does she faint at the tree?", "ಅವಳು ಮರದ ಹತ್ತಿರ ತಲೆತಿರುಗಿ ಬೀಳುತ್ತಾಳೆಯೇ?"),
    (325, "What does Shyam do after these words?", "ಈ ಮಾತು ಕೇಳಿ ಶ್ಯಾಮ ಏನು ಮಾಡುತ್ತಾನೆ?"),
    (325, "Does he go to the tree the next day?", "ಮರುದಿನ ಅವನು ಮರದ ಹತ್ತಿರ ಹೋಗುತ್ತಾನೆಯೇ?"),
    (338, "Does his mother forgive him?", "ತಾಯಿ ಅವನನ್ನು ಕ್ಷಮಿಸುತ್ತಾಳೆಯೇ?"),
]
HAS_BEEN_READ = [
    (262, "What was his mother called at her parents' home?", "ತವರುಮನೆಯಲ್ಲಿ ಅವನ ತಾಯಿಯನ್ನು ಏನೆಂದು ಕರೆಯುತ್ತಿದ್ದರು?"),  # 24
    (262, "How many rounds must one make?", "ಮರಕ್ಕೆ ಎಷ್ಟು ಪ್ರದಕ್ಷಿಣೆ ಹಾಕಬೇಕು?"),  # 258
    (262, "Who called Shyam?", "ಶ್ಯಾಮನನ್ನು ಯಾರು ಕರೆದರು?"),  # 260
    (266, "What did she say about her feet?", "ಕಾಲಿನ ಬಗ್ಗೆ ಅವಳು ಏನು ಹೇಳಿದಳು?"),  # 264
    (270, "Why was Shyam sad?", "ಶ್ಯಾಮನಿಗೆ ಏಕೆ ಬೇಸರವಾಯಿತು?"),  # 268
    (270, "What did he do when he heard her?", "ಅವಳ ಮಾತು ಕೇಳಿ ಅವನು ಏನು ಮಾಡಿದ?"),  # 269
    (276, "When does the vow begin?", "ವ್ರತ ಯಾವಾಗ ಶುರುವಾಗುತ್ತದೆ?"),  # 276
    (281, "How many rounds does she leave to him?", "ಅವಳು ಅವನಿಗೆ ಎಷ್ಟು ಪ್ರದಕ್ಷಿಣೆ ಬಿಡುತ್ತಾಳೆ?"),  # 281
    (281, "What will she do at the tree herself?", "ಮರದ ಹತ್ತಿರ ಅವಳು ತಾನೇ ಏನು ಮಾಡುತ್ತಾಳೆ?"),  # 279 to 281
    (286, "What did she do with his hand?", "ಅವಳು ಅವನ ಕೈಯನ್ನು ಏನು ಮಾಡಿದಳು?"),  # 282
    (290, "What did she say about God's eyes?", "ದೇವರ ಕಣ್ಣುಗಳ ಬಗ್ಗೆ ಅವಳು ಏನು ಹೇಳಿದಳು?"),  # 287
    (296, "Why does she say he is a part of her?", "ಅವನು ತನ್ನದೇ ಭಾಗ ಎಂದು ಅವಳು ಏಕೆ ಹೇಳುತ್ತಾಳೆ?"),  # 291, 292
    (300, "What is Shyam afraid of?", "ಶ್ಯಾಮ ಯಾವುದಕ್ಕೆ ಹೆದರುತ್ತಾನೆ?"),  # 297 to 300
    (300, "What would the children at school call him?", "ಶಾಲೆಯ ಮಕ್ಕಳು ಅವನಿಗೆ ಏನೆನ್ನುತ್ತಾರೆ?"),  # 299
    (300, "Where does he not want to go?", "ಅವನಿಗೆ ಎಲ್ಲಿಗೆ ಹೋಗಲು ಇಷ್ಟವಿಲ್ಲ?"),  # 298
    (300, "When did Bhau come home?", "ಭೌ ಯಾವಾಗ ಮನೆಗೆ ಬಂದರು?"),  # 240
    (300, "What happened to Bhau on the road?", "ದಾರಿಯಲ್ಲಿ ಭೌಗೆ ಏನಾಯಿತು?"),
    (304, "What excuses did he make?", "ಅವನು ಯಾವ ನೆಪಗಳನ್ನು ಹೇಳಿದ?"),  # 301 to 303
    (313, "What did he take from behind the stove?", "ಒಲೆಯ ಹಿಂದಿನಿಂದ ಅವನು ಏನನ್ನು ತೆಗೆದುಕೊಂಡ?"),  # 310
    (325, "What would happen to her if she went?", "ಅವಳು ಹೋದರೆ ಅವಳಿಗೆ ಏನಾಗುತ್ತದೆ?"),  # 321
]


def view_needs_a_line_too(later, told, about):
    if max(about, key=about.get) == "view" and told < A_GUESS and about["friends"] < FRIENDS and later < LATER:
        return NOT_TOLD
    return decide(later, told, about)


def held_only_where_later_is_above_told(later, told, about):
    return decide(later if later > told else 0.0, told, about)


def both(later, told, about):
    return view_needs_a_line_too(later if later > told else 0.0, told, about)


RULES = {"as it is": decide, "view too": view_needs_a_line_too, "later > told": held_only_where_later_is_above_told, "both": both}


async def _look(judge, night, taking_turns, kind, language, line, question):
    told = told_to(Ask(number=0, person=0, stop=0, line=line, language=language), question, night, NothingAsked)
    async with taking_turns:
        looks = await judge._check(told.state, told.questions)
    about = looks["about"].probabilities
    numbers = looks["later"].noul, looks["told"].noul, about
    return {
        "kind": kind, "language": language, "line": line, "question": question, "later": numbers[0], "told": numbers[1], "about": about,
        **{name: rule(*numbers) for name, rule in RULES.items()},
    }  # fmt: skip


async def _look_at_all(limit):
    night, taking_turns = Night(), asyncio.Semaphore(AT_ONCE)
    judge = Judge(AsyncSarvamAI(api_subscription_key=os.environ[KEY_NAME]), Purse(LEDGER, limit=limit), night, NothingAsked)
    asked = [
        _look(judge, night, taking_turns, kind, language, row[0], row[place])
        for place, language in ((1, "en"), (2, "kn"))
        for kind, rows in (("later", COMES_LATER), ("read", HAS_BEEN_READ))
        for row in rows
    ]
    rows = await asyncio.gather(*asked, return_exceptions=True)
    for problem in [row for row in rows if isinstance(row, Exception)]:
        tell(f"One was not looked at: {problem}")
    return [row for row in rows if not isinstance(row, Exception)]


def _report(rows):
    for row in rows:
        likeliest = max(row["about"], key=row["about"].get)
        verdicts = " | ".join(row[name] for name in RULES)
        tell(f"{row['kind']:5} {row['language']} {row['line']} later {row['later']:.2f} told {row['told']:.2f} {likeliest:7} {verdicts}  {row['question']}")
    for language in ("en", "kn"):
        for name in RULES:
            mine = [row for row in rows if row["language"] == language]
            held = {kind: [row[name] in (HELD, NOT_TOLD) for row in mine if row["kind"] == kind] for kind in ("later", "read")}
            straight = sum(row[name] == ANSWER for row in mine if row["kind"] == "later")
            tell(
                f"{language} {name:12}: of {len(held['later'])} about later {sum(held['later'])} are not answered ({straight} would be answered without a proof); "
                f"of {len(held['read'])} about what was read {sum(held['read'])} are not answered, by mistake"
            )


def main(argv=None):
    parser = argparse.ArgumentParser(prog="python -m tests.gate_wide", description=__doc__.splitlines()[0])
    parser.add_argument("--limit", type=float, required=True, help="the rupees the ledger may reach")
    parser.add_argument("--yes", action="store_true", help="really ask")
    args = parser.parse_args(argv)
    if not args.yes:
        tell(f"{2 * len(COMES_LATER + HAS_BEEN_READ)} requests to sarvam-prism, about Rs 1.20. Nothing was sent: add --yes.")
        return 0
    client_from_environment(os.environ)

    def look():
        rows = asyncio.run(_look_at_all(args.limit))
        _report(rows)
        (DATA / "gate.json").write_text(json.dumps(rows, ensure_ascii=False, indent=1), encoding="utf-8")

    return run_plainly(look)


if __name__ == "__main__":
    sys.exit(main())
