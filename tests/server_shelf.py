"""A server whose shelf can be asked: the app's own `Asking`, over stand-ins for Sarvam."""

from contextlib import asynccontextmanager

from server.limits import Limits
from tests.made_written import MadeWritten
from tests.server_web import running
from tests.shelf_stand_ins import FIVE, HERE, AtTheShelf, Wire, beside
from tests.worker_stand_ins import purse_in
from worker.shelf import Asking
from worker.spending import Spending
from worker.turns import Turns

NOW = 1_798_000_000.0


@asynccontextmanager
async def with_a_shelf(tmp_path, night, sarvam=None, wire=None, in_line=20, more=None, **limits):
    """`more`: what else `running` takes. The server has `sarvam`, `wire`, `turns`, `asking` and `spending` beside its own."""
    written, sarvam, wire = MadeWritten(), sarvam or AtTheShelf(), wire or Wire({"query: ": beside(*FIVE)}, later=0.02)
    turns, spending = Turns(5), Spending(purse_in(tmp_path), Limits(**limits), lambda: NOW)
    written.shelf = Asking(sarvam, wire.way(), turns, spending, in_line, vectors=HERE)
    async with running(tmp_path, night, written=written, **limits, **(more or {})) as server:
        server.sarvam, server.wire, server.turns, server.asking, server.spending = sarvam, wire, turns, written.shelf, spending
        yield server
        await written.shelf.close()


async def ask(page, q=1, text="Quiet poems for a rainy evening", code="en", **more):
    """What is answered at once."""
    return await page.press("ask_shelf", q=q, text=text, code=code, **more)


async def found(page, q=1, **more):
    """What is found, some time later."""
    assert (await ask(page, q, **more))["t"] == "ok"
    return await page.told_of("shelf_found")


async def nobody_at(server, **more):
    """A page at `/` of who is nobody yet."""
    page = await server.alone(**more)
    await page.hello()
    return page
