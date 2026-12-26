"""The machine's ear, line by line: does each line that another voice than the storyteller's reads say its words, all of them?

    python -m book.heard --lang en --part 2                       (sends nothing: shows the count and the cost)
    python -m book.heard --lang en --part 2 --yes --limit 40      (sends, and costs)
    python -m book.heard --lang en --part 2 --only 264 --yes      (these lines alone, as after they were recorded anew)

`--night` and `--book` as everywhere. `book/ear.py` cuts four seconds out of the joined file and looks whether a line starts at its second. Here each line is
heard by itself, from its own .wav, from beginning to end: most of what is heard must be its words, most of its words must be heard, and of a line that was cut
each piece, the last one at the end.
"""

import argparse
import os
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from book.books import chosen
from book.ear import AT_ONCE, MATCHES, MODEL, hear, kept_as, score, words_in
from book.languages import LANGUAGES
from book.ledger import DATA, Ledger, add_limit_argument
from book.names import load_names, names_file, names_in
from book.night import add_part_arguments, lines_in, part_in, write_json
from book.prices import hearing_cost, rupees
from book.record import MOST_REQUESTS_A_MINUTE, Pace, voices_of
from book.sarvam import Plain, client_from_environment, run_plainly, tell
from book.say import VOICE, seconds_of

OF_A_PIECE = 0.5  # the share of a piece's words that must be heard: it may be two words long, and one of them a name
WORDS_TO_SPARE = 2  # at the end of what was heard, where the last piece is looked for


def fault_in(heard, pieces):
    """What is wrong with a line of these [(voice, words), ...], or None. `heard`: what the machine wrote down."""
    line, written = [words for _, words in pieces], words_in(heard)
    if (share := score(heard, line)) < MATCHES:
        return f"only {share:.2f} of the words heard are the line's"
    if (share := score(" ".join(line), written)) < MATCHES:
        return f"only {share:.2f} of its words are heard"
    for place, words in enumerate(line):
        here = written if place < len(line) - 1 else written[-len(words_in(words)) - WORDS_TO_SPARE :]
        if score(words, here) < OF_A_PIECE:
            return f"the piece {words!r} is not heard"
    return None


def names_said(book, night, lines, language):
    """The names in these lines, as the ear is told them."""
    names = names_in(list(lines), lines_in(book.original, night=night, book=book), load_names(names_file(book)))
    return [name.spelled[language] for name in names]


def _to_hear(book, night, args, data):
    """{number: (its sound, [(voice, words), ...])} of every line that is not the storyteller's alone; or of these of them."""
    lines = part_in(args.lang, args.part, night=night, book=book)
    others = {number: by for number, by in voices_of(book, night, args.part, args.lang, lines).items() if by != [(VOICE, lines[number])]}
    if strange := sorted(set(args.only or []) - set(others)):
        raise Plain(f"Line {strange[0]} is not one that another voice reads.")
    folder, found = book.kept_in(data, "sound", night) / args.lang, {}
    for number in args.only or others:
        sound = folder / f"{number:03d}.wav"
        if not sound.exists():
            raise Plain(f"There is no sound of line {number} in {args.lang} yet: run book.record first.")
        found[number] = sound.read_bytes(), others[number]
    return lines, found


def _heard(args, env, make_client, data):
    book, night = chosen(args)
    lines, waiting = _to_hear(book, night, args, data)
    lasts = {number: seconds_of(sound)[0] for number, (sound, _) in waiting.items()}
    ledger, cost = Ledger(data / "ledger.jsonl", args.limit), sum(map(hearing_cost, lasts.values()))
    tell(f"{len(waiting)} lines in {LANGUAGES[args.lang].name}, {sum(lasts.values()):.0f} seconds, heard whole by {MODEL}: {rupees(cost)}.")
    if not args.yes:
        tell("Nothing was sent. Add --yes to send it.")
        return
    ledger.check(cost)
    client, pace, names = make_client(env), Pace(MOST_REQUESTS_A_MINUTE), names_said(book, night, lines, args.lang)

    def one(number):
        return hear(client, ledger, pace, waiting[number][0], args.lang, names, lasts[number])

    with ThreadPoolExecutor(AT_ONCE) as pool:
        heard = dict(zip(waiting, pool.map(one, waiting)))
    rows = [{"line": number, "fault": fault_in(heard[number], by), "heard": heard[number]} for number, (_, by) in waiting.items()]
    name = kept_as(args.lang, args.part, args.only).replace(f"part-{args.part}", f"part-{args.part}.voices")
    write_json(book.kept_in(data, "ear", night) / name, rows)
    faults = [row for row in rows if row["fault"]]
    tell(f"{len(rows) - len(faults)} of {len(rows)} lines say their words; the ledger holds Rs {ledger.spent():.2f}.")
    for row in faults:
        tell(f"  line {row['line']}: {row['fault']}: heard {row['heard']!r}; the line is {lines[row['line']]!r}")
    if faults:
        raise Plain(f"To make a line anew delete its .wav, run book.record, and hear it again with --only: {' '.join(str(row['line']) for row in faults)}")


def main(argv=None, env=None, make_client=client_from_environment, data=DATA):
    parser = argparse.ArgumentParser(prog="python -m book.heard", description="Hear whether each line of another voice says its words.")
    parser.add_argument("--lang", required=True, choices=list(LANGUAGES))
    add_part_arguments(parser)
    parser.add_argument("--only", type=int, nargs="+", metavar="LINE", help="these lines, where some were recorded anew")
    add_limit_argument(parser)
    args = parser.parse_args(argv)
    env = os.environ if env is None else env
    return run_plainly(lambda: _heard(args, env, make_client, Path(data)))


if __name__ == "__main__":
    sys.exit(main())
