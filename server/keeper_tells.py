"""What the keeper's page is told: of a scan and what was read of it, of a job that is under way or came to an end, and of the book that was made of this very file."""

import json
from datetime import datetime

from book.books import BOOKS
from book.cut import frozen_file, read_rows
from book.day import INDIA
from book.prices import scan_cost
from book.read_scan import A_KEY_HOLDS, ASKED, NOT_READ, READ, REFUSED
from book.scanned import NOT_THE_TEXT, page_file, read_table, where_lines_begin
from book.shelf import can_be_read, load_shelf

SURE = 0.80  # of a block of which Sarvam was less sure than this the number is shown


def scan_told(scans, name, night, is_under_way, now):
    """Everything about a scan, but for its pictures."""
    about = scans.about(name)
    return {
        "scan": name,
        "pages": about["pages"],
        "bytes": about["bytes"],
        "rupees": scan_cost(about["pages"]),
        "row": about["row"],
        "reading": _reading(scans, name),
        "book": _book_of(name, night),
        **job_told(scans, name, is_under_way, now),
    }


def _reading(scans, name):
    """The newest reading, or None."""
    number = scans.newest(name)
    if number is None:
        return None
    pages, job = [_page(page) for page in scans.reading(name, number)], scans.job(name, number)
    kept = [block for page in pages for block in page["blocks"] if not block["left_out"]]
    return {
        "number": number,
        "of": sum(scans.has_reading(name, one) for one in scans.attempts(name)),
        "read_on": _a_day(scans.reading(name, number)[0]["created_at"]),
        "job": job and job["job"],
        "seconds": job and round(job["ended"] - job["asked"]),
        "pages": pages,
        "blocks": sum(len(page["blocks"]) for page in pages),
        "kept": len(kept),
        "unsure": sum(block["unsure"] for block in kept),
    }


def _page(page):
    blocks = sorted(page["blocks"], key=lambda block: block["reading_order"])
    return {"page": page["page_num"], "shape": page["image_width"] / page["image_height"], "blocks": [_block(block) for block in blocks]}


def _block(block):
    """`box`: left, top, right and bottom as shares of the page. `sure` is cut and not rounded, or 0.7996 would stand there as 0.80 and be marked."""
    left_out, sure = block["layout_tag"] in NOT_THE_TEXT, block.get("confidence")
    unsure = not left_out and sure is not None and sure < SURE
    said = {"id": block["block_id"], "box": block["bbox_norm"], "kind": block["layout_tag"], "text": block["text"]}
    return said | {"left_out": left_out, "unsure": unsure, "sure": f"{int(sure * 100 + 1e-9) / 100:.2f}" if unsure else None}


def _a_day(written):
    when = datetime.fromisoformat(written).astimezone(INDIA)
    return f"{when.day} {when:%B %Y}, {when:%H:%M}"


# A job


def job_told(scans, name, is_under_way, now):
    """`after`: the number of the newest asking, which the next press has to name. `job`: how it stands with that one, or None where its reading is here and whole."""
    attempts = scans.attempts(name)
    after = attempts[-1] if attempts else 0
    job = scans.job(name, after) if after else None
    if job is None or (not is_under_way and scans.has_reading(name, after) and job["status"] == READ[0]):
        return {"after": after, "job": None}
    here = scans.has_reading(name, after)
    says, again = _under_way(job) if is_under_way else _over(job, here, now)
    return {"after": after, "job": {"under_way": is_under_way, "seconds": int(now - job["asked"]), "says": says, "again": again}}


def _under_way(job):
    if job["status"] == ASKED:
        return "The file is on its way to Sarvam.", False
    if job["status"] in READ:
        return "Sarvam has read it. The text is coming.", False
    return f"Sarvam has the file. It says: {job['status']}.", False


def _over(job, here, now):
    """(what is said of one that nobody sees to any more, whether it can be pressed anew)."""
    counted = f"It counts as Rs {job['paid']:.2f}, the most it can have cost."
    if job["status"] == REFUSED:
        return f"{job['why']} Nothing was read, and " + ("it cost nothing." if not job["paid"] else f"what it cost is not known. {counted}"), True
    if job["status"] in NOT_READ:
        return f"Sarvam could not read this file. It says: {job['status']}. {counted}", True
    if here:
        return f"Sarvam read {job['read']} of the {job['pages']} pages. {counted}", False
    if job["status"] in READ:
        return "Sarvam has read it, but its text did not come. Load this page again to fetch it: that costs nothing.", False
    if "job" in job:
        return f"Sarvam is not ready yet. It says: {job['status']}. Load this page again to ask once more: that costs nothing.", False
    if now - job["asked"] < A_KEY_HOLDS:
        return "Sarvam has not said whether it has the file. Load this page again to ask once more: no second job is made of it.", False
    return f"Sarvam never said whether it has the file. {counted}", True


# The book that was made of it


def _book_of(name, night):
    """The book whose lines were cut from the reading of this very file, or None."""
    book = next((one for one in BOOKS.values() if one.scanned and one.scanned.scan == name), None)
    if book is None:
        return None
    row = next(one for one in load_shelf().books if one.id == book.key)
    opened = night.book_numbered(book.number)
    is_here = book.key in can_be_read(night)
    return {"name": row.name["en"], "opens": f"/#book-{book.key}" if is_here else None, "cut": _cut_of(book), "minutes": _minutes(opened, book.original) if is_here else None}


def _minutes(night, language):
    seconds = round(night.seconds(language))
    return f"{seconds // 60} minutes {seconds % 60} seconds"


def _cut_of(book, number=1):
    """The lines as they are frozen, each with the block in which it begins, and the table that cut them."""
    table = read_table(book, number)
    pages = [json.loads(page_file(book.folder, one).read_text(encoding="utf-8")) for one in book.scanned.pages[number]]
    lines = read_rows(frozen_file(number, book).read_text(encoding="utf-8"))
    called = json.loads((book.folder / f"{book.nights[number].name}.called.json").read_text(encoding="utf-8"))
    begins = where_lines_begin(pages, table, lines)
    return {
        "called": called["en"],
        "pages": len(book.scanned.pages[number]),
        "lines": [{"number": line, "text": text, "block": begins[line]} for line, text in lines.items()],
        "left_out": table["left_out"],
        "joined": [{"block": row["block"], "word": row["word"]} for row in table["goes_on"]],
        "put_right": table["put_right"],
    }
