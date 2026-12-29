"""Can the voices of a part be told apart, and does each say its words? Asked before a part is recorded in them.

    python -m book.apart --lang en --part 2 --say 283 326 339                         (sends nothing: shows the count and the cost)
    python -m book.apart --lang en --part 2 --say 283 326 339 --yes --limit 40        (sends, and costs)
    python -m book.apart --lang en --part 2 --say 283 326 339 --try NAME NAME --yes   (other voices of Sarvam's beside the storyteller's: only told)

The storyteller, and everybody who speaks ten lines of the part or more, say the same three lines of it. The pitch of each is measured (`book/pitch.py`): any two
must be three semitones apart. And the machine's ear hears each once: a voice made for another language may not be able to read this one. `--night` and `--book`
as everywhere. What was said is kept in `data/voices/`, by the name of the voice.
"""

import argparse
import math
import os
import sys
from array import array
from collections import Counter
from itertools import combinations
from pathlib import Path

from book.books import chosen
from book.ear import hear
from book.heard import fault_in, names_said
from book.languages import LANGUAGES
from book.ledger import DATA, Ledger, add_limit_argument
from book.night import add_part_arguments, part_in
from book.pitch import APART, apart, pitch_of, too_near
from book.prices import hearing_cost, rupees, speech_cost
from book.record import MOST_REQUESTS_A_MINUTE, Pace, Recorder, voices_of
from book.sarvam import Plain, client_from_environment, run_plainly, tell
from book.sound import RATE, join, samples_in, trimmed, wav
from book.voices import TELLER, load_voices

MUCH = 10  # lines of a part from which on somebody must be known by the voice alone
AT_ONCE = 3
SLOWEST = 8  # letters a second: what the hearing costs at the most is reckoned with it


def who_speaks_much(book, night, part, language, lines):
    """{who: the voice}: the storyteller first, then everybody with so many lines, whole or in a piece."""
    voices = load_voices(book)
    by = voices_of(book, night, part, language, lines, every_cut=False)
    count = Counter(voice for pieces in by.values() for voice in {voice for voice, _ in pieces})
    return {who: voice for who, voice in voices.items() if who == TELLER or count[voice] >= MUCH}


def _said_by(recorder, language):
    """The three lines as a voice said them, one after the other: its recorder keeps nothing else."""
    sounds = sorted((recorder.folder / language).glob("*.wav"))
    return join([trimmed(samples_in(sound.read_bytes())) for sound in sounds])[0]


def _apart(args, env, make_client, data):
    book, night = chosen(args)
    lines = part_in(args.lang, args.part, night=night, book=book)
    if strange := [number for number in args.say if number not in lines]:
        raise Plain(f"Line {strange[0]} is not in this part.")
    said = {number: lines[number] for number in args.say}
    voices = {TELLER: load_voices(book)[TELLER]} | {name: name for name in args.tried} if args.tried else who_speaks_much(book, night, args.part, args.lang, lines)
    ledger, there = Ledger(data / "ledger.jsonl", args.limit), book.kept_in(data, "voices") / "-".join(map(str, args.say))
    recorders = {voice: Recorder(None, ledger, there / voice, at_once=AT_ONCE) for voice in voices.values()}
    read = {voice: {number: [(voice, line)] for number, line in said.items()} for voice in recorders}
    todo = [line for voice, recorder in recorders.items() for line in recorder.missing(args.lang, said, read[voice]).values()]
    letters = sum(map(len, said.values()))
    cost = speech_cost(sum(map(len, todo))) + len(voices) * hearing_cost(letters / SLOWEST)
    tell(f"{len(voices)} voices in {LANGUAGES[args.lang].name}: {len(todo)} lines to say, and each to be heard once: {rupees(cost)} at the most.")
    if not args.yes:
        tell("Nothing was sent. Add --yes to send it.")
        return
    ledger.check(cost)
    client, pace, names = make_client(env), Pace(MOST_REQUESTS_A_MINUTE), names_said(book, night, said, args.lang)
    pitches, faults = {}, {}
    for who, voice in voices.items():
        recorders[voice].client = client
        recorders[voice].record(args.lang, said, read[voice])
        samples = _said_by(recorders[voice], args.lang)
        heard = hear(client, ledger, pace, wav(samples), args.lang, names, len(samples) / RATE)
        pitches[who], faults[who] = pitch_of(samples), fault_in(heard, [(voice, " ".join(said.values()))])
        tell(f"  {who}: {voice}, {pitches[who]:.0f} Hz, {_loudness(samples):.1f} dB, {len(samples) / RATE:.1f} s; {faults[who] or 'says its words'}")
    _judge(pitches, faults, LANGUAGES[args.lang].name, bool(args.tried))


def _loudness(samples):
    """Of what is said, without its pauses, below the loudest that a file can hold."""
    loud = array("h", (sample for sample in samples if abs(sample) > 200))
    return 10 * math.log10(sum(sample * sample for sample in loud) / len(loud)) - 90.3


def _judge(pitches, faults, language, only_tried):
    pairs = combinations(sorted(pitches), 2) if not only_tried else ((who, TELLER) for who in pitches if who != TELLER)
    for one, other in pairs:
        tell(f"  {one} and {other}: {abs(apart(pitches[one], pitches[other])):.1f} semitones")
    if only_tried:
        return
    if mumbling := [who for who, fault in faults.items() if fault]:
        raise Plain(f"In {language} these do not say their words, and need another voice: {', '.join(mumbling)}.")
    if near := too_near(dict(sorted(pitches.items()))):
        pairs = "; ".join(f"{one} and {other} ({between:.1f} semitones)" for one, other, between in near)
        raise Plain(f"In {language} these cannot be told apart, for less than {APART:.0f} semitones lie between them: {pairs}.")


def main(argv=None, env=None, make_client=client_from_environment, data=DATA):
    parser = argparse.ArgumentParser(prog="python -m book.apart", description="Whether the voices of a part can be told apart.")
    parser.add_argument("--lang", required=True, choices=list(LANGUAGES))
    add_part_arguments(parser)
    parser.add_argument("--say", type=int, nargs=3, required=True, metavar="LINE", help="the three lines of the part that each of them says")
    parser.add_argument("--try", dest="tried", nargs="+", metavar="VOICE", help="other voices of Sarvam's: each beside the storyteller's")
    add_limit_argument(parser)
    args = parser.parse_args(argv)
    env = os.environ if env is None else env
    return run_plainly(lambda: _apart(args, env, make_client, Path(data)))


if __name__ == "__main__":
    sys.exit(main())
