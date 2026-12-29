"""The real app for a rig: both programs on a new store, with the real LiveKit and the real Sarvam, whose keys come from the environment."""

import asyncio
import json
import os
import sys
import time
from contextlib import contextmanager

from livekit import api

import run
from book.ledger import DATA, LEDGER
from book.sarvam import Plain, tell
from server.calls import open_among
from server.close import close_calls
from server.limits import Limits, as_options
from server.rooms import rooms_of
from server.settings import livekit
from server.store import Store

HOME = DATA / "rig"
GONE = 5  # seconds within which a room that was closed is gone


def _rows():
    return LEDGER.read_text(encoding="utf-8").splitlines() if LEDGER.exists() else []


def _spent_since(mark):
    rows = [json.loads(row) for row in _rows()[mark:]]
    return list({row["request"]: row for row in rows}.values())  # a settled row replaces its first


async def _open_rooms(db):
    store, keys = Store(db), livekit(os.environ)
    names = rooms_of(store, time.time())
    store.close()
    async with api.LiveKitAPI(keys.url, keys.key, keys.secret) as kit:
        return await open_among(kit.room, names) if names else []


def open_rooms(db):
    """Which rooms of this store LiveKit has open now, asked for by their names. Not inside a running loop."""
    return asyncio.run(_open_rooms(db))


def _start(db, port, limit, server=("server",), **more):
    here = [sys.executable, "-m"]
    offered = {"languages": "en,kn,hi"}  # whoever begins in another language is walked as if nobody offered it
    today = as_options(Limits(rupees_a_day=limit, **offered, **more))  # the ledger holds what was spent today already
    both = ["--db", str(db), "--limit", str(limit), *today]
    run.start({"server": [*here, *server, "--port", str(port), *both], "worker": [*here, "worker", *both]}, HOME)


def another_day(db, port, limit, days):
    """Inside of `the_app`: both programs are stopped and started again on the same store, and the server's clock is so many days ahead."""
    run.stop(HOME)
    _start(db, port, limit, server=("tests.server_ahead", str(days)))


@contextmanager
def the_app(name, port, limit, **more):
    """`more`: what else of `server.limits.Limits` is set, as where another language is let in. Gives the store. At the end, also after a fault, no room of this store is open, and what it all cost is told."""
    HOME.mkdir(parents=True, exist_ok=True)
    db = HOME / f"{name}-{int(time.time())}.db"
    mark, began = len(_rows()), time.monotonic()
    _start(db, port, limit, **more)
    try:
        yield db
    finally:
        run.stop(HOME)
        closed, end = asyncio.run(close_calls(livekit(os.environ), db)), time.monotonic() + GONE
        while (still := open_rooms(db)) and time.monotonic() < end:
            time.sleep(0.5)
        tell(f"  rooms of this store: {closed} still open at the end and closed, {len(still)} open now")
        rows = _spent_since(mark)
        tell(f"  seconds: {time.monotonic() - began:.0f}; rupees: {sum(row['rupees'] for row in rows):.2f}")
        for product in sorted({row["product"] for row in rows}):
            mine = [row["rupees"] for row in rows if row["product"] == product]
            tell(f"  {product}: {len(mine)} requests, Rs {sum(mine):.3f}")
        if still:
            raise Plain(f"{len(still)} rooms are still open: run it again with LiveKit in reach, or close them by hand.")


class Noted(dict):
    """What was measured; each is told as it comes."""

    def note(self, what, value):
        self[what] = value
        tell(f"  {what}: {value}")

    def keep(self, name):
        (HOME / f"{name}.json").write_text(json.dumps(self, ensure_ascii=False, indent=1), encoding="utf-8")
