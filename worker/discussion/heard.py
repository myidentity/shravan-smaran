"""What somebody of a talk has said or typed, while Svaram deals with it (`lead.py`)."""

import asyncio
from dataclasses import dataclass, field


@dataclass
class Heard:
    """One remark or question, from its last word to what Svaram makes of it."""

    person: int
    language: str
    text: str  # as it was heard
    asks: bool
    at: float
    english: asyncio.Future
    row: asyncio.Future = field(default_factory=lambda: asyncio.get_running_loop().create_future())  # its number, or None
    played: bool = False  # a turn of one whom the app plays (played.py)
    typed: bool = False  # a question that came in letters (typed.py)
    goes_on: bool = False  # it stands in the store, and waits for its check
    decided: asyncio.Event = field(default_factory=asyncio.Event)  # of a remark: Svaram has put it right, or will not
