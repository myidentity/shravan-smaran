"""Made-up pictures for the made-up nights (`made_night.py`, and `a_night` in `page_server.py`): four small files a night, each of one colour, and a table of
five rows in which one of them comes back. Night Two's lie in a folder of their own and have other colours, so that a test sees whose picture stands there."""

from PIL import Image

from book.night import write_json
from book.pictures import pictures_file

IN = "made-up"  # their folder: another name than the book's own, so that nobody can take that one for granted
FOLDERS = {1: IN, 2: "made-up-two"}
SIZE = (78, 96)  # a tenth of the real ones, in the same shape
COLOURS = {"01": (196, 88, 60), "02": (70, 130, 90), "03": (60, 90, 170), "04": (210, 170, 60)}
COLOURS_OF_TWO = {"01": (90, 30, 30), "02": (20, 60, 40), "03": (120, 140, 230), "04": (240, 240, 180)}
ROWS = ((0, "01"), (2, "02"), (4, "03"), (5, "02"), (7, "04"))  # how far after the part's first line each begins
COMES_BACK = 5  # the row that is no plate: 02 has had its place in the text


def table_for(first, last, night=1):
    """The table as the book keeps it, for a part of these lines; a short part has fewer rows."""
    rows = [(first + after, name) for after, name in ROWS if first + after <= last]
    return {
        "folder": FOLDERS[night],
        "by_ear": [[line, name] for line, name in rows],
        "plates": [[line, name] for line, name in rows if line != first + COMES_BACK],
    }


def files_in(folder, night=1):
    """The four files, without loss, so that a test can know each by its colour."""
    there = folder / FOLDERS[night]
    there.mkdir(parents=True, exist_ok=True)
    for name, colour in (COLOURS if night == 1 else COLOURS_OF_TWO).items():
        Image.new("RGB", SIZE, colour).save(there / f"{name}.webp", lossless=True)


def pictures_in(texts, part, first, last, night=1):
    """The table and the files beside a night's texts, where the real ones lie."""
    write_json(pictures_file(part, texts, night=night), table_for(first, last, night))
    files_in(texts / "pictures", night)
