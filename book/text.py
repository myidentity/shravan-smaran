"""Put a night into a language: a first text, a second read, and the checks of the code.

    python -m book.text --lang en --part 2                     (sends nothing: shows the count and the cost)
    python -m book.text --lang en --part 2 --yes --limit 20    (sends, and costs)
    python -m book.text --lang en --part 2 --doubt 300 --yes   (has the model read a doubted line once more)
    python -m book.text --lang en --part 2 --anew 300 --yes    (has it make a line anew that the second read leaves as it was)
    python -m book.text --lang en --part 2 --at-a-time 3 --yes (three lines in a request, where the model thinks past its limit over a whole batch)

`--night 2` is for Night Two; Night One if left out. `--book hungry_stones` is for the second book; the first if left out.

English comes first, from the Marathi, with the model thinking. Every other language is made from the Marathi AND
that English together. (Of a book that was written in another language, read that one for Marathi, here and below.) Each batch, of 14 lines or of as
many as the table of the books says, then gets a second read: the model is shown the Marathi and the text
and answers with the lines that say something else, put right. When the second read changes more than half of a
batch, the batch has slipped (each line carries another line's words) and is made again whole.

Every batch that is made is kept in `data/`, so a run that stops goes on where it was and pays for nothing twice.
"""

import argparse
import hashlib
import json
import os
import re
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from book import made, prompts
from book.books import FIRST, chosen
from book.checks import fault_in
from book.languages import LANGUAGES
from book.ledger import DATA, Ledger, add_limit_argument
from book.names import names_for, names_in
from book.night import add_part_arguments, lines_in, lines_of_the_book, numbers_of, part_in, second_read_file, text_file, write_json, write_lines
from book.prices import rupees, sarvam_105b_cost
from book.rows import MOST_GOES_AGAIN, as_rows, ask_until_good, batches, judge, rows_in
from book.sarvam import NO_RETRIES_BY_THE_KIT, PATIENT, Plain, ask, client_from_environment, run_plainly, tell

MODEL = "sarvam-105b"
# The English is thought over longest, because every other language leans on it.
THINKING_LONGEST, THINKING, NOT_THINKING = "high", "medium", None
MOST_TOKENS_OUT = 16384  # what the model thinks counts too, and it thinks 6,000 to 14,000 tokens a batch
SECONDS_TO_WAIT = 300
BATCHES_AT_ONCE = 8
LINES_AROUND = 5
NOTHING_WRONG = "OK"

# For the estimate before a run: tokens in and out of one batch, first text and second read together.
USUAL_TOKENS_IN, USUAL_TOKENS_OUT = 4000, 14000


class Maker:
    """Makes the batches of one night. `english` is empty while the English itself is being made. `at_a_time`: how many lines of a batch stand in one request; all of them if left out."""

    def __init__(self, client, ledger, marathi, english, names, work, sleep=time.sleep, night=1, book=FIRST, at_a_time=None):
        self.client, self.ledger, self.sleep, self.night, self.book = client, ledger, sleep, night, book
        self.marathi, self.english, self.names = marathi, english, names
        self.work, self.at_a_time = Path(work), at_a_time

    def batch(self, language, numbers):
        """One batch, first text and second read; from `data/` when it is there and made from the same lines."""
        if kept := self._kept(language, numbers):
            return self._judged_again(language, numbers, kept)
        batch = self._make(language, numbers) | {"made_from": self._made_from(language, numbers)}
        write_json(self._file(language, numbers), batch)
        return batch

    def _kept(self, language, numbers):
        """The batch as it is kept in `data/`, or None where there is none that was made from the same lines."""
        path = self._file(language, numbers)
        kept = _with_numbers(json.loads(path.read_text(encoding="utf-8"))) if path.exists() else None
        return kept if kept and kept["made_from"] == self._made_from(language, numbers) else None

    def _judged_again(self, language, numbers, batch):
        """A kept batch; lines that do not pass the checks as they are now are made again, alone."""
        refused = self._refused(language, batch)
        return self._with(language, numbers, batch, self._from_the_start(language, refused)) if refused else batch

    def _refused(self, language, batch):
        fault_of = self._fault_of(language)
        return [number for number, line in batch["lines"].items() if fault_of(number, line)]

    def make_anew(self, language, todo, lines):
        """The batches of `todo`, some lines of theirs made from the start, and with them those that no longer pass. Whichever batches these stand in,
        one request makes their first text and one gives it the second read: the model thinks as long over two lines as over fourteen."""
        kept = [batch for numbers in todo if (batch := self._kept(language, numbers))]
        lines = {number for batch in kept for number in (*self._refused(language, batch), *lines) if number in batch["lines"]}
        for some in batches(sorted(lines), self.book.at_once):
            made_new = self._from_the_start(language, some)
            for numbers in todo:
                if set(some) & set(numbers):
                    self._with(language, numbers, self._kept(language, numbers), made_new)
        return [self.batch(language, numbers) for numbers in todo]

    def _from_the_start(self, language, lines):
        """Their first text, and what the second read makes of it. The first text is kept until that is there: what was paid for is not lost with the answer after it."""
        path, made_from = self._file(language, lines).with_suffix(".first.json"), self._made_from(language, lines)
        there = _with_numbers(json.loads(path.read_text(encoding="utf-8"))) if path.exists() else {}
        first = there["lines"] if there.get("made_from") == made_from else self._first_text(language, lines)
        write_json(path, {"lines": first, "made_from": made_from})
        read = self._second_read(language, lines, first)
        path.unlink()
        return (first, *read)

    def _with(self, language, numbers, batch, made_new):
        """The batch with those of the new lines that are its own."""
        first, changes, doubted = ({n: line for n, line in some.items() if n in batch["lines"]} for some in made_new)
        changed = {number: pair for number, pair in batch["changed"].items() if number not in first}
        changed |= {number: [first[number], line] for number, line in changes.items()}
        batch = {**batch, "lines": batch["lines"] | first | changes, "changed": changed, "doubted": doubted}
        write_json(self._file(language, numbers), batch)
        return batch

    def read_again(self, language, numbers, doubted):
        """A further second read of some doubted lines of a batch that is made; the first text stays on record."""
        batch = self.batch(language, numbers)
        changes, refused = self._second_read(language, doubted, batch["lines"], doubted=True)
        for number, line in changes.items():
            first = batch["changed"].get(number, [batch["lines"][number]])[0]
            batch["changed"][number] = [first, line]
        batch = {**batch, "lines": batch["lines"] | changes, "doubted": batch["doubted"] | refused}
        write_json(self._file(language, numbers), batch)
        return batch

    def _file(self, language, numbers):
        return self.work / language / f"{numbers[0]:03d}-{numbers[-1]:03d}.json"

    def _make(self, language, numbers):
        for slipped in range(1 + MOST_GOES_AGAIN):
            first, changes, doubted = self._from_the_start(language, numbers)
            if len(changes) * 2 <= len(numbers):
                changed = {number: [first[number], line] for number, line in changes.items()}
                return {"lines": first | changes, "changed": changed, "doubted": doubted, "slipped": slipped}
        raise Plain(
            f"Lines {numbers[0]} to {numbers[-1]} in {language} slipped {MOST_GOES_AGAIN + 1} times: "
            "the second read changed more than half of them each time."
        )

    def _first_text(self, language, numbers):
        def ask_for(todo, faults):
            return self._chat(
                prompts.translate_task(
                    language,
                    todo,
                    names_in(todo, self.marathi, self.names),
                    as_rows(self.marathi, todo),
                    from_english=self._uses_english(language),
                    night=self.night,
                    book=self.book,
                ),
                prompts.translate_request(
                    as_rows(self.marathi, todo),
                    self._english_rows(language, todo),
                    "" if self._uses_english(language) else self._around(todo),
                    faults,
                    self.book,
                ),
                THINKING_LONGEST if language == "en" else NOT_THINKING,
            )

        return ask_until_good(by_halves(ask_for, self.at_a_time), numbers, self._fault_of(language))

    def _second_read(self, language, numbers, text, doubted=False):
        """The lines the second read puts right, and those it could not put right in a form the checks let through."""
        changes, refused = {}, {}
        pieces = [(some, {}, 0) for some in batches(numbers, self.at_a_time or len(numbers))]  # the lines, what was wrong with the last answer for them, goes so far
        while pieces:
            todo, faults, goes = pieces.pop(0)
            if goes > MOST_GOES_AGAIN:
                if not faults:
                    raise Plain(f"The second read of lines {todo[0]} to {todo[-1]} in {language} gave no usable answer.")
                refused |= faults
                continue
            answer = self._ask_second_read(language, todo, text, faults, doubted)
            if answer is None and len(todo) > 1:  # it thought too long: half as many lines at a time
                half = len(todo) // 2
                pieces += [(todo[:half], {}, goes + 1), (todo[half:], {}, goes + 1)]
                continue
            nothing_wrong = answer is not None and _says_nothing_is_wrong(answer)
            named = [] if answer is None or nothing_wrong else list(rows_in(answer)[0])
            if not nothing_wrong and (not named or any(number not in todo for number in named)):
                pieces.append((todo, faults, goes + 1))
                continue
            good, faults = judge(answer, named, self._fault_of(language)) if named else ({}, {})
            changes |= {number: line for number, line in good.items() if line != text[number]}
            if faults:
                pieces.append((list(faults), faults, goes + 1))
        return changes, refused

    def _ask_second_read(self, language, todo, text, faults, doubted):
        names, marathi_rows = names_in(todo, self.marathi, self.names), as_rows(self.marathi, todo)
        return self._chat(
            prompts.second_read_task(language, names, marathi_rows, doubted, self.night, self.book),
            prompts.second_read_request(
                marathi_rows,
                self._english_rows(language, todo),
                as_rows(text, todo),
                language,
                self._around(todo),
                faults,
                self.book,
            ),
            THINKING_LONGEST if doubted else THINKING,
        )

    def _around(self, numbers):
        """The Marathi just before and just after these lines, so that the model knows who is speaking to whom."""
        near = {here for number in numbers for here in range(number - LINES_AROUND, number + LINES_AROUND + 1)}
        return "\n".join(self.marathi[number] for number in sorted(near - set(numbers)) if number in self.marathi)

    def _fault_of(self, language):
        return lambda number, line: fault_in(number, line, language, self.marathi, self.names)

    def _uses_english(self, language):
        return language != "en"

    def _english_rows(self, language, numbers):
        return as_rows(self.english, numbers) if self._uses_english(language) else ""

    def _made_from(self, language, numbers):
        rows = as_rows(self.marathi, numbers) + "\n" + self._english_rows(language, numbers)
        return hashlib.sha256(rows.encode("utf-8")).hexdigest()[:16]

    def _chat(self, task, request, thinking):
        return chat(self.client, self.ledger, "text", task, request, thinking, self.sleep)


def by_halves(ask_for, at_a_time=None):
    """The same question; but where the model thought too long to answer it, it is asked for half as many lines at a time. `at_a_time`: so many are asked for from the start."""

    def ask(todo, faults):
        if at_a_time and len(todo) > at_a_time:
            return in_pieces(batches(todo, at_a_time), faults)
        answer = ask_for(todo, faults)
        if answer is not None or len(todo) == 1:
            return answer
        half = len(todo) // 2
        return in_pieces((todo[:half], todo[half:]), faults)

    def in_pieces(pieces, faults):
        return "\n".join(ask(some, {number: faults[number] for number in some if number in faults}) or "" for some in pieces)

    return ask


def chat(client, ledger, command, task, request, thinking, sleep=time.sleep):
    """One request to the model: its answer's text, or None when it was cut off at the token limit."""
    messages = [{"role": "system", "content": task}, {"role": "user", "content": request}]
    most = sarvam_105b_cost(len((task + request).encode("utf-8")), MOST_TOKENS_OUT)
    with ledger.hold(command, MODEL, most) as entry:
        answer = ask(
            lambda: client.chat.completions(
                model=MODEL,
                messages=messages,
                reasoning_effort=thinking,
                max_tokens=MOST_TOKENS_OUT,
                request_options={**NO_RETRIES_BY_THE_KIT, "timeout_in_seconds": SECONDS_TO_WAIT},
            ),
            sleep,
            waits=PATIENT,
        )
        if answer.usage is None:
            entry.settle("tokens not reported, entered at the most it can have cost", most)
        else:
            tokens_in, tokens_out = answer.usage.prompt_tokens, answer.usage.completion_tokens
            entry.settle(f"{tokens_in} tokens in, {tokens_out} out", sarvam_105b_cost(tokens_in, tokens_out))
    if not answer.choices or answer.choices[0].finish_reason == "length":
        return None
    return answer.choices[0].message.content or ""


def _says_nothing_is_wrong(answer):
    return answer.strip().strip(".").upper() in ("", NOTHING_WRONG)


def _with_numbers(batch):
    """JSON turns the line numbers into strings; turn them back."""
    return {key: {int(n): v for n, v in value.items()} if isinstance(value, dict) else value for key, value in batch.items()}


DANDA, ENDS_WITH_A_DANDA = "।", ("bn", "hi")
I_ALONE = re.compile(r"(?<![\w.'’-])i(?![\w-]|\.\w)")


def with_its_own_stop(line, language, original):
    """Bengali ends a sentence with a danda, and a model that has just read it sometimes writes one in a language that has a full stop."""
    return line.replace(DANDA, ".") if original == "bn" and language not in ENDS_WITH_A_DANDA else line


def with_its_capitals(number, line, written):
    """A letter alone, and never a word: Bengali has no capitals, and a model that has just read it sometimes begins an English sentence small, or writes "i". `written`: the lines as they
    were written, by which one knows whether this one begins a sentence or goes on with the one before it."""
    line = I_ALONE.sub("I", line)
    before = written.get(number - 1)
    return line[0].upper() + line[1:] if before is None or before.endswith(DANDA) else line


def write_part(language, part, batch_list, folder=None, night=1, book=FIRST):
    """Put the batches of one part into the language's file, and the changed lines into the second read's file."""
    folder = folder or book.folder
    lines, numbers = lines_in(language, folder, night, book), numbers_of(part, night, book)
    changes = {}
    path = second_read_file(language, folder, night)
    if path.exists():
        rows = (row.split("\t") for row in path.read_text(encoding="utf-8").splitlines()[1:])
        changes = {int(number): (was, now) for number, was, now in rows if int(number) not in numbers}
    written = lines_of_the_book(book.original, book=book) if book.original == "bn" and language == "en" else None

    def as_it_is_written(number, line):
        line = with_its_own_stop(line, language, book.original)
        return with_its_capitals(number, line, written) if written else line

    for batch in batch_list:
        lines |= {number: as_it_is_written(number, line) for number, line in batch["lines"].items()}
        changes |= {number: tuple(as_it_is_written(number, line) for line in pair) for number, pair in batch["changed"].items()}
    write_lines(text_file(language, folder, night), lines)
    rows = "".join(f"{number}\t{was}\t{now}\n" for number, (was, now) in sorted(changes.items()))
    path.write_text("line\tas it was\tas it is\n" + rows, encoding="utf-8")


def _arguments(argv):
    parser = argparse.ArgumentParser(prog="python -m book.text", description="Put a night into a language.")
    parser.add_argument("--lang", required=True, choices=[code for code in LANGUAGES if code != "mr"])
    add_part_arguments(parser)
    parser.add_argument("--doubt", type=int, nargs="+", default=[], help="have these lines read once more")
    parser.add_argument("--anew", type=int, nargs="+", default=[], help="have these lines made anew, each with its second read")
    parser.add_argument("--at-a-time", type=int, metavar="LINES", help="so many lines in one request, where the model thinks too long over a whole batch")
    add_limit_argument(parser)
    return parser.parse_args(argv)


def _asked_for(args, todo, at_once):
    """How many lines a run is about, and in how many batches they are sent."""
    if args.anew:
        return len(args.anew), len(batches(args.anew, at_once))
    if args.doubt:
        return len(args.doubt), sum(not set(args.doubt).isdisjoint(numbers) for numbers in todo)
    return sum(map(len, todo)), len(todo)


def _text(args, env, make_client, data):
    book, night = chosen(args)
    if args.lang not in book.into:
        raise Plain(f"The book {book.key} is put into {' and '.join(LANGUAGES[code].name for code in book.into)} only.")
    english = part_in("en", args.part, night=night, book=book) if args.lang != "en" else {}
    names = names_for(args.lang, book)
    todo = batches(numbers_of(args.part, night, book), book.at_once)
    lines, sent = _asked_for(args, todo, book.at_once)
    usual = sent * sarvam_105b_cost(USUAL_TOKENS_IN, USUAL_TOKENS_OUT)
    ledger = Ledger(data / "ledger.jsonl", args.limit)
    tell(
        f"{book.called(night)}, part {args.part} into {LANGUAGES[args.lang].name}: {lines} lines in {sent} batches, "
        f"each made and then read again by {MODEL}: about {rupees(usual)} "
        f"(the ledger holds Rs {ledger.spent():.2f}, the limit is Rs {args.limit:.2f})."
    )
    if not args.yes:
        tell("Nothing was sent. Add --yes to send it.")
        return
    ledger.check(usual)
    written = lines_in(book.original, night=night, book=book)
    maker = Maker(make_client(env), ledger, written, english, names, book.kept_in(data, "text", night), night=night, book=book, at_a_time=args.at_a_time)
    before = ledger.spent()

    def make(numbers):
        doubted = [number for number in numbers if number in args.doubt]
        return maker.read_again(args.lang, numbers, doubted) if doubted else maker.batch(args.lang, numbers)

    if args.anew:
        maker.make_anew(args.lang, todo, args.anew)
    with ThreadPoolExecutor(BATCHES_AT_ONCE) as pool:
        batch_list = list(pool.map(make, todo))
    write_part(args.lang, args.part, batch_list, night=night, book=book)
    made.refresh(night, book=book)
    changed = sum(len(batch["changed"]) for batch in batch_list)
    slipped = sum(batch["slipped"] for batch in batch_list)
    doubted = [number for batch in batch_list for number in batch["doubted"]]
    tell(f"Made. The second read changed {changed} lines; {slipped} batches had slipped and were made again.")
    if doubted:
        tell(f"The second read found these wrong but gave no line that passes the checks: {doubted}.")
    tell(f"This run cost Rs {ledger.spent() - before:.2f}; the ledger holds Rs {ledger.spent():.2f}.")


def main(argv=None, env=None, make_client=client_from_environment, data=DATA):
    args = _arguments(argv)
    env = os.environ if env is None else env
    return run_plainly(lambda: _text(args, env, make_client, Path(data)))


if __name__ == "__main__":
    sys.exit(main())
