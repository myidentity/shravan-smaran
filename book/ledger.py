"""The one ledger: what every paid command has spent, in `data/` (outside git).

A request is written down BEFORE it is sent, at the most it can cost, and settled when its answer is there. One that
fails on its way stays at its most, because Sarvam may have done the work. When the sum would pass a command's
`--limit`, the request is not sent. A lock on the ledger makes that hold for several commands at once.
"""

import fcntl
import json
import uuid
from contextlib import contextmanager
from datetime import datetime
from pathlib import Path

from book.sarvam import NotBilled, Plain

DATA = Path(__file__).parent.parent / "data"
LEDGER = DATA / "ledger.jsonl"
OWNER_ONLY, EVERYBODY_ELSE = 0o600, 0o077  # file modes: what was spent is nobody else's on the machine
USUAL_LIMIT = 20.0  # rupees, over everything the ledger holds; give --limit for more


class Entry:
    """One request in the ledger. `settle` says what it was and what it cost, once the answer is there."""

    def __init__(self):
        self.settled = None

    def settle(self, amount, rupees):
        self.settled = (amount, rupees)


class Ledger:
    def __init__(self, path=LEDGER, limit=USUAL_LIMIT):
        self.path = Path(path)
        self.limit = limit

    def spent(self):
        """Rupees spent by every command so far; a request that is not settled counts at the most it can cost."""
        if not self.path.exists():
            return 0.0
        rows = [json.loads(row) for row in self.path.read_text(encoding="utf-8").splitlines()]
        requests = {row.get("request", place): row["rupees"] for place, row in enumerate(rows)}
        return sum(requests.values())  # a request's later row, the settled one, has replaced its first

    def check(self, cost):
        """Refuse a cost that would take the sum past the limit."""
        spent = self.spent()
        if spent + cost > self.limit + 1e-9:
            raise Plain(
                f"Stopped at the limit of Rs {self.limit:.2f}: Rs {spent:.2f} is spent or on its way, "
                f"and the next request can cost Rs {cost:.4f}."
            )

    @contextmanager
    def hold(self, command, product, most):
        """Around one request: enter it at its most, or refuse it; settle it afterwards."""
        row = {"request": uuid.uuid4().hex[:12], "command": command, "product": product}
        with self._locked():
            self.check(most)
            self._write(row | {"amount": "on its way", "rupees": most})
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
