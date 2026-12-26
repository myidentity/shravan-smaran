"""Paint the pictures of a night, one or all, and the paper and the stroke of the page. Free: nothing leaves this computer.

    python -m book.wash              all of Night One, where the app reads them
    python -m book.wash --night 2    all of Night Two
    python -m book.wash 03 07 --into /some/folder
    python -m book.wash paper stroke
"""

import argparse
import sys
from pathlib import Path

from book.sarvam import run_plainly, tell
from book.wash.make import PAPER, PICTURES, STROKE, a_browser, file_of, made


def main():
    names = "; ".join(f"Night {night}: " + ", ".join(f"{name} {what}" for name, (what, _) in pictures.items()) for night,
        pictures in PICTURES.items())
    parser = argparse.ArgumentParser(
        prog="python -m book.wash",
        description="Paint the pictures of a night. Each is drawn by code, no picture-making model, and comes out the same every time. Free.",
        epilog=f"The pictures. {names}; and for the page: paper, the sheet with nothing on it; stroke, the mark beside a sentence.",
    )
    parser.add_argument("which", nargs="*", metavar="PICTURE", help="two digits, paper or stroke; without any, all of the night")
    parser.add_argument("--night", type=int, choices=PICTURES, default=1, help="whose pictures (without it, Night One's)")
    parser.add_argument("--into", type=Path, metavar="FOLDER", help="where to write them (without it, over the files of the app)")
    chosen = parser.parse_args()
    pictures = PICTURES[chosen.night]
    unknown = [name for name in chosen.which if name not in (*pictures, PAPER, STROKE)]
    if unknown:
        parser.error(f"Night {chosen.night} has no picture {unknown[0]}: 01 to {max(pictures)}, paper or stroke")

    def make():
        with a_browser() as browser:
            for name in chosen.which or pictures:
                file = chosen.into / file_of(name, chosen.night).name if chosen.into else file_of(name, chosen.night)
                file.parent.mkdir(parents=True, exist_ok=True)
                file.write_bytes(made(browser, name, chosen.night))
                tell(f"{file}: {file.stat().st_size // 1000} KB")

    return run_plainly(make)


if __name__ == "__main__":
    sys.exit(main())
