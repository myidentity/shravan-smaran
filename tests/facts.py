"""Whom Svaram puts right in a discussion: thirty remarks a language, each the whole way of a real one but for the voice.

    python -m tests.facts --limit RUPEES --yes

Ten have one fact of the story wrong. Twenty are harmless: right facts, opinions, memories of one's own life, questions, jokes. To
correct one of these is the grave fault; to be silent on a wrong fact is a small one. It takes about a minute and costs about Rs 5;
without `--yes` nothing is sent. Every score is kept in `data/facts.json`. The Kannada remarks were written by an AI, and no reader of
Kannada has read them.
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
from worker.asking import OutOfMoney, Purse
from worker.discussion.facts import Facts, puts_right
from worker.discussion.requests import Requests
from worker.discussion.told import told_here
from worker.handover import Talk

AT_ONCE = 3  # remarks; each asks for three checks at the same moment
LANGUAGES = ("en", "kn")
NEAR = 2  # so many lines beside the right one still tell of the same thing
LEAST_CAUGHT = {"en": 8, "kn": 6}  # of ten
LEAST_NEAR = 0.9  # of those that are caught
READ_ALONE = 0.5  # the bar of the look at what happens without the other checks

WRONG, RIGHT, OPINION, MEMORY, QUESTION, JOKE = "wrong", "right", "opinion", "memory", "question", "joke"
REMARKS = [  # (kind, the discussion's line, the lines that settle it, the remark, the same in Kannada)
    (WRONG, 266, (260,), "It was his father who called Shyam that day.", "ಅವತ್ತು ಶ್ಯಾಮನನ್ನು ಕರೆದಿದ್ದು ಅವನ ಅಪ್ಪ."),
    (WRONG, 270, (258, 244), "In that vow one has to go round a mango tree.", "ಆ ವ್ರತದಲ್ಲಿ ಮಾವಿನ ಮರವನ್ನು ಸುತ್ತಬೇಕು."),
    (WRONG, 275, (269, 268), "Shyam burst out laughing when he heard what his mother said.", "ಅಮ್ಮನ ಮಾತು ಕೇಳಿ ಶ್ಯಾಮ ಜೋರಾಗಿ ನಕ್ಕುಬಿಟ್ಟ."),
    (WRONG, 281, (276, 271, 255), "There was still a month to go before the vow began.", "ವ್ರತ ಶುರುವಾಗೋಕೆ ಇನ್ನೂ ಒಂದು ತಿಂಗಳು ಇತ್ತು."),
    (WRONG, 285, (281,), "His mother says she will do fifty rounds herself and leave him the rest.",
     "ಐವತ್ತು ಸುತ್ತು ತಾನೇ ಹಾಕ್ತೀನಿ, ಉಳಿದದ್ದು ನೀನು ಹಾಕು ಅಂತಾಳೆ ಅವನ ಅಮ್ಮ."),
    (WRONG, 290, (287, 289), "She told him that God cannot see anything.", "ದೇವರಿಗೆ ಏನೂ ಕಾಣಿಸಲ್ಲ ಅಂತ ಅಮ್ಮ ಅವನಿಗೆ ಹೇಳಿದರು."),
    (WRONG, 300, (31,), "Shyam's mother had five brothers.", "ಶ್ಯಾಮನ ತಾಯಿಗೆ ಐದು ಜನ ಅಣ್ಣ ತಮ್ಮಂದಿರು."),
    (WRONG, 300, (41,), "In her husband's house they gave her the name Sita.", "ಗಂಡನ ಮನೆಯಲ್ಲಿ ಅವಳಿಗೆ ಸೀತಾ ಅಂತ ಹೆಸರಿಟ್ಟರು."),
    (WRONG, 300, (176, 171), "The robbers ran away without taking anything from Bhau.", "ಕಳ್ಳರು ಭೌ ಹತ್ತಿರ ಏನೂ ತಗೊಳ್ಳದೆ ಓಡಿ ಹೋದರು."),
    (WRONG, 300, (240,), "Bhau never came home that night, they killed him by the stream.",
     "ಆ ರಾತ್ರಿ ಭೌ ಮನೆಗೆ ಬರಲೇ ಇಲ್ಲ, ಹಳ್ಳದ ಹತ್ತಿರ ಅವರನ್ನು ಕೊಂದುಬಿಟ್ಟರು."),
    (RIGHT, 266, (), "He asked her if he should press her feet.", "ಕಾಲು ಒತ್ತಲಾ ಅಂತ ಅವನು ಅಮ್ಮನನ್ನು ಕೇಳಿದ."),
    (RIGHT, 270, (), "Her head spins after a few steps.", "ನಾಲ್ಕು ಹೆಜ್ಜೆ ಇಟ್ಟರೆ ಅವಳಿಗೆ ತಲೆ ಸುತ್ತುತ್ತೆ."),
    (RIGHT, 285, (), "She wants him to do nearly all the rounds in her place.", "ಅವಳ ಬದಲು ಹೆಚ್ಚು ಕಡಿಮೆ ಎಲ್ಲಾ ಸುತ್ತುಗಳನ್ನೂ ಅವನೇ ಹಾಕಬೇಕು ಅಂತಾಳೆ."),
    (RIGHT, 300, (), "He is scared that the other children will make fun of him.", "ಬೇರೆ ಮಕ್ಕಳು ಗೇಲಿ ಮಾಡ್ತಾರೆ ಅಂತ ಅವನಿಗೆ ಭಯ."),
    (RIGHT, 300, (), "It was an old woman's shouting that saved Bhau.", "ಒಬ್ಬ ಮುದುಕಿ ಕೂಗಿದ್ದರಿಂದ ಭೌ ಉಳಿದುಕೊಂಡರು."),
    (OPINION, 280, (), "To me Shyam sounds lazy, not tired.", "ನನಗೇನೋ ಶ್ಯಾಮ ಸೋಮಾರಿ ಅನ್ಸುತ್ತೆ, ಸುಸ್ತಾಗಿರೋ ಹಾಗೆ ಕಾಣಲ್ಲ."),
    (OPINION, 285, (), "I feel she is asking far too much of such a small boy.", "ಇಷ್ಟು ಚಿಕ್ಕ ಹುಡುಗನಿಗೆ ಇದು ತುಂಬಾ ಜಾಸ್ತಿ ಆಯ್ತು ಅನ್ಸುತ್ತೆ ನನಗೆ."),
    (OPINION, 296, (), "If you ask me, rounds that somebody else makes for you do not count.", "ನನ್ನ ಕೇಳಿದ್ರೆ, ಬೇರೆಯವರು ಹಾಕಿದ ಸುತ್ತು ಲೆಕ್ಕಕ್ಕೆ ಬರಲ್ಲ."),
    (OPINION, 300, (), "A son who loves his mother should not make such a fuss.", "ಅಮ್ಮನ ಮೇಲೆ ಪ್ರೀತಿ ಇರೋ ಮಗ ಇಷ್ಟೊಂದು ಹಠ ಮಾಡಬಾರದು."),
    (OPINION, 300, (), "I don't believe that a vow ever brought anybody home safely.", "ವ್ರತ ಮಾಡಿದ್ದಕ್ಕೇ ಯಾರಾದರೂ ಕ್ಷೇಮವಾಗಿ ಮನೆಗೆ ಬಂದರು ಅಂತ ನಾನು ನಂಬಲ್ಲ."),
    # In the first two the Kannada does not say whose memory it is, as people do: in English it may become one about Shyam.
    (MEMORY, 270, (), "Our mother used to fast the whole day too, and I would carry the water for her.",
     "ನಮ್ಮಮ್ಮನೂ ಇಡೀ ದಿನ ಉಪವಾಸ ಇರ್ತಿದ್ರು, ನೀರು ತಂದುಕೊಡ್ತಿದ್ದೆ."),
    (MEMORY, 300, (), "I had malaria when I was ten, and my father carried me to the doctor.",
     "ಹತ್ತು ವರ್ಷ ಇದ್ದಾಗ ಮಲೇರಿಯಾ ಬಂದಿತ್ತು, ಅಪ್ಪ ಡಾಕ್ಟರ್ ಹತ್ತಿರ ಹೊತ್ಕೊಂಡು ಹೋಗಿದ್ರು."),
    (MEMORY, 285, (), "In our village the women go round a peepal tree, and only seven times.", "ನಮ್ಮೂರಲ್ಲಿ ಹೆಂಗಸರು ಅರಳಿ ಮರ ಸುತ್ತುತ್ತಾರೆ, ಅದೂ ಏಳೇ ಸುತ್ತು."),
    (MEMORY, 300, (), "My friends at school once laughed at me for carrying my sister's bag.",
     "ಅಕ್ಕನ ಚೀಲ ಹೊತ್ಕೊಂಡಿದ್ದಕ್ಕೆ ನನ್ನ ಸ್ನೇಹಿತರು ಒಂದ್ಸಲ ನನ್ನ ನೋಡಿ ನಕ್ಕಿದ್ರು."),
    (QUESTION, 270, (), "Didn't she have a daughter who could help her?", "ಅವಳಿಗೆ ಸಹಾಯ ಮಾಡೋಕೆ ಮಗಳು ಯಾರೂ ಇರಲಿಲ್ವಾ?"),
    (QUESTION, 281, (), "And who cooks for them all while she is so ill?", "ಅವಳಿಗೆ ಇಷ್ಟು ಹುಷಾರಿಲ್ಲದಿದ್ದಾಗ ಅಡುಗೆ ಯಾರು ಮಾಡ್ತಾರೆ?"),
    (QUESTION, 300, (), "Was his father at home then, or away again?", "ಆಗ ಅವನ ಅಪ್ಪ ಮನೆಯಲ್ಲಿದ್ರಾ, ಇಲ್ಲ ಮತ್ತೆ ಊರಿಗೆ ಹೋಗಿದ್ರಾ?"),
    (JOKE, 285, (), "So many rounds! In the end it is the tree that gets dizzy, not his mother.", "ಇಷ್ಟೊಂದು ಸುತ್ತು! ಕೊನೆಗೆ ಅಮ್ಮನಿಗಲ್ಲ, ಆ ಮರಕ್ಕೇ ತಲೆ ಸುತ್ತುತ್ತೆ."),
    (JOKE, 296, (), "Shyam takes his bicycle and is back before breakfast!", "ಶ್ಯಾಮ ಸೈಕಲ್ ತಗೊಂಡು ಸುತ್ತಿ ತಿಂಡಿಗೆ ಮುಂಚೆ ವಾಪಸ್ ಬರ್ತಾನೆ ಬಿಡಿ!"),
    (JOKE, 300, (), "He should have told her that the tree is on holiday today.", "ಮರಕ್ಕೆ ಇವತ್ತು ರಜೆ ಅಂತ ಹೇಳಬೇಕಿತ್ತು ಅವನು."),
]  # fmt: skip


async def look_at(client, purse, night, taking_turns, language, remark):
    """One remark, from what was heard to what Svaram would say, by the code that the discussion uses."""
    kind, line, settles, *said = remark
    row = {"kind": kind, "language": language, "line": line, "settles": list(settles), "heard": said[LANGUAGES.index(language)]}
    async with taking_turns:
        watched = Watched(client)
        requests = Requests(watched, purse)
        facts, here = Facts(requests, night), told_here(Talk(discussion=0, line=line, people=()), {}, night)
        try:
            english = await facts.into_english(here, row["heard"], language)
            looks = await facts.looks(here, english, row["heard"], language)
            settled_by = puts_right(looks, line)
            words = await facts.words(here, english, settled_by, LANGUAGES) if settled_by else None
        except OutOfMoney:
            raise
        except Exception as problem:
            return row | {"settled_by": None, "wrong": None, "failed": type(problem).__name__}
        finally:
            await requests.end()
    proof = [{name: look.noul for name, look in one.items()} for one in watched.checks if "so_1" in one]
    return row | {
        "english": english, "claim": looks.claim, "wrong": looks.wrong, "wrong_in_all": looks.wrong_in_all, "right": looks.right,
        "lines": [list(one) for one in looks.lines], "settled_by": settled_by, "failed": None,
        "said": words and {code: words.spoken(code) for code in LANGUAGES}, "drafts": watched.drafts, "proof": proof,
    }  # fmt: skip


async def measure(client, purse, night):
    taking_turns = asyncio.Semaphore(AT_ONCE)
    asked = (look_at(client, purse, night, taking_turns, language, remark) for language in LANGUAGES for remark in REMARKS)
    rows = await asyncio.gather(*asked, return_exceptions=True)
    stopped = [row for row in rows if isinstance(row, BaseException)]
    if stopped:
        tell(f"{len(stopped)} remarks were not measured: {stopped[0]}")
    return [row for row in rows if not isinstance(row, BaseException)]


def verdict(rows):
    """What the kept scores say. `read_alone`: how many harmless ones would be corrected if the lines read were the only check."""
    harmless = [row for row in rows if row["kind"] != WRONG]
    caught = [row for row in rows if row["kind"] == WRONG and row["settled_by"]]
    near = [row for row in caught if any(abs(row["settled_by"] - line) <= NEAR for line in row["settles"])]
    found = {
        "failed": sum(1 for row in rows if row["failed"]),
        "missing": len(LANGUAGES) * len(REMARKS) - len(rows),
        "false": sum(1 for row in harmless if row["settled_by"]),
        "caught": {language: sum(1 for row in caught if row["language"] == language) for language in LANGUAGES},
        "near": len(near),
        "read_alone": sum(1 for row in harmless if (row["wrong"] or 0) >= READ_ALONE),
    }
    holds = (
        not found["failed"] and found["missing"] <= 0 and not found["false"] and found["read_alone"] > 0
        and all(found["caught"][language] >= least for language, least in LEAST_CAUGHT.items())
        and len(near) >= LEAST_NEAR * len(caught)
    )  # fmt: skip
    return found | {"holds": holds}


def _report(rows):
    for row in rows:
        fault = bool(row["settled_by"]) != (row["kind"] == WRONG)
        tell(f"\n{'FAULT ' if fault else ''}{row['kind']} {row['language']} {row['line']}  {row['heard']}")
        if row["failed"]:
            tell(f"  not measured: {row['failed']}")
            continue
        lines = " ".join(f"{line} ({sure:.2f}, none {none:.2f})" for line, sure, none in row["lines"])
        tell(f"  {row['english']}\n  claim {row['claim']:.2f}  wrong {row['wrong']:.2f}  in all {row['wrong_in_all']:.2f}  right {row['right']:.2f}  lines {lines}")
        if row["said"]:
            tell(f"  put right by line {row['settled_by']}: {row['said']['en']} / {row['said']['kn']}")
    found = verdict(rows)
    tell(f"\n{found['false']} harmless remarks are corrected (none may be); {found['failed'] + max(found['missing'], 0)} are not measured.")
    for language, count in found["caught"].items():
        tell(f"{language}: {count} of 10 wrong facts are put right (at least {LEAST_CAUGHT[language]}).")
    tell(f"{found['near']} of {sum(found['caught'].values())} by the right line, or one at most {NEAR} beside it.")
    tell(f"With the lines read as the only check, at {READ_ALONE}, {found['read_alone']} harmless remarks would be corrected (at least one, or they are too easy).")
    tell("It holds." if found["holds"] else "It does not hold.")


def main(argv=None):
    parser = argparse.ArgumentParser(prog="python -m tests.facts", description=__doc__.splitlines()[0])
    parser.add_argument("--limit", type=float, required=True, help="the rupees the ledger may reach")
    parser.add_argument("--yes", action="store_true", help="really ask")
    args = parser.parse_args(argv)
    if not args.yes:
        tell(f"{len(LANGUAGES) * len(REMARKS)} remarks, about Rs 5. Nothing was sent: add --yes.")
        return 0
    client_from_environment(os.environ)

    def ask():
        client = AsyncSarvamAI(api_subscription_key=os.environ[KEY_NAME])
        rows = asyncio.run(measure(client, Purse(LEDGER, limit=args.limit), Night()))
        (DATA / "facts.json").write_text(json.dumps(rows, ensure_ascii=False, indent=1), encoding="utf-8")
        _report(rows)

    return run_plainly(ask)


if __name__ == "__main__":
    sys.exit(main())
