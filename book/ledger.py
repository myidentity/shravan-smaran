"""The one ledger: what every paid command has spent, in `data/` (outside git).

A request is written down BEFORE it is sent, at the most it can cost, and settled when its answer is there. One that
fails on its way stays at its most, because Sarvam may have done the work. When the sum would pass a command's
`--limit`, the request is not sent. A lock on the ledger makes that hold for several commands at once.

A row that a person's question made also says `day` (`book/day.py`), `whose` it was and from which `mark`; no other row has a day. One that was asked or
said in a club says which `club`, and in an open evening `visits` too. A letter that was put into another language says
`letters`, the sum of whoever pays for it, and `letters_club`, that of their club; its `club` is there to be read and is not
added up: letters never use up what a club may ask and say. What was asked of the shelf says `shelf`, with `shelf_person` and `shelf_address`, and counts in no sum of what
somebody asks Svaram. A scan that the app's keeper had read says with `scans` on which day, and has no `day`: it takes nothing from what readers may use up.
"""

import fcntl
import json
import os
import threading
import time
import uuid
from collections import defaultdict
from contextlib import contextmanager
from datetime import datetime
from pathlib import Path

from book.sarvam import NotBilled, Plain

DATA = Path(__file__).parent.parent / "data"
LEDGER = DATA / "ledger.jsonl"
OWNER_ONLY, EVERYBODY_ELSE = 0o600, 0o077  # file modes: what was spent is nobody else's on the machine
USUAL_LIMIT = 20.0  # rupees, over everything the ledger holds; give --limit for more
ON_ITS_WAY = "on its way"  # the amount of a request that is not settled
# The sums of a day that a row counts in, beside everybody's.
QUESTIONS, LETTERS, SHELF = ("whose", "mark", "club", "visits"), ("letters", "letters_club"), ("shelf", "shelf_person", "shelf_address")
JUST_SENT = 60.0  # seconds after which the answer to a request will not come any more


class Entry:
    """One request in the ledger. `settle` says what it was and what it cost, once the answer is there."""

    def __init__(self):
        self.settled = None

    def settle(self, amount, rupees):
        self.settled = (amount, rupees)


class Sums:
    """What the ledger's file adds up to. It grows without end, so each look reads only what has come since the last one."""

    def __init__(self, path):
        self._path, self._one_at_a_time = path, threading.Lock()
        self._begin_anew()

    def _begin_anew(self):
        self._file, self._read = None, 0
        self._sums = defaultdict(float)
        self._open = {}  # {request: (rupees, the sums it counts in)}, until its second row says what it cost
        self._just_sent = {}  # {request: when it was read here}, of the same

    def look(self):
        with self._one_at_a_time:
            try:
                file = self._path.open("rb")
            except FileNotFoundError:
                self._begin_anew()
                return self
            with file:
                self._read_on(file)
            too_long_ago = time.monotonic() - JUST_SENT
            self._just_sent = {request: at for request, at in self._just_sent.items() if at > too_long_ago}
        return self

    def _read_on(self, file):
        found = os.fstat(file.fileno())
        if self._file != (found.st_dev, found.st_ino) or found.st_size < self._read:
            self._begin_anew()
            self._file = found.st_dev, found.st_ino
        file.seek(self._read)
        new = file.read()
        whole = new[: new.rfind(b"\n") + 1]  # of a row that is being written just now there may be a part
        for row in whole.splitlines():
            self._add(json.loads(row))
        self._read += len(whole)

    def _add(self, row):
        """A request's second row, the settled one, takes the place of its first."""
        request, rupees = row.get("request"), row["rupees"]
        before, sums = self._open.pop(request, (0.0, _sums_of(row)))
        self._just_sent.pop(request, None)
        for name in sums:
            self._sums[name] += rupees - before
        if row.get("amount") == ON_ITS_WAY:
            self._open[request], self._just_sent[request] = (rupees, sums), time.monotonic()

    def of(self, day=None, **one):
        """Rupees of everything; or of a day's questions; or of those of `whose`, `mark`, `club` or `visits` among them, or of the
        letters of `letters` or `letters_club`, or of the shelf's. A request that is not settled counts at the most it can cost."""
        return self._sums.get(_name(day, **one), 0.0)

    def settled(self, day=None, **one):
        """The same without what was sent a moment ago, whose true cost is not known yet."""
        name = _name(day, **one)
        waiting = [self._open[request] for request in self._just_sent]
        return self.of(day, **one) - sum(rupees for rupees, sums in waiting if name in sums)


def _name(day, **one):
    return day, *one.items()


def _sums_of(row):
    day = row.get("day")
    names = [_name(None), *([_name(None, scans=row["scans"])] if row.get("scans") else [])]
    if day:
        kinds = LETTERS if row.get("letters") else SHELF if row.get("shelf") else QUESTIONS
        names += [_name(day), *(_name(day, **{kind: row[kind]}) for kind in kinds if row.get(kind))]
    return names


class Ledger:
    def __init__(self, path=LEDGER, limit=USUAL_LIMIT):
        self.path = Path(path)
        self.limit = limit
        self._sums = Sums(self.path)

    def sums(self):
        """Everything that is spent, as it stands in the file now."""
        return self._sums.look()

    def spent(self):
        """Rupees spent by every command so far; a request that is not settled counts at the most it can cost."""
        return self.sums().of()

    def check(self, cost):
        """Refuse a cost that would take the sum past the limit."""
        spent = self.spent()
        if spent + cost > self.limit + 1e-9:
            raise Plain(
                f"Stopped at the limit of Rs {self.limit:.2f}: Rs {spent:.2f} is spent or on its way, "
                f"and the next request can cost Rs {cost:.4f}."
            )

    @contextmanager
    def hold(self, command, product, most, about=None, also=None):
        """Around one request: enter it at its most, or refuse it; settle it afterwards. `about`: what else its rows hold.
        `also(most)`: one more look, which may refuse it too."""
        row = {"request": uuid.uuid4().hex[:12], "command": command, "product": product, **(about or {})}
        with self._locked():
            self.check(most)
            if also:
                also(most)
            self._write(row | {"amount": ON_ITS_WAY, "rupees": most})
        entry = Entry()
        try:
            yield entry
        except NotBilled:
            entry.settle("not billed", 0.0)
            raise
        finally:
            if entry.settled:
                amount, rupees = entry.settled
                with self._locked():
                    self._write(row | {"amount": amount, "rupees": round(rupees, 6)})

    @contextmanager
    def _locked(self):
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self.path.with_suffix(".lock").open("w") as lock:
            fcntl.flock(lock, fcntl.LOCK_EX)
            yield
            for found in (self.path, self.path.with_suffix(".lock")):
                if found.exists() and found.stat().st_mode & EVERYBODY_ELSE:
                    found.chmod(OWNER_ONLY)

    def _write(self, row):
        when = {"when": datetime.now().astimezone().isoformat(timespec="seconds")}
        with self.path.open("a", encoding="utf-8") as ledger:
            ledger.write(json.dumps(when | row, ensure_ascii=False) + "\n")


def add_limit_argument(parser):
    parser.add_argument("--yes", action="store_true", help="really send it (this costs); without it nothing is sent")
    parser.add_argument(
        "--limit",
        type=float,
        default=USUAL_LIMIT,
        help=f"stop before the ledger's sum passes this many rupees (Rs {USUAL_LIMIT:.0f} if left out)",
    )
