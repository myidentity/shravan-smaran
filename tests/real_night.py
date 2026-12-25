"""The book's own night with a made-up sound, for the walks: its real lines, its real table of pictures and the files themselves; and for each language
a plain tone in which every line takes the same short while. Kannada takes longer over a line than English, as it does in the real sound."""

import shutil

from book.cut import FOLDER
from book.night import times_file, write_json
from book.reading import Night
from tests.made_night import _tone

PART = 2
A_LINE = {"en": 0.35, "kn": 0.42}  # seconds


def the_books_night(folder):
    """Written into `folder` and opened."""
    texts, sounds, book = folder / "texts", folder / "sounds", Night()
    texts.mkdir(parents=True)
    for file in FOLDER.iterdir():  # everything but the times and the sound, which are made up here
        if file.is_file() and "times" not in file.name and file.suffix != ".m4a":
            shutil.copy(file, texts / file.name)
    (texts / "pictures").symlink_to(FOLDER / "pictures")
    for place, (language, each) in enumerate(A_LINE.items()):
        starts = {str(line): round((line - book.first) * each, 2) for line in range(book.first, book.last + 1)}
        seconds = round((book.last - book.first + 1) * each, 2)
        write_json(times_file(language, PART, texts), {"language": language, "part": PART, "seconds": seconds, "starts": starts})
        _tone(sounds / language / f"part-{PART}.m4a", seconds, 300 + 100 * place)
    return Night(folder=texts, sounds=sounds, part=PART)
