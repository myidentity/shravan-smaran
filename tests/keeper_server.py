"""The keeper's page for the tests: a word, a folder of its own for the scans, a ledger of its own, and a made-up Sarvam."""

import time
from types import SimpleNamespace

from book.ledger import Ledger
from book.read_scan import ScanReader
from book.scans import Scans
from server.keeper import FILES, Keeper
from server.keeper_desk import Desk
from tests.stand_in import MadeDocAi, pages_read
from worker.asking import asked

THE_WORD = "a-made-up-word-for-the-keeper"


def a_keeper(folder, night=None, sarvam=None, behind_a_proxy=False, clock=time.time, most_a_day=20.0, note=None, **times):
    """`folder`: `scans/` and the ledger are made in it. `sarvam`: a `MadeDocAi`."""
    sarvam = sarvam or MadeDocAi(pages_read(5))
    scans, ledger = Scans(folder / "scans"), Ledger(folder / "ledger.jsonl", limit=100.0)
    times = {"every": 0.01, "too_long": 1.0, "once_more": (0.01, 0.01)} | times
    reader = ScanReader(SimpleNamespace(doc_ai=sarvam), asked, scans, ledger, most_a_day, clock, note, sarvam.fetch, **times)
    keeper = Keeper(THE_WORD, Desk(scans, reader, night, clock, FILES), behind_a_proxy)
    keeper.sarvam, keeper.scans, keeper.ledger = sarvam, scans, ledger
    return keeper


async def let_in(server):
    """The word is opened once: the header that a browser sends from then on."""
    async with server.http.get(f"{server.address}/keeper/{THE_WORD}", allow_redirects=False) as answer:
        return {"Cookie": answer.headers["Set-Cookie"].split(";")[0]}
