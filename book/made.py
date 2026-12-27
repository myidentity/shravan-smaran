"""One small file for each night that says what is made of it: which part has text and which has sound, in which language.

Whatever offers a language to a reader looks here first. `python -m book.made` writes it anew, with `--night 2` that of
Night Two, with `--book hungry_stones` that of the second book, and so on; the commands that make text and sound do so by themselves.
"""

import argparse
import json
import sys

from book.books import FIRST, add_book_arguments, chosen, name_of
from book.languages import LANGUAGES
from book.night import lines_in, times_file, write_json
from book.sarvam import run_plainly


def made_file(night=1, book=FIRST):
    return book.folder / f"{name_of(night)}.made.json"


MADE = made_file()

ABOUT = (
    "The {original} is the book's own text. Every other language is a translation made by AI (Sarvam's sarvam-105b) and "
    "read again by AI; no reader of the language has checked it. The voice is made by AI (Sarvam's bulbul:v4-flash)."
)
FROM_A_SCAN = (
    "The {original} is the book's own text, read from a scan of its printing by AI (Sarvam's Document AI) and put right in the places that the book's README names. "
    "Every other language is a translation made by AI (Sarvam's sarvam-105b) and read again by AI. No reader of {original} has checked either. "
    "The voice is made by AI (Sarvam's bulbul:v4-flash)."
)


def what_is_made(folder=None, night=1, book=FIRST):
    folder, languages, its_parts = folder or book.folder, {}, book.nights[night].parts
    for language in LANGUAGES.values():
        lines = lines_in(language.code, folder, night, book)
        parts = {}
        for part, numbers in its_parts.items():
            times = times_file(language.code, part, folder, night)
            seconds = json.loads(times.read_text(encoding="utf-8"))["seconds"] if times.exists() else None
            parts[str(part)] = {
                "text": all(number in lines for number in numbers),
                "sound": seconds is not None,
                "minutes": None if seconds is None else round(seconds / 60, 1),
            }
        languages[language.code] = {"name": language.name, "parts": parts}
    return {
        "about": (FROM_A_SCAN if book.scanned else ABOUT).format(original=LANGUAGES[book.original].name),
        "parts": {str(part): {"lines": [numbers[0], numbers[-1]]} for part, numbers in its_parts.items()},
        "languages": languages,
    }


def refresh(night=1, book=FIRST):
    write_json(made_file(night, book), what_is_made(night=night, book=book))


def main(argv=None):
    parser = argparse.ArgumentParser(prog="python -m book.made", description="Write anew what is made of a night.")
    add_book_arguments(parser)
    args = parser.parse_args(argv)

    def write():
        book, night = chosen(args)
        refresh(night, book)

    return run_plainly(write)


if __name__ == "__main__":
    sys.exit(main())
