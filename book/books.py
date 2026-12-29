"""The books of the app, in ONE table: where the files of each lie, in which language it was written, which lines it has, and its nights and their parts.

A book's key is the name of its folder here in `book/`. **A line says its book by its number** (`book_of`): the first book keeps 1 to 9999, the second
begins at 10001, the third at 20001. Inside a book the numbers go on from one night to the next, so a line says its night too. Whoever names no book means the first.
"""

from dataclasses import dataclass, field
from pathlib import Path

from book.sarvam import Plain

HERE = Path(__file__).parent
A_BOOKS_LINES = 10_000  # so far the first lines of two books lie from each other, and the numbers of their cards too


def name_of(night):
    """How the names of a night's files begin."""
    return f"night-{night:02d}"


@dataclass(frozen=True)
class Taken:
    """What of a night's page is in the app."""

    first: int  # the sentence of the page it begins with, the title being the first
    last: int  # and the one that ends it
    line: int  # the number that `first` has as a line of the book
    cut_into: int = 0  # how many lines these sentences are in a book whose long ones are cut; 0 where each is one line

    @property
    def lines(self):
        return range(self.line, self.line + (self.cut_into or self.last - self.first + 1))


@dataclass(frozen=True)
class OneNight:
    number: int
    parts: dict  # {part: its lines}
    read: int  # the part that the app reads
    taken: Taken

    @property
    def name(self):
        """How the names of its files begin, and what its folders of sound and of pictures are called."""
        return name_of(self.number)

    @property
    def lines(self):
        """The numbers of all its lines, as `book/cut.py` froze them."""
        return self.taken.lines


@dataclass(frozen=True)
class Printed:
    """Where a book stands on Wikisource as the pages of a printing (`book/printed.py`)."""

    api: str
    title: str  # the page that puts them together
    page: str  # how a page of the printing is called, with {} for its number
    pages: range | dict  # or, where a book's milestones are brought one after the other, {night: its pages}
    digits: str  # nought to nine, as those numbers are written


@dataclass(frozen=True)
class Scanned:
    """Where a book stands that Sarvam read from the scan of its printing (`book/scanned.py`)."""

    scan: str  # the first twelve letters of the file's SHA-256, which is what its folder in data/scans is called
    pages: dict  # {night: the pages of it that this night was cut from}
    typed: Printed  # the same pages as people typed them on Wikisource, to hold the reading against


@dataclass(frozen=True)
class Book:
    key: str
    original: str  # the language it was written in
    line: int  # its first line
    nights: dict  # {number: OneNight}
    into: tuple  # the languages its names are spelled in, beside its own
    at_once: int = 14  # how many of its lines a model is given in one request: fewer where they are long
    apart: str = ""  # its folder inside data/sound, data/text and the others; the first book's nights lie there themselves
    printed: Printed | None = None
    scanned: Scanned | None = None
    goes_on: bool = True  # whether the book has more than the app will ever read of it here: False once its last line is the last one of its last night
    folder: Path = field(default=None)

    def __post_init__(self):
        if self.folder is None:
            object.__setattr__(self, "folder", HERE / self.key)

    @property
    def number(self):
        """1 for the first, 2 for the second, 3 for the third: what the store and the messages call it."""
        return number_at(self.line)

    def called(self, night):
        """How a command calls one of its nights. The first book's go without its name."""
        return f"{self.apart}, night {night}" if self.apart else f"Night {night}"

    def kept_in(self, data, what, night=None):
        """Where in `data/` its sound, its batches of text or what the ear heard is kept: of one night, or of the whole book."""
        there = Path(data) / what / self.apart
        return there if night is None else there / name_of(night)


# Night One is taken whole. Of Night Two only the way to the wedding, by boat: from "what happened about Akka's wedding?" to the end of the page.
ONE, TWO = Taken(first=1, last=354, line=1), Taken(first=112, last=220, line=355)
# From the journey home to the evening on the lowest step, where he turns round. The page's title before it, which is the book's name, and all that follows
# are in no file of lines.
STONES = Taken(first=2, last=44, line=10001, cut_into=52)
# From the footsteps on the stair to the next evening in the great hall, where he laughs aloud in the dark. An AI chose where it ends.
STONES_TWO = Taken(first=45, last=79, line=10053, cut_into=48)
# From the chief who treads on a thorn to the day on which the two heroes of the book are given their names: pages 1 to 5 of the printing.
KOTI = Taken(first=1, last=83, line=20001, cut_into=88)
# And on to the day on which both fields are sown: pages 6 to 9, whose sentences are counted anew. The last page goes on after it, and that is in no file of lines.
KOTI_TWO = Taken(first=1, last=57, line=20089, cut_into=64)

BOOKS = {
    book.key: book
    for book in (
        Book(
            "shyamchi_aai",
            original="mr",
            line=1,
            nights={
                # Part two begins where Shyam says "I will tell one memory related to that": he was eight or nine, his mother ill.
                1: OneNight(1, parts={1: range(1, 252), 2: range(252, 355)}, read=2, taken=ONE),
                2: OneNight(2, parts={1: TWO.lines}, read=1, taken=TWO),
            },
            into=("en", "kn", "hi", "ta", "te", "bn", "gu"),
        ),
        Book(
            "hungry_stones",
            original="bn",
            line=10001,
            nights={
                1: OneNight(1, parts={1: STONES.lines}, read=1, taken=STONES),
                2: OneNight(2, parts={1: STONES_TWO.lines}, read=1, taken=STONES_TWO),
            },
            into=("en", "kn", "hi"),
            at_once=7,
            apart="hungry_stones",
            printed=Printed(
                api="https://bn.wikisource.org/w/api.php",
                title="গল্প-দশক/ক্ষুধিত পাষাণ",
                page="পাতা:গল্প-দশক - রবীন্দ্রনাথ ঠাকুর.pdf/{}",
                pages=range(173, 197),
                digits="০১২৩৪৫৬৭৮৯",
            ),
        ),
        Book(
            "koti_chennaya",
            original="kn",
            line=20001,
            nights={1: OneNight(1, parts={1: KOTI.lines}, read=1, taken=KOTI), 2: OneNight(2, parts={1: KOTI_TWO.lines}, read=1, taken=KOTI_TWO)},
            into=("en", "hi"),
            at_once=11,
            apart="koti_chennaya",
            scanned=Scanned(
                scan="50d8abf351c0",
                pages={1: range(1, 6), 2: range(6, 10)},
                typed=Printed(
                    api="https://kn.wikisource.org/w/api.php",
                    title="ಕೋಟಿ ಚೆನ್ನಯ",
                    page="ಪುಟ:ಕೋಟಿ ಚೆನ್ನಯ-ಪಂಜೆ ಮಂಗೇಶರಾವ್.pdf/{}",
                    pages={1: range(10, 15), 2: range(15, 19)},
                    digits="೦೧೨೩೪೫೬೭೮೯",
                ),
            ),
        ),
    )
}
FIRST = BOOKS["shyamchi_aai"]


def number_at(number):
    """The number of the book that a line, or a card, of this number is of: 10000 says the second already."""
    return number // A_BOOKS_LINES + 1


def book_of(line):
    """The book in which a line stands. The number before a book's first line is where somebody stands who has not begun it: 0 in the first, 10000 in the second."""
    return max((book for book in BOOKS.values() if line >= book.line - 1), key=lambda book: book.line, default=FIRST)


def add_book_arguments(parser):
    """Which book and which night a command is about."""
    parser.add_argument("--book", default=FIRST.key, choices=list(BOOKS), help=f"which book; {FIRST.key} if left out")
    parser.add_argument("--night", type=int, default=1, choices=sorted({night for book in BOOKS.values() for night in book.nights}), help="which night; 1 if left out")


def chosen(args):
    """That book and the night's number, or a plain refusal where the book has no such night."""
    book = BOOKS[args.book]
    if args.night not in book.nights:
        raise Plain(f"The book {book.key} has no night {args.night}: it has {' and '.join(map(str, book.nights))}.")
    return book, args.night
