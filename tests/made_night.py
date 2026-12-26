"""A made-up night for the tests: three lines nobody hears, then ten lines, each a second of a plain tone, but for the first
in Kannada, which takes longer.

`night_in(folder)` writes its files just as `book.text` and `book.record` leave the real ones.
"""

import shutil
import subprocess

from book.about import SHEET
from book.cut import FOLDER
from book.night import NIGHT, times_file, write_json, write_lines
from book.reading import Night
from tests.made_cards import cards_in
from tests.made_evening import evening_in
from tests.made_pictures import pictures_in

FIRST, LAST, PART = 4, 13, 2
SECONDS_A_LINE = 1.0
LATER = {"kn": 1.5}  # lines: the Kannada takes so much longer over its first, so each after it begins later than the English one that follows
UNHEARD = {"en": 2, "mr": 3}  # line 2 has no Kannada, line 3 neither Kannada nor English

LINES = {
    "mr": {n: f"ओळ {n} मराठी." for n in range(1, LAST + 1)},
    "en": {
        1: "Once there was a well behind the house.",
        2: "Nobody drank from it.",
        4: "Shyam found a brass key.",
        5: "He hid it under the mat.",
        6: "His mother saw the mat had moved.",
        7: "She said nothing.",
        8: "That night it rained.",
        9: "The well filled to the brim.",
        10: "Shyam asked what the key was for.",
        11: "Mother laughed.",
        12: "It opens the well, she said.",
        13: "And they drank.",
    },
    "kn": {
        1: "ಮನೆಯ ಹಿಂದೆ ಒಂದು ಬಾವಿ ಇತ್ತು.",
        4: "ಶ್ಯಾಮನಿಗೆ ಒಂದು ಹಿತ್ತಾಳೆಯ ಕೀಲಿ ಸಿಕ್ಕಿತು.",
        5: "ಅದನ್ನು ಚಾಪೆಯ ಕೆಳಗೆ ಬಚ್ಚಿಟ್ಟ.",
        6: "ಚಾಪೆ ಸರಿದಿರುವುದನ್ನು ತಾಯಿ ನೋಡಿದಳು.",
        7: "ಅವಳು ಏನೂ ಹೇಳಲಿಲ್ಲ.",
        8: "ಆ ರಾತ್ರಿ ಮಳೆ ಬಂತು.",
        9: "ಬಾವಿ ತುಂಬಿ ಬಂತು.",
        10: "ಕೀಲಿ ಯಾವುದಕ್ಕೆ ಎಂದು ಶ್ಯಾಮ ಕೇಳಿದ.",
        11: "ತಾಯಿ ನಕ್ಕಳು.",
        12: "ಅದು ಬಾವಿಯನ್ನು ತೆರೆಯುತ್ತದೆ ಎಂದಳು.",
        13: "ಅವರು ನೀರು ಕುಡಿದರು.",
    },
    "hi": {n: f"पंक्ति {n}." for n in range(1, LAST + 1)},
    "te": {n: f"వాక్యం {n}." for n in range(1, LAST + 1)},
}
WITH_SOUND = ("en", "kn", "hi")
WHO = "Shyam is a boy. Mother is his mother."


def starts_in(language, lines, seconds_a_line):
    """The second at which each of so many lines starts in this language's sound, and with them where the sound ends."""
    later = LATER.get(language, 0)
    return [0.0, *(round((k + later) * seconds_a_line, 2) for k in range(1, lines + 1))]


def night_in(folder):
    """The made-up night, written into `folder` and opened."""
    texts, sounds = folder / "texts", folder / "sounds"
    texts.mkdir(parents=True)
    for language, lines in LINES.items():
        write_lines(texts / f"{NIGHT}.{language}.tsv", lines)
    (texts / f"{NIGHT}.who.txt").write_text(WHO + "\n", encoding="utf-8")
    shutil.copy(FOLDER / SHEET, texts / SHEET)  # the real one: what a model is given of the book is looked at in the tests
    (texts / f"{NIGHT}.people.txt").write_text("Shyam\n", encoding="utf-8")
    for place, language in enumerate(WITH_SOUND):
        *begins, seconds = starts_in(language, LAST - FIRST + 1, SECONDS_A_LINE)
        starts = {str(FIRST + k): second for k, second in enumerate(begins)}
        write_json(times_file(language, PART, texts), {"language": language, "part": PART, "seconds": seconds, "starts": starts})
        _tone(sounds / language / f"part-{PART}.m4a", seconds, 300 + 100 * place)
    cards_in(texts, sounds, PART)
    pictures_in(texts, PART, FIRST, LAST)
    evening_in(texts, PART)
    return Night(folder=texts, sounds=sounds, part=PART)


def _tone(path, seconds, hertz):
    path.parent.mkdir(parents=True)
    source = f"sine=frequency={hertz}:duration={seconds}"
    subprocess.run(
        ["ffmpeg", "-v", "error", "-f", "lavfi", "-i", source, "-c:a", "aac", "-movflags", "+faststart", str(path)],
        check=True,
    )
