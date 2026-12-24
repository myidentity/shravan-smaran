"""The machine's ear: does every line start where the times file says?

    python -m book.ear --lang en --part 2                       (sends nothing: shows the count and the cost)
    python -m book.ear --lang en --part 2 --yes --limit 40      (sends, and costs)
    python -m book.ear --lang en --part 2 --one-line-late --yes (the counter-check: most must fail)

For every odd-numbered line four seconds are cut from the joined file at its start and written down by Sarvam's
saaras:v4, with the book's names as key terms. A start matches when 0.7 or more of the words heard are found among
the words that line, and what follows it, say in those four seconds.
"""

import argparse
import json
import math
import os
import re
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from difflib import SequenceMatcher
from pathlib import Path

from book.languages import LANGUAGES
from book.ledger import DATA, Ledger, add_limit_argument
from book.names import LETTERS, load_names, names_in
from book.night import NIGHT, PARTS, lines_in, part_in, times_file, write_json
from book.prices import hearing_cost, rupees
from book.record import MOST_REQUESTS_A_MINUTE, Pace
from book.sarvam import NO_RETRIES_BY_THE_KIT, PATIENT, Plain, ask, client_from_environment, run_plainly, tell
from book.sound import GAP_SECONDS, RATE, decode, wav

MODEL = "saaras:v4"
SECONDS = 4.0
MATCHES = 0.7  # the share of heard words that must be found
SAME_WORD = 0.75  # how alike two spellings of a word must be
WORDS_TO_SPARE = 1  # the voice may be a little quicker than reckoned
MOST_MISSES = 3
MOST_KEY_TERMS = 50  # Sarvam's limit
LINES_LATE_CHECK = 20
AT_ONCE = 6

WORD = re.compile(f"[{LETTERS}]+")


def words_in(text):
    return [word.lower() for word in WORD.findall(text)]


def expected(number, lines, starts, last):
    """The words said in the four seconds from the start of line `number`: its own, and those of what follows."""
    end = starts[number] + SECONDS
    words = []
    numbers = [n for n in lines if n >= number]
    for here, after in zip(numbers, [*numbers[1:], None]):
        if starts[here] >= end:
            break
        lasts = (starts[after] - GAP_SECONDS if after is not None else last) - starts[here]
        share = min((end - starts[here]) / max(lasts, 0.1), 1)
        own = words_in(lines[here])
        words += own[: math.ceil(len(own) * share) + (WORDS_TO_SPARE if share < 1 else 0)]
    return words


def _same(one, other):
    return one == other or SequenceMatcher(None, one, other, autojunk=False).ratio() >= SAME_WORD


def score(heard, words):
    """The share of the heard words that are found among `words`; two words said as one count as found."""
    heard = words_in(heard)
    candidates = [*words, *(one + two for one, two in zip(words, words[1:]))]
    return sum(any(_same(word, candidate) for candidate in candidates) for word in heard) / len(heard) if heard else 0.0


def is_number_miss(heard, words):
    """Whether a miss is only a number written in digits by one side and in words by the other."""
    return any(c.isdigit() for c in heard) != any(c.isdigit() for word in words for c in word)


def lines_to_hear(numbers):
    return [number for number in numbers if number % 2]


def too_many(misses):
    return len(misses) > MOST_MISSES


def request_for(sound, language, key_terms):
    return {
        "file": ("line.wav", sound, "audio/wav"),
        "model": MODEL,
        "mode": "transcribe",
        "language_code": LANGUAGES[language].sarvam_code,
        "keyterms": key_terms[:MOST_KEY_TERMS],
    }


def hear(client, ledger, pace, sound, language, key_terms):
    cost = hearing_cost(SECONDS)
    with ledger.hold(cost):
        pace.wait()
        request = request_for(sound, language, key_terms)
        answer = ask(
            lambda: client.speech_to_text.transcribe(**request, request_options=NO_RETRIES_BY_THE_KIT),
            time.sleep,
            waits=PATIENT,
        )
        ledger.add("ear", MODEL, f"{SECONDS:.0f} seconds, {language}", cost)
    return answer.transcript or ""


def _ear(args, env, make_client, data):
    lines = part_in(args.lang, args.part)
    path = times_file(args.lang, args.part)
    if not path.exists():
        raise Plain(f"Part {args.part} has no sound in {args.lang} yet: run book.record first.")
    times = json.loads(path.read_text(encoding="utf-8"))
    starts = {int(number): start for number, start in times["starts"].items()}
    numbers = lines_to_hear(PARTS[args.part])
    if args.one_line_late:
        numbers = [number for number in numbers if number + 1 in lines][:LINES_LATE_CHECK]
    ledger = Ledger(data / "ledger.jsonl", args.limit)
    cost = len(numbers) * hearing_cost(SECONDS)
    tell(f"{len(numbers)} places of {SECONDS:.0f} seconds in {LANGUAGES[args.lang].name}, heard by {MODEL}: {rupees(cost)}.")
    if not args.yes:
        tell("Nothing was sent. Add --yes to send it.")
        return
    ledger.check(cost)
    whole = decode(data / "sound" / NIGHT / args.lang / f"part-{args.part}.m4a")
    names = names_in(PARTS[args.part], lines_in("mr"), load_names())
    key_terms = [name.spelled[args.lang] for name in names]
    client, pace = make_client(env), Pace(MOST_REQUESTS_A_MINUTE)

    def heard_at(number):
        start = starts[number + 1 if args.one_line_late else number]
        cut = whole[int(start * RATE) : int((start + SECONDS) * RATE)]
        return hear(client, ledger, pace, wav(cut), args.lang, key_terms)

    with ThreadPoolExecutor(AT_ONCE) as pool:
        heard = dict(zip(numbers, pool.map(heard_at, numbers)))
    rows = []
    for number in numbers:
        words = expected(number, lines, starts, times["seconds"])
        rows.append({"line": number, "score": round(score(heard[number], words), 2), "heard": heard[number]})
    kept = f"{args.lang}.part-{args.part}{'.one-line-late' if args.one_line_late else ''}.json"
    write_json(data / "ear" / NIGHT / kept, rows)
    missed = [row for row in rows if row["score"] < MATCHES]
    known = [r for r in missed if is_number_miss(r["heard"], expected(r["line"], lines, starts, times["seconds"]))]
    misses = [row for row in missed if row not in known]
    tell(f"{len(rows) - len(missed)} of {len(rows)} starts match; the ledger holds Rs {ledger.spent():.2f}.")
    for row in missed:
        why = " (a number in digits: a known miss)" if row in known else ""
        tell(f"  line {row['line']}: {row['score']}{why}: heard {row['heard']!r}; the line is {lines[row['line']]!r}")
    if too_many(misses) and not args.one_line_late:
        raise Plain(f"More than {MOST_MISSES} starts did not match: this part is not to be used before that is understood.")


def main(argv=None, env=None, make_client=client_from_environment, data=DATA):
    parser = argparse.ArgumentParser(prog="python -m book.ear", description="Hear whether every line starts in its place.")
    parser.add_argument("--lang", required=True, choices=list(LANGUAGES))
    parser.add_argument("--part", required=True, type=int, choices=list(PARTS))
    parser.add_argument("--one-line-late", action="store_true", help="cut every start one line late: most must fail")
    add_limit_argument(parser)
    args = parser.parse_args(argv)
    env = os.environ if env is None else env
    return run_plainly(lambda: _ear(args, env, make_client, Path(data)))


if __name__ == "__main__":
    sys.exit(main())
