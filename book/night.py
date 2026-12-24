"""Night One's files: where they are, its two parts, its lines in each language."""

import json
from pathlib import Path

from book.cut import FOLDER, FROZEN, read_rows
from book.sarvam import Plain

NIGHT = "night-01"

# Part two begins where Shyam says "I will tell one memory related to that": he was eight or nine, his mother ill.
PARTS = {1: range(1, 252), 2: range(252, 355)}


def text_file(language, folder=FOLDER):
    return Path(folder) / f"{NIGHT}.{language}.tsv"


def second_read_file(language, folder=FOLDER):
    return Path(folder) / f"{NIGHT}.{language}.second-read.tsv"


def times_file(language, part, folder=FOLDER):
    return Path(folder) / f"{NIGHT}.{language}.part-{part}.times.json"


def lines_in(language, folder=FOLDER):
    """{number: line} of what is made in this language so far; the frozen Marathi for `mr`."""
    path = FROZEN if language == "mr" else text_file(language, folder)
    return read_rows(path.read_text(encoding="utf-8")) if path.exists() else {}


def part_in(language, part, folder=FOLDER):
    """The lines of one part, all of them, or a plain refusal."""
    lines = lines_in(language, folder)
    missing = [number for number in PARTS[part] if number not in lines]
    if missing:
        raise Plain(f"Part {part} has no text in {language} yet (line {missing[0]} is missing): run book.text first.")
    return {number: lines[number] for number in PARTS[part]}


def write_lines(path, lines):
    rows = "".join(f"{number}\t{lines[number]}\n" for number in sorted(lines))
    Path(path).write_text(rows, encoding="utf-8")


def write_json(path, content):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(content, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
