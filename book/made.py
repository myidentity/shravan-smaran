"""One small file that says what is made of the night: which part has text and which has sound, in which language.

Whatever offers a language to a reader looks here first. `python -m book.made` writes it anew; the commands that
make text and sound do so by themselves.
"""

import json
import sys

from book.cut import FOLDER
from book.languages import LANGUAGES
from book.night import NIGHT, PARTS, lines_in, times_file, write_json

MADE = FOLDER / f"{NIGHT}.made.json"

ABOUT = (
    "The Marathi is the book's own text. Every other language is a translation made by AI (Sarvam's sarvam-105b) and "
    "read again by AI; no reader of the language has checked it. The voice is made by AI (Sarvam's bulbul:v4-flash)."
)


def what_is_made(folder=FOLDER):
    languages = {}
    for language in LANGUAGES.values():
        lines = lines_in(language.code, folder)
        parts = {}
        for part, numbers in PARTS.items():
            times = times_file(language.code, part, folder)
            seconds = json.loads(times.read_text(encoding="utf-8"))["seconds"] if times.exists() else None
            parts[str(part)] = {
                "text": all(number in lines for number in numbers),
                "sound": seconds is not None,
                "minutes": None if seconds is None else round(seconds / 60, 1),
            }
        languages[language.code] = {"name": language.name, "parts": parts}
    return {
        "about": ABOUT,
        "parts": {str(part): {"lines": [numbers[0], numbers[-1]]} for part, numbers in PARTS.items()},
        "languages": languages,
    }


def refresh():
    write_json(MADE, what_is_made())


if __name__ == "__main__":
    sys.exit(refresh())
