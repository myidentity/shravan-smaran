"""The marks of speech of a translation, set by code as the line has them that was written: no word changes, and nothing is sent. Free.

    python -m book.marks --book koti_chennaya --lang en

A speech of the third book is spread over several lines, and a model that puts them into English closes it at each line's end and opens it again at the next. So:

1. Every mark of speech is a curly one.
2. A speech opens and closes in the lines in which it does so in the book's own language. A mark that the model set where the book has none goes; one that it left
   out cannot be guessed, and the line is named. A speech that the book sets between single marks has single ones.
3. A line that goes on after a comma or a semicolon begins with a small letter, and so does one of `GOES_ON`; but one that opens a speech keeps its own. One that comes after the end of a sentence begins with a large one.
4. One spelling is the same in every line: `SPELLED`.

What was changed stands in the second read's file, each line under "marks".
"""

import argparse
import re
import sys

from book.books import add_book_arguments, chosen
from book.night import lines_in, second_read_file, text_file, write_lines
from book.sarvam import Plain, run_plainly, tell

BY = "marks: code, and no word changed"
HEAD = "line\tas it was\tas it is\tput right by\n"
GOES_ON = {"koti_chennaya": (20066, 20080)}  # lines in which a sentence goes on after a cry or a question that somebody shouted
SPELLED = {"labor": "labour"}
ENDS_A_SENTENCE = re.compile("[.?!][”’']?$")
DOUBLE = re.compile("[“”\"]")
AN_OPENING_ONE, A_CLOSING_ONE = re.compile(r"(?<![^\s(—])'(?=\S)"), re.compile(r"(?<=[^\s])'(?![^\s,.;:!?)])")  # and no apostrophe inside a word


def marks_of(line):
    """The marks of speech of a line that somebody wrote, in their order."""
    return "".join(re.findall("[“”]", line))


def fault_in(line, written):
    """What is wrong with the marks of a line, or None."""
    return None if marks_of(line) == marks_of(written) and '"' not in line else f"its marks are {marks_of(line) or 'none'} and the book has {marks_of(written) or 'none'}"


def put_marks(line, written):
    """The line with the marks of speech where the written one has them."""
    wanted, places = marks_of(written), [mark.start() for mark in DOUBLE.finditer(line)]
    if not wanted and places and len(places) == len(AN_OPENING_ONE.findall(written)) + len(A_CLOSING_ONE.findall(written)):
        wanted = "‘’" * (len(places) // 2)
    if len(places) > len(wanted) and places[0] == 0 and not wanted.startswith("“"):
        line, places = line[1:], [place - 1 for place in places[1:]]
    if len(places) > len(wanted) and line[places[-1] + 1 :] in ("", ".") and not wanted.endswith("”"):
        line, places = line[: places[-1]] + line[places[-1] + 1 :], places[:-1]
    if len(places) != len(wanted):
        raise Plain(f"There is no mark, or one too many, for each that the book has in: {line}")
    letters = list(line)
    for place, mark in zip(places, wanted):
        letters[place] = mark
    return A_CLOSING_ONE.sub("’", AN_OPENING_ONE.sub("‘", "".join(letters))) if AN_OPENING_ONE.search(line) else "".join(letters)


def with_marks(lines, written, goes_on=()):
    """All lines, each with its marks, its first letter as small as it should be, and its spelling."""
    changed = {}
    for number, line in lines.items():
        now, before = put_marks(line, written[number]), written.get(number - 1, "")
        small = number in goes_on or before.endswith((",", ";")) and not now.startswith("“")
        if small or ENDS_A_SENTENCE.search(before):
            first = re.search(r"\w", now).start()
            now = now[:first] + (now[first].lower() if small else now[first].upper()) + now[first + 1 :]
        for one, other in SPELLED.items():
            now = re.sub(rf"\b{one}\b", other, now)
        changed[number] = now
    return changed


def _mark(args):
    book, night = chosen(args)
    if args.lang not in book.into:
        raise Plain(f"The book {book.key} is not put into {args.lang}.")
    lines, written = lines_in(args.lang, night=night, book=book), lines_in(book.original, night=night, book=book)
    now = with_marks(lines, written, GOES_ON.get(book.key, ()))
    changed = [number for number in lines if lines[number] != now[number]]
    file = second_read_file(args.lang, book.folder, night)
    rows = [row.split("\t") for row in file.read_text(encoding="utf-8").splitlines()[1:]]
    rows += [[str(number), lines[number], now[number], BY] for number in changed]
    write_lines(text_file(args.lang, book.folder, night), now)
    file.write_text(HEAD + "".join("\t".join(row) + "\n" for row in sorted(rows, key=lambda row: int(row[0]))), encoding="utf-8")
    tell(f"{len(changed)} lines have their marks now: {', '.join(map(str, changed))}." if changed else "Every line has its marks.")


def main(argv=None):
    parser = argparse.ArgumentParser(prog="python -m book.marks", description="Set the marks of speech as the written line has them.")
    parser.add_argument("--lang", required=True)
    add_book_arguments(parser)
    args = parser.parse_args(argv)
    return run_plainly(lambda: _mark(args))


if __name__ == "__main__":
    sys.exit(main())
