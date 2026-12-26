"""One small file for each night that says what is made of it: which part has text and which has sound, in which language.

Whatever offers a language to a reader looks here first. `python -m book.made` writes it anew, with `--night 2` that of
Night Two; the commands that make text and sound do so by themselves.
"""

import argparse
import json
import sys

from book.cut import FOLDER, name_of
from book.languages import LANGUAGES
from book.night import NIGHTS, add_night_argument, lines_in, times_file, write_json


def made_file(night=1):
    return FOLDER / f"{name_of(night)}.made.json"


MADE = made_file()

ABOUT = (
    "The Marathi is the book's own text. Every other language is a translation made by AI (Sarvam's sarvam-105b) and "
    "read again by AI; no reader of the language has checked it. The voice is made by AI (Sarvam's bulbul:v4-flash)."
)


def what_is_made(folder=FOLDER, night=1):
    languages, its_parts = {}, NIGHTS[night].parts
    for language in LANGUAGES.values():
        lines = lines_in(language.code, folder, night)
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
        "about": ABOUT,
        "parts": {str(part): {"lines": [numbers[0], numbers[-1]]} for part, numbers in its_parts.items()},
        "languages": languages,
    }


def refresh(night=1):
    write_json(made_file(night), what_is_made(night=night))


def main(argv=None):
    parser = argparse.ArgumentParser(prog="python -m book.made", description="Write anew what is made of a night.")
    add_night_argument(parser)
    refresh(parser.parse_args(argv).night)


if __name__ == "__main__":
    sys.exit(main())
