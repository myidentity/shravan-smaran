"""What the server and the worker read from the environment, and the names both must agree on."""

from dataclasses import dataclass

from book.ledger import DATA
from book.sarvam import Plain

PREFIX = "entry-"  # every room and every worker of this app carries it, so that no other app's calls are touched
DB = DATA / "club.db"
PORT = 8810

TOPIC = "svaram"  # the topic of every data message in a private room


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


def club_room(club):
    return f"{PREFIX}{club}-club"


def own_room(club, person):
    return f"{PREFIX}{club}-own-{person}"


def identity(person):
    """How a person is called inside a call."""
    return f"p-{person}"


def track_name(ask):
    """How the microphone's track of one press on "Ask a question" is called."""
    return f"ask-{ask}"
