"""The nights that are in the app: how their files are called, which lines each has, its parts, and its lines in each language.

The table of the books and of their nights is in `book/books.py`, and is handed on here. Whoever names no book means the first, and whoever names no night
its Night One. The files of another book are found by its folder: `text_file("en", book.folder)`.
"""

import json
from pathlib import Path

from book.books import BOOKS, FIRST, Book, OneNight, add_book_arguments, book_of, chosen, name_of  # noqa: F401 (handed on)
from book.cut import FOLDER, frozen_file, read_rows
from book.sarvam import Plain

NIGHTS = FIRST.nights
NIGHT, PARTS = NIGHTS[1].name, NIGHTS[1].parts


def numbers_of(part, night=1, book=FIRST):
    """The numbers of a part's lines, or a plain refusal."""
    parts = book.nights[night].parts
    if part not in parts:
        raise Plain(f"Night {night} has no part {part}: it has {' and '.join(map(str, parts))}.")
    return parts[part]


def text_file(language, folder=FOLDER, night=1):
    return Path(folder) / f"{name_of(night)}.{language}.tsv"


def second_read_file(language, folder=FOLDER, night=1):
    return Path(folder) / f"{name_of(night)}.{language}.second-read.tsv"


def times_file(language, part, folder=FOLDER, night=1):
    return Path(folder) / f"{name_of(night)}.{language}.part-{part}.times.json"


def lines_in(language, folder=None, night=1, book=FIRST):
    """{number: line} of what is made of the night in this language so far; the frozen lines for the language it was written in."""
    path = frozen_file(night, book) if language == book.original else text_file(language, folder or book.folder, night)
    return read_rows(path.read_text(encoding="utf-8")) if path.exists() else {}


def lines_of_the_book(language, folder=None, book=FIRST):
    """The same of all nights: the numbers go on from one to the next, so no line takes another's place."""
    return {number: line for night in book.nights for number, line in lines_in(language, folder, night, book).items()}


def part_in(language, part, folder=None, night=1, book=FIRST):
    """The lines of one part, all of them, or a plain refusal."""
    numbers, lines = numbers_of(part, night, book), lines_in(language, folder, night, book)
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
    """For a command that knows the first book alone."""
    parser.add_argument("--night", type=int, default=1, choices=list(NIGHTS), help="which night; 1 if left out")


def add_part_arguments(parser):
    add_book_arguments(parser)
    parser.add_argument("--part", required=True, type=int, help="which part of the night")
