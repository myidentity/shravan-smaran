"""A server whose shelf of clubs can be asked, and its shelf of books too: the app's own askings, with one line of requests and one purse, over stand-ins for Sarvam."""

from contextlib import asynccontextmanager

from server.limits import Limits
from server.ours import OURS
from tests.clubs_stand_ins import AtTheClubs
from tests.made_written import MadeWritten
from tests.server_club_shelf import Shelf
from tests.server_web import running
from tests.shelf_stand_ins import FIVE, HERE, AtTheShelf, Wire, beside
from tests.worker_stand_ins import purse_in
from worker.clubs_asked import ClubsAsked
from worker.shelf import Asking
from worker.spending import Spending
from worker.turns import Turns

NOW = 1_798_000_000.0
SLOW, KANNADA, MOTHERS, OWN = (one.name for one in OURS)


@asynccontextmanager
async def with_clubs_to_ask(tmp_path, night, sarvam=None, wire=None, in_line=20, more=None, **limits):
    """The `Shelf` of `server_club_shelf.py`, with the app's own four on it, and with `sarvam`, `wire`, `asking` and `spending`."""
    written, sarvam, wire = MadeWritten(), sarvam or AtTheClubs(SLOW), wire or Wire({"query: ": beside(*FIVE)}, later=0.02)
    turns, spending = Turns(5), Spending(purse_in(tmp_path), Limits(**limits), lambda: NOW)
    written.shelf = Asking(AtTheShelf(), wire.way(), turns, spending, in_line, vectors=HERE)
    written.clubs = ClubsAsked(sarvam, wire.way(), turns, spending, in_line)
    async with running(tmp_path, night, written=written, **limits, **(more or {})) as server:
        shelf = Shelf(server)
        shelf.ours()
        shelf.sarvam, shelf.wire, shelf.asking, shelf.spending = sarvam, wire, written.clubs, spending
        yield shelf
        await written.clubs.close()
        await written.shelf.close()


async def ask(page, q=1, text="Somebody to write to, without a fixed hour", code="en", **more):
    """What is answered at once."""
    return await page.press("ask_clubs", q=q, text=text, code=code, **more)


async def found(page, q=1, **more):
    """What is found, some time later."""
    assert (await ask(page, q, **more))["t"] == "ok"
    return await told_of(page, "clubs_found")


async def told_of(page, t):
    while (message := await page.next())["t"] != t:
        pass
    return message
