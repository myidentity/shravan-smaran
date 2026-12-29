"""Who speaks each line of a part: one table, for the sound only.

`night-01.part-2.speaks.json`: {line: who speaks it}, by the names of `voices.json`. A line that is not in it is the storyteller's. A line that the storyteller
begins and somebody else ends is cut: {line: {language: [[who, words], ...]}}, its pieces in their order. In a language for which it has no pieces the
storyteller reads it whole, and `book.record` refuses to record that language. No letter of the text is in the table alone: the pieces of a line, a space between each two, must be that line. Where the line goes on
close behind a dash, as an old printing sets it, nothing stands between them.
"""

import json
from pathlib import Path

from book.books import name_of
from book.sarvam import Plain
from book.voices import TELLER


def speaks_file(part, folder, night=1):
    return Path(folder) / f"{name_of(night)}.part-{part}.speaks.json"


def load_speaks(path, numbers, voices, texts):
    """The table, held against the part's `numbers`, the `voices` there are and the `texts` ({language: {number: line}}); or a plain refusal.
    Empty where the part has none."""
    if not path.exists():
        return {}
    table = {int(number): row for number, row in json.loads(path.read_text(encoding="utf-8")).items()}
    for number, row in table.items():
        if fault := _fault(number, row, numbers, voices, texts):
            raise Plain(f"{path.name} is not to be used: {fault}.")
    return table


def _fault(number, row, numbers, voices, texts):
    if number not in numbers:
        return f"line {number} is not in this part"
    pieces_in = {} if isinstance(row, str) else row
    speakers = [row] if isinstance(row, str) else [who for pieces in pieces_in.values() for who, _ in pieces]
    if unknown := [who for who in speakers if who not in voices]:
        return f"line {number} is spoken by {unknown[0]}, who has no voice"
    for language, pieces in pieces_in.items():
        if not _are([words for _, words in pieces], texts.get(language, {}).get(number)):
            return f"the pieces of line {number} in {language} are not that line, letter for letter"
    return None


def _are(pieces, line):
    """Whether these pieces are this line."""
    rest = line
    for words in pieces:
        if not words.strip() or not rest or not rest.startswith(words):
            return False
        rest = rest[len(words) :]
        if rest.startswith(" "):
            rest = rest[1:]
        elif rest and not words.endswith("—"):
            return False
    return rest == ""


def lacks_pieces(speaks, language):
    """The numbers of the lines that are cut in some language and not in this one."""
    return [number for number, row in speaks.items() if not isinstance(row, str) and language not in row]


def read_by(speaks, language, lines, voices):
    """{number: [(the name of a voice, what it says), ...]} for every line, in the order in which it is said."""

    def pieces(number, line):
        row = speaks.get(number, TELLER)
        if not isinstance(row, str):
            row = row.get(language, TELLER)
        return [(row, line)] if isinstance(row, str) else row

    return {number: [(voices[who], words) for who, words in pieces(number, line)] for number, line in lines.items()}
