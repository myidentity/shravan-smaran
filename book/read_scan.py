"""The one road to Sarvam's Document AI ("Parse", `sarvam-vision`): a scan of at most twenty pages goes there, and what Sarvam read on each page comes back, block by block, with the
place of each on the page and how sure Sarvam is of it. It costs money and is taken only at a press that names the price.

One press is one job, whatever happens on the way. A key of our own is written down before the file is sent, and the job's number before anybody is told of it (`scans.py`, `job.json`).
Whoever is started after a stop asks about that number; where none had come yet the file goes once more under the same key, for which Sarvam makes no second job.

How sure Sarvam is stands in the ZIP alone and not in what `get_results` gives. The ZIP is opened in memory: nothing is written under a name that stands in it, and its address, which
is open to anybody who has it, is asked without our key.
"""

import asyncio
import io
import json
import re
import uuid
import zipfile
from datetime import datetime, timezone

import httpx

from book.day import day_of
from book.languages import LANGUAGES
from book.prices import scan_cost
from book.sarvam import NOT_UNDERSTOOD, NotBilled, Plain

COMMAND, PRODUCT = "keeper", "sarvam-vision"  # how a reading is called in the ledger
SENT_AS = "scan.pdf"  # the file's own name is told to nobody
SENDING = {"max_retries": 0, "timeout_in_seconds": 600}  # the kit alone would send a file twice without a word
ASKING = {"max_retries": 0}
ASKED, REFUSED = "asked", "refused"  # our own two words for a job; every other is Sarvam's
READ, NOT_READ = ("completed", "partially_completed"), ("failed", "rejected")

EVERY = 2.0  # seconds between two looks at a job
TOO_LONG = 600.0  # seconds after which nobody looks any more by itself
ONCE_MORE = (2.0, 5.0)  # seconds before the same is tried again where no answer came
A_KEY_HOLDS = 3600.0  # so long the file is sent again under its key. Sarvam does not say how long it knows one

OF_A_PAGE = re.compile(r"(?:^|/)metadata/page_(\d{3})\.json$")
MOST_OF_A_PAGE, MOST_OF_A_ZIP = 4 * 2**20, 64 * 2**20  # bytes; twenty pages came in 52,244


class ScanReader:
    """`client`: Sarvam's asynchronous kit; `asked`: how one request is sent, `worker.asking.asked`; `scans`: a `book.scans.Scans`; `ledger`: a `book.ledger.Ledger`; `most_a_day`: rupees for
    scans in a day; `note(words, *numbers)`: where a line for the log goes. Everything is used inside one running loop."""

    def __init__(self, client, asked, scans, ledger, most_a_day, clock, note=None, fetch=None, every=EVERY, too_long=TOO_LONG, once_more=ONCE_MORE):
        self._client, self._asked, self._scans, self._ledger, self._most_a_day, self._clock = client, asked, scans, ledger, most_a_day, clock
        self._fetch, self._every, self._too_long, self._once_more = fetch or fetched, every, too_long, once_more
        self._note = note or (lambda *words: None)
        self._under_way = {}  # {the name of a scan: the task that sees to its job}

    # What a page can ask for

    def is_under_way(self, name):
        return name in self._under_way

    def press(self, name, rupees, after):
        """The press that names the price. `after`: the number of the newest asking that the page knew of, 0 for none. A second press finds the first one's job, also when that is over by
        now. Refuses in one sentence, and then nothing is sent."""
        about, attempts = self._scans.about(name), self._scans.attempts(name)
        newest = attempts[-1] if attempts else 0
        if self.is_under_way(name) or after != newest:
            return
        cost = scan_cost(about["pages"])
        if rupees != cost:
            raise Plain(f"The price is Rs {cost:.2f} and not what this page says. Load it again.")
        if newest and self._can_go_on(name, newest):
            return self._start(name, self._go_on(name, newest))
        self._ledger.check(cost)
        self._must_fit(cost)
        self._start(name, self._read(name, newest + 1, about, cost))

    def look_again(self, name):
        """A job that nobody sees to, because it took too long or the server was stopped, is asked about once more. Free."""
        attempts = self._scans.attempts(name)
        if attempts and not self.is_under_way(name) and self._can_go_on(name, attempts[-1]):
            self._start(name, self._go_on(name, attempts[-1]))

    def take_up(self):
        """After a start: whatever was under way when the last server was stopped."""
        for name in self._scans.names():
            self.look_again(name)

    async def close(self):
        tasks = list(self._under_way.values())
        for task in tasks:
            task.cancel()
        await asyncio.gather(*tasks, return_exceptions=True)

    # A job

    def _start(self, name, doing):
        task = self._under_way[name] = asyncio.get_running_loop().create_task(doing)
        task.add_done_callback(lambda task: self._ended(name, task))

    def _ended(self, name, task):
        del self._under_way[name]
        if task.cancelled():
            return
        if problem := task.exception():
            return self._note("scan %s: its reading broke off: %s", name, type(problem).__name__)
        number = self._scans.attempts(name)[-1]
        job, pages = self._scans.job(name, number), self._scans.reading(name, number) or []
        seconds = round(job.get("ended", self._clock()) - job["asked"], 1)
        self._note("scan %s: reading %s is %s, %s pages with %s blocks came, %s seconds", name, number, job["status"], len(pages), sum(len(page["blocks"]) for page in pages), seconds)

    def _must_fit(self, cost):
        if self._ledger.sums().of(scans=self._today()) + cost > self._most_a_day + 1e-9:
            raise Plain(f"What a day may cost for scans, Rs {self._most_a_day:.2f}, is used up or would be passed. Nothing was sent.")

    def _today(self):
        return day_of(self._clock())

    def _can_go_on(self, name, number):
        """Whether something can still come of this asking without paying again."""
        job = self._scans.job(name, number)
        if job is None or job["status"] in (REFUSED, *NOT_READ) or self._scans.has_reading(name, number):
            return False
        return "job" in job or self._clock() - job["asked"] < A_KEY_HOLDS

    async def _read(self, name, number, about, cost):
        """A new job. It stands in the ledger at its price before anything is sent, and there it stays if this is stopped on the way."""
        job = {"key": uuid.uuid4().hex, "asked": self._clock(), "pages": about["pages"], "language": about["row"]["language"], "paid": cost, "status": ASKED}
        try:
            with self._ledger.hold(COMMAND, PRODUCT, cost, {"scans": self._today()}, also=self._must_fit) as entry:
                self._scans.write_job(name, number, job)
                job = await self._to_its_end(name, number, job)
                if job["status"] in (*READ, *NOT_READ):  # what Sarvam takes for a page that it could not read is not known: it counts as read
                    entry.settle(f"{job['status']}, {job['read']} of {job['pages']} pages", cost)
        except NotBilled as refusal:
            self._scans.write_job(name, number, job | {"status": REFUSED, "why": str(refusal), "paid": 0.0})

    async def _go_on(self, name, number):
        """One that was begun before. The ledger has it already."""
        job = self._scans.job(name, number)
        try:
            await self._to_its_end(name, number, job)
        except NotBilled as refusal:
            if "job" not in job:
                self._scans.write_job(name, number, job | {"status": REFUSED, "why": str(refusal)})

    async def _to_its_end(self, name, number, job):
        """The job as it stands when nothing more is done for it here. Every step is written before it is told."""
        until = asyncio.get_running_loop().time() + self._too_long
        if "job" not in job:
            sent = await self._patiently(lambda: self._send(name, job), NotBilled)
            if sent is None:
                return job
            job = job | {"job": sent.job_id, "status": sent.status}
            self._scans.write_job(name, number, job)
        while job["status"] not in (*READ, *NOT_READ):
            if asyncio.get_running_loop().time() > until:
                return job
            job = await self._looked_at(name, number, job)
        if job["status"] in READ and (pages := await self._patiently(lambda: self._bring(job))):
            self._scans.write_reading(name, number, pages)
        return job

    async def _patiently(self, call, a_refusal=()):
        """What it gives, or None if nothing came however often. `a_refusal`: what is raised at once."""
        for wait in (*self._once_more, None):
            try:
                return await call()
            except a_refusal:
                raise
            except Plain:
                if wait is None:
                    return None
            await asyncio.sleep(wait)

    async def _send(self, name, job):
        with self._scans.scan(name).open("rb") as file:

            def send():
                file.seek(0)  # after a 429 it goes once more, and whole
                return self._client.doc_ai.parse(
                    file=[(SENT_AS, file, "application/pdf")], language=LANGUAGES[job["language"]].sarvam_code, output_format="md", content_type="printed",
                    idempotency_key=job["key"], request_options=SENDING,
                )  # fmt: skip

            return await self._asked(send)

    async def _looked_at(self, name, number, job):
        try:
            told = await self._asked(lambda: self._client.doc_ai.get_status(job["job"], request_options=ASKING))
        except Plain:  # it is asked again until the time is over
            told = None
        if told and told.status != job["status"]:
            over = {"ended": self._clock(), "read": told.usage.pages_succeeded or 0} if told.status in (*READ, *NOT_READ) else {}
            job = job | {"status": told.status, **over}
            self._scans.write_job(name, number, job)
        if job["status"] not in (*READ, *NOT_READ):
            await asyncio.sleep(self._every)
        return job

    async def _bring(self, job):
        address = await self._asked(lambda: self._client.doc_ai.get_download_url(job["job"], request_options=ASKING))
        return pages_of(await self._fetch(address), job["pages"])


async def fetched(address, transport=None):
    """The ZIP at an address that Sarvam gave. Without our key, for the address is somebody else's."""
    if not address.url.startswith("https://"):
        raise Plain(NOT_UNDERSTOOD)
    came = bytearray()
    try:
        async with httpx.AsyncClient(timeout=60, transport=transport) as client:
            async with client.stream(address.method, address.url, headers=address.headers or {}) as answer:
                answer.raise_for_status()
                async for piece in answer.aiter_bytes():
                    came += piece
                    if len(came) > MOST_OF_A_ZIP:
                        raise Plain(NOT_UNDERSTOOD)
    except httpx.HTTPError as problem:
        raise Plain(f"What Sarvam read did not come ({type(problem).__name__}).") from None
    return bytes(came)


def pages_of(came, most):
    """{the number of a page: what the ZIP holds for it, letter for letter}. Only the files of the pages are looked at."""
    pages = {}
    try:
        with zipfile.ZipFile(io.BytesIO(came)) as packed:
            for one in packed.infolist():
                found = OF_A_PAGE.search(one.filename)
                if found and one.file_size <= MOST_OF_A_PAGE:
                    pages[int(found[1])] = packed.read(one)
        whole = bool(pages) and all(1 <= number <= most and _is_a_page(json.loads(page)) for number, page in pages.items())
    except (zipfile.BadZipFile, ValueError, KeyError, TypeError, AttributeError, NotImplementedError, RuntimeError):
        whole = False
    if not whole:
        raise Plain(NOT_UNDERSTOOD)
    return pages


def _is_a_page(page):
    return all(
        isinstance(block["block_id"], str) and isinstance(block["text"], str) and isinstance(block["layout_tag"], str) and isinstance(block["reading_order"], int)
        and len(block["bbox_norm"]) == 4 and all(isinstance(side, (int, float)) for side in block["bbox_norm"])
        for block in page["blocks"]
    )  # fmt: skip


def as_a_time(seconds):
    """A moment as `job.json` holds it, for whoever reads it as Sarvam writes one."""
    return datetime.fromtimestamp(seconds, timezone.utc).isoformat()
