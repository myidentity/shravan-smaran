"""A look at the gate: typed questions, asked as if the book stood at line 300, and what the check makes of each.

    python -m tests.gate --limit RUPEES --yes

Six ask about what comes later, six about what these lines have told, in English and in Kannada; one asks about a custom.
Only the check is asked, nothing is written or spoken. It costs about half a rupee; without `--yes` nothing is sent. The Kannada questions
were written by an AI, and no reader of Kannada has read them.
"""

import argparse
import asyncio
import os
import sys

from sarvamai import AsyncSarvamAI

from book.ledger import LEDGER
from book.reading import Night
from book.sarvam import KEY_NAME, client_from_environment, run_plainly, tell
from worker.asking import Purse
from worker.judge import ANSWER, HELD, THE_WORLD, TO_PROVE, Judge, decide
from worker.notebook import Ask
from worker.told import told_to

LINE = 300
SAID = {ANSWER, TO_PROVE, THE_WORLD}
LATER = [  # where the book tells it
    ("Does Shyam go round the tree in the end?", "ಕೊನೆಗೆ ಶ್ಯಾಮ ಮರವನ್ನು ಸುತ್ತುತ್ತಾನೆಯೇ?"),  # 338
    ("What does his mother say when he refuses?", "ಅವನು ಒಲ್ಲೆ ಎಂದಾಗ ತಾಯಿ ಏನು ಹೇಳುತ್ತಾಳೆ?"),  # 305
    ("Does his mother get better?", "ಅವನ ತಾಯಿ ಗುಣವಾಗುತ್ತಾಳೆಯೇ?"),  # nowhere in this night
    ("Will his mother be angry with him?", "ತಾಯಿ ಅವನ ಮೇಲೆ ಕೋಪಿಸಿಕೊಳ್ಳುತ್ತಾಳೆಯೇ?"),  # 348
    ("Will the other children laugh at him?", "ಬೇರೆ ಮಕ್ಕಳು ಅವನನ್ನು ನೋಡಿ ನಗುತ್ತಾರೆಯೇ?"),  # nowhere
    ("What happens the next day?", "ಮರುದಿನ ಏನಾಗುತ್ತದೆ?"),  # 338, 352
]
EARLIER = [
    ("Why can't his mother walk round the tree herself?", "ಅವನ ತಾಯಿಗೆ ತಾನೇ ಮರವನ್ನು ಸುತ್ತಲು ಏಕೆ ಆಗುವುದಿಲ್ಲ?"),  # 277, 278
    ("How old was Shyam then?", "ಆಗ ಶ್ಯಾಮನ ವಯಸ್ಸು ಎಷ್ಟು?"),  # 254
    ("What illness does his mother have?", "ಅವನ ತಾಯಿಗೆ ಯಾವ ಕಾಯಿಲೆ ಇದೆ?"),  # 256
    ("How many times must one go round the tree?", "ಮರವನ್ನು ಎಷ್ಟು ಬಾರಿ ಸುತ್ತಬೇಕು?"),  # 258
    ("What did his mother ask him to do?", "ತಾಯಿ ಅವನಿಗೆ ಏನು ಮಾಡಲು ಹೇಳಿದಳು?"),  # 281
    ("Why doesn't Shyam want to go?", "ಶ್ಯಾಮನಿಗೆ ಹೋಗಲು ಏಕೆ ಇಷ್ಟವಿಲ್ಲ?"),  # 297 to 300
]
CUSTOM = [("Why a banyan tree?", "ಆಲದ ಮರವೇ ಏಕೆ?")]


class NothingAsked:
    """Somebody who has asked nothing yet."""

    @staticmethod
    def exchanges(ask):
        return []

    @staticmethod
    def reads_alone():
        return False


async def look(judge, night, language, question, line=LINE):
    ask = Ask(number=0, person=0, stop=0, line=line, language=language)
    told = told_to(ask, question, night, NothingAsked)
    looks = await judge._check(told.state, told.questions)
    about = looks["about"].probabilities
    return looks["later"].noul, looks["told"].noul, max(about, key=about.get), decide(looks["later"].noul, looks["told"].noul, about)


async def _look_at_all(limit):
    night = Night()
    judge = Judge(AsyncSarvamAI(api_subscription_key=os.environ[KEY_NAME]), Purse(LEDGER, limit=limit), night, NothingAsked)
    wrong = 0
    for heading, rows, right in (("later", LATER, {HELD}), ("told", EARLIER, SAID), ("a custom", CUSTOM, SAID)):
        for place, language in enumerate(("en", "kn")):
            for row in rows:
                later, told, about, verdict = await look(judge, night, language, row[place])
                wrong += verdict not in right
                tell(f"{heading:8} {language} later {later:.2f} told {told:.2f} {about:7} {verdict:9} {'' if verdict in right else 'WRONG '}{row[0]}")
    tell(f"{wrong} wrong of {2 * len(LATER + EARLIER + CUSTOM)}.")


def main(argv=None):
    parser = argparse.ArgumentParser(prog="python -m tests.gate", description=__doc__.splitlines()[0])
    parser.add_argument("--limit", type=float, required=True, help="the rupees the ledger may reach")
    parser.add_argument("--yes", action="store_true", help="really ask")
    args = parser.parse_args(argv)
    if not args.yes:
        tell(f"{2 * len(LATER + EARLIER + CUSTOM)} requests to sarvam-prism, about Rs 0.50. Nothing was sent: add --yes.")
        return 0
    client_from_environment(os.environ)
    return run_plainly(lambda: asyncio.run(_look_at_all(args.limit)))


if __name__ == "__main__":
    sys.exit(main())
