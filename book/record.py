"""Record one part of a night in a language: every line by itself, then all of them joined into one file.

    python -m book.record --lang en --part 2                     (sends nothing: shows the count and the cost)
    python -m book.record --lang en --part 2 --yes --limit 40    (sends, and costs)

`--night 2` is for Night Two; Night One if left out. `--book hungry_stones` is for the second book; the first if left out. Each line's sound is kept by
its number in `data/sound/night-01/<language>/`, or `night-02/`, or `hungry_stones/night-01/`, with the words it says beside it. A line that is there is not paid
for again. To make one line anew, delete its .wav and run the command again.
"""

import argparse
import os
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from book import made
from book.books import chosen
from book.languages import LANGUAGES
from book.ledger import DATA, Ledger, add_limit_argument
from book.night import add_part_arguments, part_in, times_file, write_json
from book.prices import rupees, speech_cost
from book.sarvam import PATIENT, Plain, client_from_environment, run_plainly, tell
from book.say import MODEL, request_for, speak
from book.sound import RATE, join, samples_in, to_m4a, trimmed

MOST_REQUESTS_A_MINUTE = 90
LINES_AT_ONCE = 6


class Pace:
    """Lets at most so many requests a minute through, evenly spaced."""

    def __init__(self, a_minute, clock=time.monotonic, sleep=time.sleep):
        self.space = 60 / a_minute
        self.clock, self.sleep = clock, sleep
        self.next = clock()
        self.lock = threading.Lock()

    def wait(self):
        with self.lock:
            now = self.clock()
            mine = max(self.next, now)
            self.next = mine + self.space
        if mine > now:
            self.sleep(mine - now)


class Recorder:
    def __init__(self, client, ledger, folder, sleep=time.sleep, at_once=LINES_AT_ONCE):
        self.client, self.ledger, self.folder, self.sleep, self.at_once = client, ledger, Path(folder), sleep, at_once
        self.pace = Pace(MOST_REQUESTS_A_MINUTE, sleep=sleep)

    def _files(self, language, number):
        line = self.folder / language / f"{number:03d}"
        return line.with_suffix(".wav"), line.with_suffix(".txt")

    def missing(self, language, lines):
        """The lines that have no sound yet, or a sound that says other words than the text does now."""

        def is_there(number):
            sound, words = self._files(language, number)
            return sound.exists() and words.exists() and words.read_text(encoding="utf-8") == lines[number]

        return {number: line for number, line in lines.items() if not is_there(number)}

    def record(self, language, lines):
        todo = self.missing(language, lines)
        (self.folder / language).mkdir(parents=True, exist_ok=True)
        with ThreadPoolExecutor(self.at_once) as pool:
            for _ in pool.map(lambda number: self._record_line(language, number, todo[number]), todo):
                pass

    def _record_line(self, language, number, text):
        cost = speech_cost(len(text))
        with self.ledger.hold("record", MODEL, cost) as entry:
            self.pace.wait()
            sound = speak(self.client, request_for(text, LANGUAGES[language]), self.sleep, waits=PATIENT)
            entry.settle(f"{len(text)} characters, {language} line {number}", cost)
        file, words = self._files(language, number)
        file.write_bytes(sound)
        words.write_text(text, encoding="utf-8")

    def join(self, language, part, lines, times_path):
        """One .m4a of the part, and a file with the second at which each line starts."""
        pieces = []
        for number in lines:
            try:
                pieces.append(trimmed(samples_in(self._files(language, number)[0].read_bytes())))
            except ValueError:
                raise Plain(f"The sound of line {number} in {language} is only silence: delete it and record again.") from None
        whole, starts = join(pieces)
        to_m4a(whole, self.folder / language / f"part-{part}.m4a")
        times = {
            "language": language,
            "part": part,
            "seconds": round(len(whole) / RATE, 3),
            "starts": {str(number): round(start, 3) for number, start in zip(lines, starts)},
        }
        write_json(times_path, times)
        return times


def _record(args, env, make_client, data):
    book, night = chosen(args)
    lines = part_in(args.lang, args.part, night=night, book=book)
    ledger = Ledger(data / "ledger.jsonl", args.limit)
    folder = book.kept_in(data, "sound", night)
    todo = Recorder(None, ledger, folder).missing(args.lang, lines)
    characters = sum(len(line) for line in todo.values())
    cost = speech_cost(characters)
    tell(
        f"{book.called(night)}, part {args.part} in {LANGUAGES[args.lang].name}: {len(todo)} lines of {len(lines)} lines to record, "
        f"{characters} characters, {rupees(cost)} (the ledger holds Rs {ledger.spent():.2f}, the limit is Rs {args.limit:.2f})."
    )
    if not args.yes:
        tell("Nothing was sent. Add --yes to send it.")
        return
    ledger.check(cost)
    recorder = Recorder(make_client(env) if todo else None, ledger, folder)
    recorder.record(args.lang, lines)
    times = recorder.join(args.lang, args.part, lines, times_file(args.lang, args.part, book.folder, night))
    made.refresh(night, book=book)
    tell(f"Recorded and joined: {times['seconds'] / 60:.1f} minutes. The ledger holds Rs {ledger.spent():.2f}.")


def main(argv=None, env=None, make_client=client_from_environment, data=DATA):
    parser = argparse.ArgumentParser(prog="python -m book.record", description="Record a part of a night.")
    parser.add_argument("--lang", required=True, choices=list(LANGUAGES))
    add_part_arguments(parser)
    add_limit_argument(parser)
    args = parser.parse_args(argv)
    env = os.environ if env is None else env
    return run_plainly(lambda: _record(args, env, make_client, Path(data)))


if __name__ == "__main__":
    sys.exit(main())
