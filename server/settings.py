"""What the server and the worker read from the environment, and the names both must agree on."""

import hashlib
import os
import re
from dataclasses import dataclass

from book.ledger import DATA
from book.sarvam import Plain

PREFIX = "entry-"  # every room and every worker of this app carries it, so that no other app's calls are touched
DB = DATA / "club.db"
PORT = 8810

TOPIC = "svaram"  # the topic of every data message in a private room
OURS_ALONE = 0o077  # what a new file does not allow: everything, to everybody else


def keep_files_private():
    """First of all in every program of the app: nobody else on the machine can read what it writes, the logs included."""
    os.umask(OURS_ALONE)


@dataclass(frozen=True)
class LiveKit:
    url: str
    key: str
    secret: str


def livekit(env):
    values = [(env.get(name) or "").strip() for name in ("LIVEKIT_URL", "LIVEKIT_API_KEY", "LIVEKIT_API_SECRET")]
    if not all(values):
        raise Plain("LiveKit's address and keys were not found: set LIVEKIT_URL, LIVEKIT_API_KEY, LIVEKIT_API_SECRET.")
    return LiveKit(*values)


def agent_name(env):
    """The name the worker answers to. There is no name to fall back on: a wrong one could take another app's calls."""
    name = (env.get("AGENT_NAME") or "").strip()
    if not name.startswith(PREFIX) or name == PREFIX:
        raise Plain(f"AGENT_NAME must be set, and must begin with {PREFIX}: nothing was started.")
    return name


KEEPERS_WORD, LETTERS_OF_IT = "KEEPERS_WORD", 20  # at least so many


def keepers_word(env):
    """The word that opens the keeper's page (`keeper.py`), or None: then there is no such page for anybody."""
    word = (env.get(KEEPERS_WORD) or "").strip()
    if word and not re.fullmatch(rf"[A-Za-z0-9_-]{{{LETTERS_OF_IT},}}", word):
        raise Plain(f"{KEEPERS_WORD} must have at least {LETTERS_OF_IT} letters, all of them from A to Z, digits, - or _: nothing was started.")
    return word or None


def _word_of(link):
    """A club's rooms are named after its link, not its number: another store, on another machine, has a club 1 too.
    Only a piece of the link's hash, for the link is the key to the club."""
    return hashlib.sha256(link.encode()).hexdigest()[:16]


def club_room(link):
    return f"{PREFIX}{_word_of(link)}-club"


def own_room(link, person):
    return f"{PREFIX}{_word_of(link)}-own-{person}"


def identity(person):
    """How a person is called inside a call."""
    return f"p-{person}"


def track_name(ask):
    """How the microphone's track of one press on "Ask a question" is called."""
    return f"ask-{ask}"
