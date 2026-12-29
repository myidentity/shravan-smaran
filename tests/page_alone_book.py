"""The book itself on the pretend phone: the lines of both nights that are read, the tables of their pictures and the files, what Night Two is called, and a made-up sound."""

from book.reading import Night
from tests.page_hindi import hindi_too
from tests.page_server import FIRST, a_night, the_night_after

BOOK = Night()
ONE, TWO = BOOK.in_the_making(1), BOOK.in_the_making(2)
LAST = ONE.last
LINES = {code: BOOK.lines(code) for code in ("en", "kn", "hi")}
A_LINE = 3.6  # seconds: about as long as one of them takes in the book's own sound


def the_book(server, seconds_a_line=A_LINE):
    """The stand-in reads the book itself."""
    one = a_night(lines=LAST - FIRST + 1, seconds_a_line=seconds_a_line, texts=LINES)
    two = the_night_after(one, lines=TWO.last - TWO.first + 1, seconds_a_line=seconds_a_line, texts={code: TWO.lines(code) for code in LINES})
    server.read(_with_its_pictures(server, ONE, one), _with_its_pictures(server, TWO, two))
    called_as_in_the_book(server)


def called_as_in_the_book(server):
    server.book.numbered(2).called = hindi_too(dict(TWO.called))


def _with_its_pictures(server, night, parts):
    table = night.pictures()
    there = server.folder / "pictures" / table.folder
    if not there.exists():
        there.symlink_to(night.picture(table.folder, "01").parent)
    ways = {"by_ear": table.by_ear, "plates": table.plates}
    addresses = {way: {str(line): f"/picture/{table.folder}/{name}.webp" for line, name in rows.items()} for way, rows in ways.items()}
    return {code: {**part, "pictures": addresses} for code, part in parts.items()}
