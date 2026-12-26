"""The machine's ear: does every line start where the times file says?

    python -m book.ear --lang en --part 2                       (sends nothing: shows the count and the cost)
    python -m book.ear --lang en --part 2 --yes --limit 40      (sends, and costs)
    python -m book.ear --lang en --part 2 --one-line-late --yes (the counter-check: most must fail)

`--night 2` is for Night Two; Night One if left out. `--book hungry_stones` is for the second book; the first if left out.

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
import unicodedata
from concurrent.futures import ThreadPoolExecutor
from difflib import SequenceMatcher
from pathlib import Path

from book.books import chosen
from book.languages import INDIAN_SCRIPTS, LANGUAGES
from book.ledger import DATA, Ledger, add_limit_argument
from book.names import LETTERS, load_names, names_file, names_in
from book.night import add_part_arguments, lines_in, numbers_of, part_in, times_file, write_json
from book.prices import hearing_cost, rupees
from book.record import MOST_REQUESTS_A_MINUTE, Pace
from book.sarvam import NO_RETRIES_BY_THE_KIT, PATIENT, Plain, ask, client_from_environment, run_plainly, tell
from book.sound import GAP_SECONDS, RATE, decode, wav

MODEL = "saaras:v4"
SECONDS = 4.0
MATCHES = 0.7  # the share of heard words that must be found
SAME_WORD = 0.75  # how alike two spellings of a word must be
SAME_PAIR = 0.9  # how alike one word and two put together must be: chance does more here
WORDS_TO_SPARE = 1  # the voice may be a little quicker than reckoned
MOST_MISSES = 3
MOST_KEY_TERMS = 50  # Sarvam's limit
LINES_LATE_CHECK = 20
AT_ONCE = 6

WORD = re.compile(f"[{LETTERS}]+")


LONG_VOWEL_SIGNS = {0x40: 0x3F, 0x42: 0x41}  # ii to i, uu to u: the same places in every Indian script's block


def _plain(letter):
    """A digit of any script as 0 to 9, and a long I or U as the short one: spellings differ in them, speech hardly."""
    if letter.isdecimal():
        return str(unicodedata.decimal(letter))
    if ord(letter) in INDIAN_SCRIPTS:
        place = ord(letter) % 0x80
        return chr(ord(letter) - place + LONG_VOWEL_SIGNS.get(place, place))
    return letter


def words_in(text):
    """The words of a text, spelled so that two ways of writing the same sound look the same."""
    text = unicodedata.normalize("NFC", text.lower())
    return ["".join(_plain(letter) for letter in word) for word in WORD.findall(text)]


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


def _same(one, other, alike=SAME_WORD):
    return one == other or SequenceMatcher(None, one, other, autojunk=False).ratio() >= alike


def score(heard, words):
    """The share of the heard words that are found among `words`; one word written as two, or two as one, is found."""
    heard, words = words_in(heard), [plain for word in words for plain in words_in(word)]
    pairs = _pairs(words)
    found = [any(_same(h, w) for w in words) or any(_same(h, pair, SAME_PAIR) for pair in pairs) for h in heard]
    for place, pair in enumerate(_pairs(heard)):
        if any(_same(pair, word, SAME_PAIR) for word in words):
            found[place] = found[place + 1] = True
    return sum(found) / len(found) if found else 0.0


def _pairs(words):
    return [one + two for one, two in zip(words, words[1:])]


def is_number_miss(heard, words):
    """Whether a miss is only a number written in digits by one side and in words by the other."""
    return any(c.isdigit() for c in heard) != any(c.isdigit() for word in words for c in word)


def lines_to_hear(numbers, only=None):
    """Every other line of a part; or only these, as after some lines were recorded anew."""
    if only and (strange := sorted(set(only) - set(numbers))):
        raise Plain(f"Line {strange[0]} is not in this part.")
    return sorted(set(only)) if only else [number for number in numbers if number % 2]


def kept_as(language, part, only=None, late=False):
    """The name of the file in `data/` that says what was heard."""
    which = f".lines-{'-'.join(map(str, only))}" if only else ".one-line-late" if late else ""
    return f"{language}.part-{part}{which}.json"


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


def hear(client, ledger, pace, sound, language, key_terms, seconds=SECONDS):
    cost = hearing_cost(seconds)
    with ledger.hold("ear", MODEL, cost) as entry:
        pace.wait()
        request = request_for(sound, language, key_terms)
        answer = ask(
            lambda: client.speech_to_text.transcribe(**request, request_options=NO_RETRIES_BY_THE_KIT),
            time.sleep,
            waits=PATIENT,
        )
        entry.settle(f"{seconds:.0f} seconds, {language}", cost)
    return answer.transcript or ""


def _ear(args, env, make_client, data):
    book, night = chosen(args)
    lines = part_in(args.lang, args.part, night=night, book=book)
    path = times_file(args.lang, args.part, book.folder, night)
    if not path.exists():
        raise Plain(f"Part {args.part} has no sound in {args.lang} yet: run book.record first.")
    times = json.loads(path.read_text(encoding="utf-8"))
    starts = {int(number): start for number, start in times["starts"].items()}
    numbers = lines_to_hear(numbers_of(args.part, night, book), args.only)
    if args.one_line_late:
        numbers = [number for number in numbers if number + 1 in lines][:LINES_LATE_CHECK]
    ledger = Ledger(data / "ledger.jsonl", args.limit)
    cost = len(numbers) * hearing_cost(SECONDS)
    tell(f"{len(numbers)} places of {SECONDS:.0f} seconds in {LANGUAGES[args.lang].name}, heard by {MODEL}: {rupees(cost)}.")
    if not args.yes:
        tell("Nothing was sent. Add --yes to send it.")
        return
    ledger.check(cost)
    whole = decode(book.kept_in(data, "sound", night) / args.lang / f"part-{args.part}.m4a")
    names = names_in(list(lines), lines_in(book.original, night=night, book=book), load_names(names_file(book)))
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
    write_json(book.kept_in(data, "ear", night) / kept_as(args.lang, args.part, args.only, args.one_line_late), rows)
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
    add_part_arguments(parser)
    which = parser.add_mutually_exclusive_group()
    which.add_argument("--one-line-late", action="store_true", help="cut every start one line late: most must fail")
    which.add_argument("--only", type=int, nargs="+", metavar="LINE", help="these lines, where some were recorded anew")
    add_limit_argument(parser)
    args = parser.parse_args(argv)
    env = os.environ if env is None else env
    return run_plainly(lambda: _ear(args, env, make_client, Path(data)))


if __name__ == "__main__":
    sys.exit(main())
