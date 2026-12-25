"""The book itself on the pretend phone: the lines of Night One that are read, the table of its pictures and their files, and a made-up sound."""

from book.reading import Night
from tests.page_server import FIRST, a_night

BOOK = Night()
LAST = BOOK.last
LINES = {code: BOOK.lines(code) for code in ("en", "kn")}
A_LINE = 3.6  # seconds: about as long as one of them takes in the book's own sound


def the_book(server, seconds_a_line=A_LINE):
    """The stand-in reads the book itself."""
    table = BOOK.pictures()
    there = server.folder / "pictures" / table.folder
    if not there.exists():
        there.symlink_to(BOOK.picture(table.folder, "01").parent)
    ways = {"by_ear": table.by_ear, "plates": table.plates}
    addresses = {way: {str(line): f"/picture/{table.folder}/{name}.webp" for line, name in rows.items()} for way, rows in ways.items()}
    night = a_night(lines=LAST - FIRST + 1, seconds_a_line=seconds_a_line, texts=LINES)
    server.read({code: {**part, "pictures": addresses} for code, part in night.items()})
