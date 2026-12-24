"""The one ledger: what every paid command has spent, one row a request, in `data/` (outside git).

A command asks the ledger before it sends anything; when the sum would pass its `--limit`, nothing more is sent.
"""

import json
import threading
from contextlib import contextmanager
from datetime import datetime
from pathlib import Path

from book.sarvam import Plain

DATA = Path(__file__).parent.parent / "data"
LEDGER = DATA / "ledger.jsonl"
USUAL_LIMIT = 20.0  # rupees, over everything the ledger holds; give --limit for more


class Ledger:
    def __init__(self, path=LEDGER, limit=USUAL_LIMIT):
        self.path = Path(path)
        self.limit = limit
        self._held = 0.0
        self._lock = threading.Lock()

    def spent(self):
        """Rupees spent by every command so far."""
        if not self.path.exists():
            return 0.0
        return sum(json.loads(row)["rupees"] for row in self.path.read_text(encoding="utf-8").splitlines())

    def check(self, cost):
        """Refuse a cost that would take the sum past the limit."""
        spent = self.spent() + self._held
        if spent + cost > self.limit:
            raise Plain(
                f"Stopped at the limit of Rs {self.limit:.2f}: Rs {spent:.2f} is spent or on its way, "
                f"and the next request can cost Rs {cost:.4f}."
            )

    @contextmanager
    def hold(self, most):
        """Keep `most` rupees aside while a request is on its way, so that several at once cannot pass the limit."""
        with self._lock:
            self.check(most)
            self._held += most
        try:
            yield
        finally:
            with self._lock:
                self._held -= most

    def add(self, command, product, amount, rupees):
        row = {
            "when": datetime.now().astimezone().isoformat(timespec="seconds"),
            "command": command,
            "product": product,
            "amount": amount,
            "rupees": round(rupees, 6),
        }
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self._lock, self.path.open("a", encoding="utf-8") as ledger:
            ledger.write(json.dumps(row, ensure_ascii=False) + "\n")


def add_limit_argument(parser):
    parser.add_argument("--yes", action="store_true", help="really send it (this costs); without it nothing is sent")
    parser.add_argument(
        "--limit",
        type=float,
        default=USUAL_LIMIT,
        help=f"stop before the ledger's sum passes this many rupees (Rs {USUAL_LIMIT:.0f} if left out)",
    )
