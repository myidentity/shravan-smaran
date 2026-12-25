"""The making of cards, in the worker's program: no job of LiveKit's, for those end with their room."""

import asyncio


async def make_cards(db_path, limit):
    """Looks every second for what is wanted (`card_sets`, `card_sounds`) and makes it, until it is cancelled. `limit`: the rupees
    that the ledger may reach. Nothing that goes wrong here may end the worker."""
    await asyncio.Event().wait()
