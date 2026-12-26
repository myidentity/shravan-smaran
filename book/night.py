"""The nights that are in the app: how their files are called, which lines each has, its parts, and its lines in each language.

Whoever names no night means Night One.
"""

import json
from dataclasses import dataclass
from pathlib import Path

from book.cut import FOLDER, TAKEN, frozen_file, name_of, read_rows
from book.sarvam import Plain


@dataclass(frozen=True)
class OneNight:
    number: int
    parts: dict  # {part: its lines}
    read: int  # the part that the app reads

    @property
    def name(self):
        """How the names of its files begin, and what its folders of sound and of pictures are called."""
        return name_of(self.number)

    @property
    def lines(self):
        """The numbers of all its lines, as `book/cut.py` froze them."""
        return TAKEN[self.number].lines


NIGHTS = {
    # Part two begins where Shyam says "I will tell one memory related to that": he was eight or nine, his mother ill.
    1: OneNight(1, parts={1: range(1, 252), 2: range(252, 355)}, read=2),
    2: OneNight(2, parts={1: TAKEN[2].lines}, read=1),
}
NIGHT, PARTS = NIGHTS[1].name, NIGHTS[1].parts


def numbers_of(part, night=1):
    """The numbers of a part's lines, or a plain refusal."""
    parts = NIGHTS[night].parts
    if part not in parts:
        raise Plain(f"Night {night} has no part {part}: it has {' and '.join(map(str, parts))}.")
    return parts[part]


def text_file(language, folder=FOLDER, night=1):
    return Path(folder) / f"{name_of(night)}.{language}.tsv"


def second_read_file(language, folder=FOLDER, night=1):
    return Path(folder) / f"{name_of(night)}.{language}.second-read.tsv"


def times_file(language, part, folder=FOLDER, night=1):
    return Path(folder) / f"{name_of(night)}.{language}.part-{part}.times.json"


def lines_in(language, folder=FOLDER, night=1):
    """{number: line} of what is made of the night in this language so far; the frozen Marathi for `mr`."""
    path = frozen_file(night) if language == "mr" else text_file(language, folder, night)
    return read_rows(path.read_text(encoding="utf-8")) if path.exists() else {}


def lines_of_the_book(language, folder=FOLDER):
    """The same of all nights: the numbers go on from one to the next, so no line takes another's place."""
    return {number: line for night in NIGHTS for number, line in lines_in(language, folder, night).items()}


def part_in(language, part, folder=FOLDER, night=1):
    """The lines of one part, all of them, or a plain refusal."""
    numbers, lines = numbers_of(part, night), lines_in(language, folder, night)
    missing = [number for number in numbers if number not in lines]
    if missing:
        raise Plain(f"Part {part} of night {night} has no text in {language} yet (line {missing[0]} is missing): run book.text first.")
    return {number: lines[number] for number in numbers}


def write_lines(path, lines):
    rows = "".join(f"{number}\t{lines[number]}\n" for number in sorted(lines))
    Path(path).write_text(rows, encoding="utf-8")


def write_json(path, content):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(content, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def add_night_argument(parser):
    parser.add_argument("--night", type=int, default=1, choices=list(NIGHTS), help="which night; 1 if left out")


def add_part_arguments(parser):
    add_night_argument(parser)
    parser.add_argument("--part", required=True, type=int, help="which part of the night")
