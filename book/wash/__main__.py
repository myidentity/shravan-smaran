"""Paint the pictures of Night One, one or all, and the paper and the stroke of the page. Free: nothing leaves this computer.

    python -m book.wash              all ten, where the app reads them
    python -m book.wash 03 07 --into /some/folder
    python -m book.wash paper stroke
"""

import argparse
import sys
from pathlib import Path

from book.sarvam import run_plainly, tell
from book.wash.make import PAPER, PICTURES, STROKE, a_browser, file_of, made


def main():
    parser = argparse.ArgumentParser(
        prog="python -m book.wash",
        description="Paint the pictures of Night One. Each is drawn by code, no picture-making model, and comes out the same every time. Free.",
        epilog="The pictures: " + "; ".join(f"{name}, {what}" for name, (what, _) in PICTURES.items()) + "; paper, the sheet with nothing on it; stroke, the mark beside a sentence.",
    )
    parser.add_argument("which", nargs="*", metavar="PICTURE", help="01 to 10, paper or stroke; without any, all ten pictures")
    parser.add_argument("--into", type=Path, metavar="FOLDER", help="where to write them (without it, over the files of the app)")
    chosen = parser.parse_args()
    unknown = [name for name in chosen.which if name not in (*PICTURES, PAPER, STROKE)]
    if unknown:
        parser.error(f"there is no picture {unknown[0]}: 01 to {max(PICTURES)}, paper or stroke")

    def make():
        with a_browser() as browser:
            for name in chosen.which or PICTURES:
                file = chosen.into / file_of(name).name if chosen.into else file_of(name)
                file.parent.mkdir(parents=True, exist_ok=True)
                file.write_bytes(made(browser, name))
                tell(f"{file}: {file.stat().st_size // 1000} KB")

    return run_plainly(make)


if __name__ == "__main__":
    sys.exit(main())
