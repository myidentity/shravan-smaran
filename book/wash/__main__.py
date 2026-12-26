"""Paint the pictures of a night, one or all, and the paper and the stroke of the page. Free: nothing leaves this computer.

    python -m book.wash                         all of Night One of the first book, where the app reads them
    python -m book.wash --night 2               all of its Night Two
    python -m book.wash --book hungry_stones    all of The Hungry Stones
    python -m book.wash 03 07 --into /some/folder
    python -m book.wash paper stroke
"""

import argparse
import sys
from pathlib import Path

from book.books import BOOKS, add_book_arguments, chosen
from book.sarvam import Plain, run_plainly, tell
from book.wash.make import OF_EVERY_BOOK, PAPER, STROKE, a_browser, file_of, made


def main():
    names = "; ".join(f"{BOOKS[key].called(night)}: " + ", ".join(f"{name} {what}" for name, (what, _) in pictures.items())
        for key, nights in OF_EVERY_BOOK.items() for night, pictures in nights.items())
    parser = argparse.ArgumentParser(
        prog="python -m book.wash",
        description="Paint the pictures of a night. Each is drawn by code, no picture-making model, and comes out the same every time. Free.",
        epilog=f"The pictures. {names}; and for the page: paper, the sheet with nothing on it; stroke, the mark beside a sentence.",
    )
    parser.add_argument("which", nargs="*", metavar="PICTURE", help="two digits, paper or stroke; without any, all of the night")
    add_book_arguments(parser)
    parser.add_argument("--into", type=Path, metavar="FOLDER", help="where to write them (without it, over the files of the app)")
    args = parser.parse_args()

    def make():
        book, night = chosen(args)
        pictures = OF_EVERY_BOOK[book.key][night]
        unknown = [name for name in args.which if name not in (*pictures, PAPER, STROKE)]
        if unknown:
            raise Plain(f"{book.called(night)} has no picture {unknown[0]}: 01 to {max(pictures)}, paper or stroke.")
        with a_browser() as browser:
            for name in args.which or pictures:
                file = file_of(name, night, book)
                file = args.into / file.name if args.into else file
                file.parent.mkdir(parents=True, exist_ok=True)
                file.write_bytes(made(browser, name, night, book))
                tell(f"{file}: {file.stat().st_size // 1000} KB")

    return run_plainly(make)


if __name__ == "__main__":
    sys.exit(main())
