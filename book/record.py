"""Record one part of a night in a language: every line by itself, then all of them joined into one file.

    python -m book.record --lang en --part 2                     (sends nothing: shows the count and the cost)
    python -m book.record --lang en --part 2 --yes --limit 40    (sends, and costs)

`--night 2` is for Night Two; Night One if left out. `--book hungry_stones` is for the second book; the first if left out. Each line's sound is kept by
its number in `data/sound/night-01/<language>/`, or `night-02/`, or `hungry_stones/night-01/`, with the words it says beside it. A line that is there is not paid
for again. To make one line anew, delete its .wav and run the command again.

Who speaks a line says the part's table (`book/speaks.py`), and in which voice the book's `voices.json`. Beside a line that somebody else than the storyteller
speaks, all of it or a piece, a third file says which voice says what: `260.voices.json`. A line without it was read by the storyteller, whole.
"""

import argparse
import json
import os
import sys
import threading
import time
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from book import made
from book.books import chosen
from book.languages import LANGUAGES
from book.ledger import DATA, Ledger, add_limit_argument
from book.night import add_part_arguments, lines_in, numbers_of, part_in, times_file, write_json
from book.prices import rupees, speech_cost
from book.sarvam import PATIENT, Plain, client_from_environment, run_plainly, tell
from book.say import MODEL, VOICE, request_for, speak
from book.sound import RATE, join, samples_in, to_m4a, trimmed, wav
from book.speaks import lacks_pieces, load_speaks, read_by, speaks_file
from book.voices import load_voices

MOST_REQUESTS_A_MINUTE = 90
LINES_AT_ONCE = 6
BREATH_SECONDS = 0.15  # between two voices inside one line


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
        return line.with_suffix(".wav"), line.with_suffix(".txt"), line.with_suffix(".voices.json")

    def missing(self, language, lines, read=None):
        """The lines that have no sound yet, or one that says other words than the text does now, or in other voices than the table does.
        `read`: {number: [(voice, words), ...]}, as `read_by` gives it; the storyteller reads every line that is not in it."""

        def is_there(number):
            sound, words, voices = self._files(language, number)
            if not (sound.exists() and words.exists() and words.read_text(encoding="utf-8") == lines[number]):
                return False
            by = json.loads(voices.read_text(encoding="utf-8")) if voices.exists() else _alone(lines[number])
            return [tuple(piece) for piece in by] == _pieces(number, lines, read)

        return {number: line for number, line in lines.items() if not is_there(number)}

    def record(self, language, lines, read=None):
        todo = self.missing(language, lines, read)
        (self.folder / language).mkdir(parents=True, exist_ok=True)
        with ThreadPoolExecutor(self.at_once) as pool:
            for _ in pool.map(lambda number: self._record_line(language, number, todo[number], _pieces(number, lines, read)), todo):
                pass

    def _record_line(self, language, number, text, pieces):
        said = [self._say(words, voice, language, number) for voice, words in pieces]
        sound = said[0] if len(said) == 1 else wav(join([_cut(one, language, number) for one in said], BREATH_SECONDS)[0])
        file, words, voices = self._files(language, number)
        file.write_bytes(sound)
        if pieces == _alone(text):
            voices.unlink(missing_ok=True)
        else:
            voices.write_text(json.dumps(pieces, ensure_ascii=False) + "\n", encoding="utf-8")
        words.write_text(text, encoding="utf-8")

    def _say(self, words, voice, language, number):
        cost = speech_cost(len(words))
        with self.ledger.hold("record", MODEL, cost) as entry:
            self.pace.wait()
            sound = speak(self.client, request_for(words, LANGUAGES[language], voice), self.sleep, waits=PATIENT)
            entry.settle(f"{len(words)} characters, {language} line {number}, {voice}", cost)
        return sound

    def join(self, language, part, lines, times_path):
        """One .m4a of the part, and a file with the second at which each line starts."""
        whole, starts = join([_cut(self._files(language, number)[0].read_bytes(), language, number) for number in lines])
        to_m4a(whole, self.folder / language / f"part-{part}.m4a")
        times = {
            "language": language,
            "part": part,
            "seconds": round(len(whole) / RATE, 3),
            "starts": {str(number): round(start, 3) for number, start in zip(lines, starts)},
        }
        write_json(times_path, times)
        return times


def _alone(line):
    """A line as the storyteller reads it."""
    return [(VOICE, line)]


def _pieces(number, lines, read):
    return [tuple(piece) for piece in (read or {}).get(number) or _alone(lines[number])]


def _cut(sound, language, number):
    """Its samples without the silence around them."""
    try:
        return trimmed(samples_in(sound))
    except ValueError:
        raise Plain(f"The sound of line {number} in {language} is only silence: delete it and record again.") from None


def voices_of(book, night, part, language, lines, every_cut=True):
    """{number: [(voice, words), ...]} of a part, its table held against the text in every language that there is. A language that lacks the pieces of a line
    that is cut is refused, or the storyteller would read that line whole and nobody would be told; `every_cut=False` lets it through."""
    voices = load_voices(book)
    texts = {code: lines_in(code, night=night, book=book) for code in LANGUAGES}
    table = speaks_file(part, book.folder, night)
    speaks = load_speaks(table, numbers_of(part, night, book), voices, texts)
    if every_cut and (without := lacks_pieces(speaks, language)):
        raise Plain(f"{table.name} does not say where line {without[0]} is cut in {LANGUAGES[language].name}: give its pieces there first, for {len(without)} lines in all.")
    return read_by(speaks, language, lines, voices)


def _tell_who_says_how_much(todo, read):
    by = defaultdict(list)
    for voice, words in [piece for number in todo for piece in read[number]]:
        by[voice].append(len(words))
    for voice, long in by.items():
        tell(f"  {voice}: {len(long)} pieces, {sum(long)} characters")


def _record(args, env, make_client, data):
    book, night = chosen(args)
    lines = part_in(args.lang, args.part, night=night, book=book)
    ledger = Ledger(data / "ledger.jsonl", args.limit)
    folder = book.kept_in(data, "sound", night)
    read = voices_of(book, night, args.part, args.lang, lines)
    todo = Recorder(None, ledger, folder).missing(args.lang, lines, read)
    characters = sum(len(words) for number in todo for _, words in read[number])
    cost = speech_cost(characters)
    tell(
        f"{book.called(night)}, part {args.part} in {LANGUAGES[args.lang].name}: {len(todo)} lines of {len(lines)} lines to record, "
        f"{characters} characters, {rupees(cost)} (the ledger holds Rs {ledger.spent():.2f}, the limit is Rs {args.limit:.2f})."
    )
    _tell_who_says_how_much(todo, read)
    if not args.yes:
        tell("Nothing was sent. Add --yes to send it.")
        return
    ledger.check(cost)
    recorder = Recorder(make_client(env) if todo else None, ledger, folder)
    recorder.record(args.lang, lines, read)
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
