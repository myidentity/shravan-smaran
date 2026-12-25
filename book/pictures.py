"""The pictures of a night's part: at which line each comes. One table for every language, kept beside the book's texts; no second of a sound is in it.

`by_ear`: while the book is read to somebody, a picture stands from its line until the next row's; one may come back. `plates`: for whoever reads by
eye each stands once in the text, right after its line. A plate is always a row of `by_ear` too, so both roads show the same picture at a line.
"""

import json
import re
from dataclasses import dataclass, field
from pathlib import Path

from book.cut import FOLDER
from book.night import NIGHT
from book.sarvam import Plain

A_FOLDER = re.compile(r"[a-z0-9-]+")
A_NAME = re.compile(r"[0-9]{2}")


@dataclass(frozen=True)
class Pictures:
    """`by_ear` and `plates` are {line: name}, in the book's order."""

    folder: str = ""
    by_ear: dict = field(default_factory=dict)
    plates: dict = field(default_factory=dict)


def pictures_file(part, folder=FOLDER):
    return Path(folder) / f"{NIGHT}.part-{part}.pictures.json"


def picture_file(folder, inside, name):
    """Where a picture lies beside the texts, or None for what can be no picture's address: both words come from whoever asks."""
    if not (A_FOLDER.fullmatch(inside) and A_NAME.fullmatch(name)):
        return None
    return Path(folder) / "pictures" / inside / f"{name}.webp"


def load_pictures(path, first, last):
    """The table of a part that goes from line `first` to `last`; one without a row where there is no file. A wrong one is refused."""
    path = Path(path)
    if not path.exists():
        return Pictures()
    table = json.loads(path.read_text(encoding="utf-8"))
    fault = next(_faults(table, first, last), None)
    if fault:
        raise Plain(f"The table {path.name} cannot be used: {fault}.")
    return Pictures(table["folder"], dict(table["by_ear"]), dict(table["plates"]))


def _faults(table, first, last):
    if not A_FOLDER.fullmatch(table["folder"]):
        yield f"{table['folder']!r} is no name of a folder"
    for rows in (table["by_ear"], table["plates"]):
        yield from _faults_of_rows(rows, first, last)
    seen = set()
    for row in table["plates"]:
        if row not in table["by_ear"]:
            yield f"the plate {row} is no row of by_ear"
        if row[1] in seen:
            yield f"{row[1]} is twice among the plates"
        seen.add(row[1])


def _faults_of_rows(rows, first, last):
    before = None
    for line, name in rows:
        if type(line) is not int or not first <= line <= last:
            yield f"{line!r} is no line of the part"
        if before is not None and line <= before:
            yield f"{line} comes after {before}"
        if not isinstance(name, str) or not A_NAME.fullmatch(name):
            yield f"{name!r} is not two digits"
        before = line
