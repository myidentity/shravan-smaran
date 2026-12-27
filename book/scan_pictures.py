"""The pictures of a book that was read from a scan: pieces of that very scan, one for each paragraph, and one of the page on which the story begins. Free.

    python -m book.scan_pictures --book koti_chennaya              (and --night 2)

Where another book has a watercolour there stands the printed page: at the foot of the picture, where the sheet always shows it, the paragraph from which the
sentence was read, in full ink, and around it whatever else stands on the page, paler. Where a paragraph stands says the box that Sarvam gave for it. By eye the
first picture of a milestone alone stands in the text. Printed lines that the book's table names as `not_pictured` stand in no picture, not even palely. The scan is asked
for in `data/scans/`; the pictures and their table lie beside the book's texts, as everywhere.
"""

import argparse
import json
import sys

import pypdfium2
from PIL import Image

from book.books import add_book_arguments, chosen, name_of
from book.cut import frozen_file, read_rows
from book.ledger import DATA
from book.night import write_json
from book.pictures import pictures_file
from book.sarvam import Plain, run_plainly, tell
from book.scanned import blocks_in, page_file, read_table, where_lines_begin

SIZE = WIDTH, HEIGHT = 780, 960
FOOT = 880  # here the paragraph ends: what is lower lies behind the panel of the sheet
OPENS = 520  # and here the title begins on the picture of the first page: under it stand the first lines of the story
DOTS_AN_INCH, POINTS_AN_INCH = 300, 72  # Sarvam's boxes are measured on the page drawn at 300 dots an inch
PAPER, INK, PALE = (241, 230, 207), (43, 27, 20), (177, 158, 132)
AROUND = 14  # so many dots of the scan around a paragraph are in full ink too: its letters reach out of its box
QUALITY = 82


def drawn(scan, number):
    """One page of the scan in grey, as large as Sarvam measured it."""
    document = pypdfium2.PdfDocument(scan)
    try:
        return document[number - 1].render(scale=DOTS_AN_INCH / POINTS_AN_INCH, grayscale=True).to_pil().convert("L")
    finally:
        document.close()


def without(page, blocks, rows):
    """The page with nothing where those printed lines stood, and {the name of a block: its box without them}. `rows`: as the table names them, `blocks`: those of this page."""
    page, boxes = page.copy(), {name: dict(block["coordinates"]) for name, block in blocks.items()}
    for row in rows:
        if row["block"] in blocks:
            box, many = blocks[row["block"]]["coordinates"], blocks[row["block"]]["text"].count("\n") + 1
            top, bottom = (round(box["y1"] + (box["y2"] - box["y1"]) * line / many) for line in (row["from"] - 1, row["to"]))
            page.paste(255, (0, top, page.width, bottom))
            if row["to"] == many:
                boxes[row["block"]]["y2"] = top
    return page, boxes


def picture_of(page, box, begins=None):
    """The page as a picture: the box in full ink, with its lower edge at `FOOT`; or, for the page that opens the story, with the scan's row `begins` at `OPENS`."""
    scale = WIDTH / page.width
    small = page.resize((WIDTH, round(page.height * scale)), Image.Resampling.LANCZOS)
    top = OPENS - round(begins * scale) if begins is not None else FOOT - round(box["y2"] * scale)
    written = Image.new("L", SIZE, 255)
    written.paste(small, (0, top))
    ink = Image.new("RGB", SIZE, PALE)
    first, last = (round(row * scale) + top for row in (box["y1"] - AROUND, box["y2"] + AROUND))
    ink.paste(INK, (0, max(first, 0), WIDTH, min(last, HEIGHT)))
    return Image.composite(Image.new("RGB", SIZE, PAPER), ink, written)


def rows_of(begins_in, table, opens=True):
    """[(line, name of the picture, block, whether it shows how the page opens)]: each paragraph at the first line that begins in it. `opens`: whether the story begins with these lines.
    Then its first page comes at the first of them, and the first paragraph has its own picture from its second half on."""
    lines = list(begins_in)
    first, *others = table["blocks"]
    of_the_first = [line for line in lines if begins_in[line] == first]
    rows = [(of_the_first[0], first, True), (of_the_first[len(of_the_first) // 2], first, False)] if opens else [(of_the_first[0], first, False)]
    rows += [(next(line for line in lines if begins_in[line] == name), name, False) for name in others]
    return [(line, f"{place:02d}", name, opens) for place, (line, name, opens) in enumerate(rows, start=1)]


def _make(args, data):
    book, night = chosen(args)
    if not book.scanned:
        raise Plain(f"The book {book.key} was not read from a scan.")
    scan = data / "scans" / book.scanned.scan / "scan.pdf"
    if not scan.exists():
        raise Plain(f"There is no {scan}.")
    pages = [json.loads(page_file(book.folder, number).read_text(encoding="utf-8")) for number in book.scanned.pages[night]]
    table, blocks = read_table(book, night), blocks_in(pages)
    page_of = {block["block_id"]: page["page_num"] for page in pages for block in page["blocks"]}
    title = min(block["coordinates"]["y1"] for name, block in blocks.items() if page_of[name] == page_of[table["blocks"][0]])
    rows = rows_of(where_lines_begin(pages, table, read_rows(frozen_file(night, book).read_text(encoding="utf-8"))), table, opens=night == 1)
    there = book.folder / "pictures" / name_of(night)
    there.mkdir(parents=True, exist_ok=True)
    ready = {page["page_num"]: without(drawn(scan, page["page_num"]), blocks_in([page]), table.get("not_pictured", ())) for page in pages}
    for _, place, name, opens in rows:
        page, boxes = ready[page_of[name]]
        picture = picture_of(page, boxes[name], title if opens else None)
        picture.save(there / f"{place}.webp", quality=QUALITY, method=6)
    by_ear = [[line, place] for line, place, _, _ in rows]
    write_json(pictures_file(book.nights[night].read, book.folder, night), {"folder": name_of(night), "by_ear": by_ear, "plates": by_ear[:1]})
    tell(f"{len(rows)} pictures of {scan.parent.name}, lines {by_ear[0][0]} to {by_ear[-1][0]}.")


def main(argv=None, data=DATA):
    parser = argparse.ArgumentParser(prog="python -m book.scan_pictures", description="Cut a book's pictures out of its own scan.")
    add_book_arguments(parser)
    args = parser.parse_args(argv)
    return run_plainly(lambda: _make(args, data))


if __name__ == "__main__":
    sys.exit(main())
