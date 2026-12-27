"""What the keeper can do on the page, behind its gate (`keeper.py`), in this order: say what the book is and why it is free; bring the file; press the price; look at what was read. The
rights come before the file, and nothing goes to Sarvam before the press that names what it costs (`book/read_scan.py`). What is kept lies in `data/scans/` (`book/scans.py`).

A line of the log holds the name of a scan, which is made of its bytes, and numbers: never what the book is called, who wrote it, or a letter of it.
"""

import asyncio
import hashlib
import logging
import re
import secrets
from collections import OrderedDict
from concurrent.futures import ThreadPoolExecutor

from aiohttp import ClientPayloadError, web

from book.languages import LANGUAGES
from book.sarvam import Plain
from book.scan_pages import draw_page, pages_in
from book.scans import LETTERS, MOST_BYTES, MOST_PAGES
from book.shelf import ANCIENT, rights_fault
from server.keeper_tells import job_told, scan_told

log = logging.getLogger(__name__)

SAID = ("name", "writer", "died", "died_at", "lies_at", "rights", "rights_at", "language")  # of the book, in the order of the page
LONGEST = 600  # letters of one of them
MOST_ROWS = 20  # books whose rights were said and whose file has not come
MIB = 2**20
A_PIECE = 2**16
NAME = rf"([0-9a-f]{{{LETTERS}}})"
KINDS = {"html": "text/html", "css": "text/css", "js": "text/javascript"}


class Desk:
    """`scans`: a `book.scans.Scans`; `reader`: a `book.read_scan.ScanReader`; `night`: the first book as everybody holds it; `files`: the folder of the page's own files."""

    def __init__(self, scans, reader, night, clock, files):
        self._scans, self._reader, self._night, self._clock, self._files = scans, reader, night, clock, files
        self._rows = OrderedDict()  # {a word: what was said of a book that may come in}
        self._drawing = ThreadPoolExecutor(1, "scans")  # one page at a time, beside the loop: nobody who is reading waits for it
        self._roads = [
            ("GET", "", self._page),
            ("GET", r"files/([a-z_]+)\.(html|css|js)", self._file),
            ("POST", "rights", self._rights),
            ("POST", "file", self._comes),
            ("GET", f"scan/{NAME}", self._scan),
            ("POST", f"scan/{NAME}/read", self._read),
            ("GET", f"scan/{NAME}/job", self._job),
            ("GET", rf"scan/{NAME}/page/(\d{{1,3}})\.webp", self._picture),
        ]

    async def begin(self):
        self._scans.sweep()
        self._reader.take_up()

    async def close(self):
        await self._reader.close()
        self._drawing.shutdown(wait=False, cancel_futures=True)

    async def answer(self, request, rest):
        """`rest`: the address behind `/keeper/`. What is refused is said in one plain sentence."""
        for method, road, does in self._roads:
            if method == request.method and (found := re.fullmatch(road, rest)):
                try:
                    return await does(request, *found.groups())
                except Plain as refusal:
                    return web.json_response({"says": str(refusal)}, status=409)
        raise web.HTTPNotFound

    # The page itself

    async def _page(self, request):
        return await self._file(request, "keeper", "html")

    async def _file(self, request, name, kind):
        path = self._files / f"{name}.{kind}"
        if not path.is_file():
            raise web.HTTPNotFound
        return web.Response(text=path.read_text(encoding="utf-8"), content_type=KINDS[kind])

    # 1. The rights

    async def _rights(self, request):
        row = row_of(await _json(request))
        word = secrets.token_urlsafe(16)
        self._rows[word] = row
        while len(self._rows) > MOST_ROWS:
            self._rows.popitem(last=False)
        return web.json_response({"row": word})

    # 2. The file

    async def _comes(self, request):
        """The body is the file and nothing else. It is written down as it comes; its own name is not asked for."""
        row = self._rows.get(request.query.get("row", ""))
        if row is None:
            raise Plain("Say first what the book is and why it is free. No file was taken.")
        if (request.content_length or 0) > MOST_BYTES:
            raise Plain(TOO_LARGE)
        with self._scans.coming() as path:
            sha, size = await _written(request, path)
            pages = await self._beside(pages_in, path, MOST_PAGES)
            if pages > MOST_PAGES:
                raise Plain(f"This PDF has {pages} pages, and {MOST_PAGES} are the most. Bring a longer book in parts.")
            name = self._scans.keep(path, sha, row, pages)
        log.info("scan %s: brought, %s pages, %s bytes", name, pages, size)
        return web.json_response({"scan": name})

    # 3. The price, and what became of the press

    async def _read(self, request, name):
        self._must_be_here(name)
        pressed = await _json(request)
        self._reader.press(name, pressed.get("rupees"), pressed.get("after"))
        await asyncio.sleep(0)  # until it has written down what it is about to send
        return self._told_job(name)

    async def _job(self, request, name):
        self._must_be_here(name)
        return self._told_job(name)

    def _told_job(self, name):
        return web.json_response(job_told(self._scans, name, self._reader.is_under_way(name), self._clock()))

    # 4. What was read

    async def _scan(self, request, name):
        self._must_be_here(name)
        self._reader.look_again(name)
        return web.json_response(scan_told(self._scans, name, self._night, self._reader.is_under_way(name), self._clock()))

    async def _picture(self, request, name, number):
        about, number = self._must_be_here(name), int(number)
        if not 1 <= number <= about["pages"]:
            raise web.HTTPNotFound
        picture = self._scans.picture(name, number)
        if not picture.exists():
            await self._beside(draw_page, self._scans.scan(name), number, picture)
        return web.FileResponse(picture, headers={"Content-Type": "image/webp"})

    def _must_be_here(self, name):
        about = self._scans.about(name)
        if about is None:
            raise web.HTTPNotFound
        return about

    async def _beside(self, does, *given):
        return await asyncio.get_running_loop().run_in_executor(self._drawing, does, *given)


TOO_LARGE = f"This file is larger than {MOST_BYTES // MIB} MiB. Bring the book in parts."


async def _written(request, path):
    """(the SHA-256 of what came, how many bytes)."""
    sha, size = hashlib.sha256(), 0
    try:
        with path.open("wb") as file:
            async for piece in request.content.iter_chunked(A_PIECE):
                size += len(piece)
                if size > MOST_BYTES:
                    raise Plain(TOO_LARGE)
                sha.update(piece)
                file.write(piece)
    except (ClientPayloadError, ConnectionError):
        raise web.HTTPBadRequest from None  # the browser went away in the middle
    return sha.hexdigest(), size


async def _json(request):
    try:
        said = await request.json()
    except ValueError:
        said = None
    if not isinstance(said, dict):
        raise Plain("That was not understood. Load the page again.")
    return said


def row_of(said):
    """What the keeper says of a book, as a row of the shelf holds it; or `Plain`, with what it lacks to be free. The shelf's own rule decides that (`book/shelf.py`)."""
    said = {field: " ".join(str(said.get(field) or "").split())[:LONGEST] for field in SAID}
    ancient, a_year = said["died"].lower() == ANCIENT, re.fullmatch(r"[0-9]{1,4}", said["died"])
    row = {
        "name": said["name"],
        "writer": said["writer"],
        "died": ANCIENT if ancient else int(said["died"]) if a_year else None,
        "language": said["language"],
        "free": {"says": "It is ancient." if ancient else f"Its writer died in {said['died']}.", "address": said["died_at"]},
        "source": {"address": said["lies_at"], "rights": said["rights"], "rights_at": said["rights_at"]},
    }
    if not row["name"] or not row["writer"]:
        raise Plain("Say what the book is called and who wrote it.")
    if row["language"] not in LANGUAGES:
        raise Plain("Say in which of the eight languages it is printed.")
    if fault := rights_fault(row):
        raise Plain(f"This book is not taken: {fault}.")
    return row
