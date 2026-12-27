"""What is kept of the scans that the keeper of the app brings, each in a folder of `data/scans/` that is named after its own bytes: the first twelve letters of the file's SHA-256.

    scan.pdf       the file
    row.json       what its keeper says it is and why it is free, with how many pages and bytes it has
    job.json       the asking of Sarvam that the reading comes from: written before it is sent, and again at each step
    read/          what Sarvam read, a file a page, letter for letter as it came
    job-2.json, read-2/ and so on: what was read of it later. No reading is ever written over
    pages/         the pages drawn, for the screen

The file's own name is kept nowhere. Nothing here asks Sarvam anything (`read_scan.py` does) and nothing here is logged.
"""

import hashlib
import json
import re
import secrets
from contextlib import contextmanager
from pathlib import Path

from book.ledger import DATA
from book.sarvam import Plain

SCANS = DATA / "scans"
MOST_PAGES, MOST_BYTES = 20, 100 * 2**20  # Sarvam's own limits for one job
LETTERS = 12
COMING = "coming-"  # how a file is called that is not whole yet
ATTEMPT = re.compile(r"(?:job|read)(?:-(\d+))?(?:\.json)?")


class Scans:
    def __init__(self, folder=None):
        self.folder = Path(folder or SCANS)

    @contextmanager
    def coming(self):
        """Where a file is written while it comes. Whatever still lies there at the end is deleted."""
        self.folder.mkdir(parents=True, exist_ok=True)
        path = self.folder / f"{COMING}{secrets.token_hex(8)}"
        try:
            yield path
        finally:
            path.unlink(missing_ok=True)

    def sweep(self):
        """What a server that was killed had half received."""
        for path in self.folder.glob(f"{COMING}*"):
            path.unlink()

    def keep(self, path, sha, row, pages):
        """The file under the name of its bytes, and what was said of it, the newest word. Gives that name."""
        name, there = sha[:LETTERS], self.folder / sha[:LETTERS]
        there.mkdir(exist_ok=True)
        scan, size = there / "scan.pdf", path.stat().st_size
        if not scan.exists():
            path.replace(scan)
        elif hashlib.sha256(scan.read_bytes()).hexdigest() != sha:
            raise Plain("Another file lies here under the same twelve letters.")
        write_whole(there / "row.json", {"row": row, "pages": pages, "bytes": size})
        return name

    def about(self, name):
        """{row, pages, bytes} of a scan that was brought with its rights, or None."""
        file = self.folder / name / "row.json"
        return json.loads(file.read_text(encoding="utf-8")) if file.exists() else None

    def scan(self, name):
        return self.folder / name / "scan.pdf"

    def picture(self, name, page):
        return self.folder / name / "pages" / f"{page:03d}.webp"

    # Its readings. The first has no number in its names.

    def attempts(self, name):
        """The numbers of all that was asked of Sarvam about it, whatever came of each."""
        found = (ATTEMPT.fullmatch(one.name) for one in (self.folder / name).iterdir())
        return sorted({int(one[1] or 1) for one in found if one})

    def reading(self, name, number):
        """[what Sarvam says of a page] in the order of the pages, or None where there is no reading of this number."""
        if not self.has_reading(name, number):
            return None
        there = self._of(name, "read", number)
        return [json.loads(file.read_text(encoding="utf-8")) for file in sorted(there.glob("page_*.json"))]

    def has_reading(self, name, number):
        return self._of(name, "read", number).is_dir()

    def newest(self, name):
        """The number of the newest reading, or None."""
        return next((number for number in reversed(self.attempts(name)) if self.has_reading(name, number)), None)

    def write_reading(self, name, number, pages):
        """`pages`: {the number of a page: the bytes that came for it}. All of them, or none."""
        there = self._of(name, "read", number)
        part = there.with_name(f"{COMING}{there.name}")
        part.mkdir(exist_ok=True)
        for page, came in pages.items():
            (part / f"page_{page:03d}.json").write_bytes(came)
        part.rename(there)

    def job(self, name, number):
        file = self._of(name, "job", number, ".json")
        return json.loads(file.read_text(encoding="utf-8")) if file.exists() else None

    def write_job(self, name, number, job):
        write_whole(self._of(name, "job", number, ".json"), job)

    def names(self):
        return [one.name for one in sorted(self.folder.iterdir()) if one.is_dir() and re.fullmatch(rf"[0-9a-f]{{{LETTERS}}}", one.name)] if self.folder.is_dir() else []

    def _of(self, name, what, number, ending=""):
        return self.folder / name / f"{what}{'' if number == 1 else f'-{number}'}{ending}"


def write_whole(path, content):
    """No reader ever finds half of it, and neither does a server that is started after this one was killed."""
    part = path.with_name(f"{COMING}{path.name}")
    part.write_text(json.dumps(content, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    part.replace(path)
