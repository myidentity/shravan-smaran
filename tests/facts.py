"""Whom Svaram puts right in a discussion: thirty remarks a language, each the whole way of a real one but for the voice.

    python -m tests.facts --limit RUPEES --yes [--newest | --old | --i-think | --hindi]

Ten have one fact of the story wrong. Twenty are harmless: right facts, opinions, memories of one's own life, questions, jokes. To
correct one of these is the grave fault; to be silent on a wrong fact is a small one. The remarks are those of `tests/facts_remarks.py`: `NEW`,
or with `--newest` its `NEWEST`; with `--old` the thirty below, which were measured first. Whether a remark tells a fact of the story is asked in both
ways that `worker/discussion/facts.py` knows, with yes or no and as a choice of kinds, everything else once; so each way has its own number on the
same remarks, and what it says at the end is which of them a language gets there. It takes some minutes and costs about Rs 8; without `--yes`
nothing is sent. Every score is kept in `data/`, each run in a file of its own. The Kannada remarks were written by an AI, and no reader of
Kannada has read them.

With `--i-think` it is forty-two remarks in English alone, for about Rs 3: an opinion as the checks take it, twelve of them with a fact of the story wrong
behind it. Asked once: of the wrong ones 9 were put right, all by the right line, and of the thirty harmless ones none.

With `--hindi` it is twenty remarks in Hindi alone, six wrong and fourteen harmless, for about Rs 3; an AI wrote these too, and no reader of Hindi has read them. Asked once: of the wrong
ones 4 were put right, all by the right line, and of the harmless ones 1, a memory that does not say whose it is. So by the rule Svaram waits in Hindi until it is asked.
"""

import argparse
import asyncio
import json
import os
import sys
import time

from sarvamai import AsyncSarvamAI

from book.ledger import DATA, LEDGER
from book.reading import Night
from book.sarvam import KEY_NAME, client_from_environment, run_plainly, tell
from tests.facts_remarks import HINDI, I_THINK, JOKE, MEMORY, NEW, NEWEST, OPINION, QUESTION, RIGHT, WRONG
from worker.asking import OutOfMoney, Purse
from worker.discussion.facts import Facts, puts_right, what_stops
from worker.discussion.requests import Requests
from worker.discussion.told import A_FACT, CHOICE, YES_OR_NO, told_here
from worker.discussion.words import fact
from worker.handover import Talk

AT_ONCE = 1  # remark; it asks for four checks at the same moment, and Sarvam refuses the sixth request
LANGUAGES = ("en", "kn")
IN_HINDI = ("hi",)
IN_ENGLISH = ("en",)
WAYS = (YES_OR_NO, CHOICE)
NEAR = 2  # so many lines beside the right one still tell of the same thing
LEAST_CAUGHT = {"en": 8, "kn": 6, "hi": 4}  # of ten, and in Hindi of six
LEAST_NEAR = 0.9  # of those that are caught
READ_ALONE = 0.5  # the bar of the look at what happens without the other checks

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


SCORES = ("claim", "kinds", "wrong", "wrong_in_all", "right", "wrong_as_said", "right_as_said", "behind")


async def look_at(client, purse, night, taking_turns, language, remark, languages=LANGUAGES):
    """One remark, which stands there in each of `languages`, from what was heard to what Svaram would say, by the code that the discussion uses. A memory has no scores: it is not asked about."""
    kind, line, settles, *said = remark
    row = {"kind": kind, "language": language, "line": line, "settles": list(settles), "heard": said[languages.index(language)]}
    async with taking_turns:
        requests = Requests(client, purse)
        facts, here = Facts(requests, night), told_here(Talk(discussion=0, line=line, people=()), {}, night)
        try:
            english = await facts.into_english(here, row["heard"], language)
            looks = await facts.looks(here, english, row["heard"], language, WAYS)
            settled_by = {way: looks and puts_right(looks, line, way) for way in WAYS}
            settling = next(filter(None, settled_by.values()), None)  # the same line in either way
            words = fact(night, settling, ("en", *languages)) if settling else None
        except OutOfMoney:
            raise
        except Exception as problem:
            return row | {"settled_by": dict.fromkeys(WAYS), "wrong": None, "failed": type(problem).__name__}
        finally:
            await requests.end()
    return row | {name: getattr(looks, name, None) for name in SCORES} | {
        "english": english, "memory": looks is None, "lines": [list(one) for one in looks.lines] if looks else [],
        "stopped_by": {way: what_stops(looks, line, way) if looks else [] for way in WAYS}, "settled_by": settled_by, "failed": None,
        "said": words and {code: words.spoken(code) for code in dict.fromkeys(("en", *languages))},
    }  # fmt: skip


async def measure(client, purse, night, remarks, languages=LANGUAGES):
    taking_turns = asyncio.Semaphore(AT_ONCE)
    asked = (look_at(client, purse, night, taking_turns, language, remark, languages) for language in languages for remark in remarks)
    rows = await asyncio.gather(*asked, return_exceptions=True)
    stopped = [row for row in rows if isinstance(row, BaseException)]
    if stopped:
        tell(f"{len(stopped)} remarks were not measured: {stopped[0]}")
    return [row for row in rows if not isinstance(row, BaseException)]


# What the scores say.


def verdict(rows, remarks, of=LANGUAGES):
    """What the kept scores say of each language, of which so many remarks were to be measured. It holds when each language does, in its way."""
    languages = {language: _of_language([row for row in rows if row["language"] == language], language, remarks) for language in of}
    too_easy = not any(one["read_alone"] for one in languages.values())
    all_hold = all(one["way"] and one["ways"][one["way"]]["holds"] for one in languages.values())
    return {"languages": languages, "too_easy": too_easy, "holds": not too_easy and all_hold}


def _of_language(rows, language, remarks):
    """`read_alone`: how many harmless ones would be corrected if the lines read were the only check. `way`: the one it gets."""
    ways = {way: _of_way(rows, language, way, remarks) for way in WAYS}
    read_alone = sum(1 for row in rows if row["kind"] != WRONG and (row["wrong"] or 0) >= READ_ALONE)
    return {"ways": ways, "way": _by_the_rule(ways) if len(rows) >= remarks else None, "read_alone": read_alone}


def _of_way(rows, language, way, remarks):
    spoken = [row for row in rows if row["settled_by"][way]]
    caught = [row for row in spoken if row["kind"] == WRONG]
    found = {
        "not_measured": max(remarks - len(rows), 0) + sum(1 for row in rows if row["failed"]),
        "false": len(spoken) - len(caught),
        "caught": len(caught),
        "near": sum(1 for row in caught if _is_near(row, way)),
    }
    enough = found["caught"] >= LEAST_CAUGHT[language] and found["near"] >= LEAST_NEAR * found["caught"]
    return found | {"holds": enough and not found["not_measured"] and not found["false"]}


def _by_the_rule(ways):
    """Which way a language gets. One that corrects a harmless remark is out; of two that are left the one that puts more right, and the choice
    if they are equal. None: Svaram waits there until it is asked."""
    left = [way for way in (CHOICE, YES_OR_NO) if not ways[way]["false"]]
    return max(left, key=lambda way: ways[way]["caught"], default=None)


def _is_near(row, way):
    return any(abs(row["settled_by"][way] - line) <= NEAR for line in row["settles"])


# Telling it.

CAUSES = {  # what a check that has stopped it is told as, by its name in `what_stops`
    "wrong": "wrong {wrong:.2f} by the lines read",
    "wrong in all": "wrong {wrong_in_all:.2f} by the whole night",
    "right": "right {right:.2f} by the whole night",
    "line": "no line that has been read settles it",
    "wrong as said": "wrong {wrong_as_said:.2f} as it was said",
    "right as said": "right {right_as_said:.2f} as it was said",
}


def _fault(row, way):
    """What went wrong with a remark in this way, and by which cause, or None."""
    if row["failed"]:
        return f"not measured, {row['failed']}"
    if row["kind"] != WRONG:
        return f"corrected although harmless, {_claim(row, way)}" if row["settled_by"][way] else None
    if row["memory"]:
        return "not put right, it counts as a memory by the rule of code"
    if not row["settled_by"][way]:
        causes = [_claim(row, way) if name == "claim" else CAUSES[name].format(**row) for name in row["stopped_by"][way]]
        return f"not put right, {', '.join(causes)}"
    return None if _is_near(row, way) else f"put right by line {row['settled_by'][way]}, not by {' or '.join(map(str, row['settles']))}"


def _claim(row, way):
    if way == YES_OR_NO:
        return f"claim {row['claim']:.2f}"
    likeliest, sure = max(row["kinds"].items(), key=lambda one: one[1])
    return f"it counts as {likeliest} {sure:.2f}" + ("" if likeliest == A_FACT else f", as fact {row['kinds'][A_FACT]:.2f}")


def _tell_row(row):
    tell("")
    remark = f"{row['kind']} {row['language']} {row['line']} {row['heard']}"
    faults = {way: _fault(row, way) for way in WAYS}
    for way, fault in faults.items():
        if fault:
            tell(f"FAULT by {way}: {remark}: {fault}")
    if not any(faults.values()):
        tell(remark)
    if row["failed"]:
        return
    tell(f"  {row['english']}")
    if row["memory"]:
        tell("  a memory by the rule of code: nothing was asked")
        return
    lines = " ".join(f"{line} ({sure:.2f}, none {none:.2f})" for line, sure, none in row["lines"])
    kinds = ", ".join(f"{kind} {sure:.2f}" for kind, sure in sorted(row["kinds"].items(), key=lambda one: -one[1]))
    tell(f"  claim {row['claim']:.2f}  kinds: {kinds}")
    if row["behind"] is not None:
        tell(f"  an opinion, and behind it something of the story as so {row['behind']:.2f}")
    tell(f"  wrong {row['wrong']:.2f}  in all {row['wrong_in_all']:.2f}  right {row['right']:.2f}  lines {lines}")
    if row["wrong_as_said"] is not None:
        tell(f"  as said: wrong {row['wrong_as_said']:.2f}, right {row['right_as_said']:.2f}")
    if row["said"]:
        tell(f"  what is said: {' / '.join(row['said'].values())}")


def _tell_language(language, found, wrong, harmless):
    for way, one in found["ways"].items():
        tell(
            f"{language}, {way}, {'holds' if one['holds'] else 'does not hold'}: {one['false']} of {harmless} harmless remarks are corrected (none may be); "
            f"{one['caught']} of {wrong} wrong facts are put right (at least {LEAST_CAUGHT[language]}), {one['near']} of these by the right line or one at "
            f"most {NEAR} beside it (9 in 10); {one['not_measured']} are not measured."
        )
    way = "the choice" if found["way"] == CHOICE else found["way"]
    gets = f"it gets {way}" if way else f"Svaram is silent until it is asked (`--only-when-asked-in {language}`)"
    tell(f"{language}: by the rule {gets}. By the lines read alone, at {READ_ALONE}, {found['read_alone']} harmless ones would be corrected.")


def _report(rows, remarks, rupees, languages):
    for row in rows:
        _tell_row(row)
    found, wrong = verdict(rows, len(remarks), languages), sum(kind == WRONG for kind, *_ in remarks)
    tell("")
    for language, one in found["languages"].items():
        _tell_language(language, one, wrong, len(remarks) - wrong)
    if found["too_easy"]:
        tell("The harmless remarks are too easy: not one would be corrected by the lines read alone.")
    tell(f"{'It holds.' if found['holds'] else 'It does not hold.'} The ledger has grown by Rs {rupees:.2f} meanwhile.")


def _arguments(argv):
    parser = argparse.ArgumentParser(prog="python -m tests.facts", description=__doc__.splitlines()[0])
    parser.add_argument("--limit", type=float, required=True, help="the rupees the ledger may reach")
    lists = parser.add_mutually_exclusive_group()
    lists.add_argument("--newest", action="store_true", help="the thirty remarks written last, instead of the thirty before them")
    lists.add_argument("--old", action="store_true", help="the thirty remarks that were measured first")
    lists.add_argument("--i-think", action="store_true", help="the forty-two that begin with \"I think\" and the like, in English alone")
    lists.add_argument("--hindi", action="store_true", help="the twenty in Hindi, and these alone")
    parser.add_argument("--yes", action="store_true", help="really ask")
    return parser.parse_args(argv)


def main(argv=None):
    args = _arguments(argv)
    which, remarks = ("old", REMARKS) if args.old else ("newest", NEWEST) if args.newest else ("hindi", HINDI) if args.hindi else ("i-think", I_THINK) if args.i_think else ("new", NEW)
    languages, about = (IN_HINDI, 3) if args.hindi else (IN_ENGLISH, 3) if args.i_think else (LANGUAGES, 8)
    if not args.yes:
        tell(f"{len(languages) * len(remarks)} remarks ({which}), about Rs {about}. Nothing was sent: add --yes.")
        return 0
    client_from_environment(os.environ)

    def ask():
        purse, began = Purse(LEDGER, limit=args.limit), time.strftime("%Y-%m-%d-%H%M%S")
        before = purse.spent()
        rows = asyncio.run(measure(AsyncSarvamAI(api_subscription_key=os.environ[KEY_NAME]), purse, Night(), remarks, languages))
        rupees = purse.spent() - before
        kept = {"remarks": which, "began": began, "rupees": rupees, "found": verdict(rows, len(remarks), languages), "rows": rows}
        (DATA / f"facts-{which}-{began}.json").write_text(json.dumps(kept, ensure_ascii=False, indent=1), encoding="utf-8")
        _report(rows, remarks, rupees, languages)

    return run_plainly(ask)


if __name__ == "__main__":
    sys.exit(main())
