"""Questions in writing, answered in the server's process: `MESSAGES.md`, "A question in writing". It opens no call and needs no
LiveKit. This is the only code outside of the worker's own program that sees a private question.
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class Whose:
    """For whom a request to Sarvam is paid. Every row of the ledger that a question makes holds both."""

    room: str  # the name of their own room (`server.settings.own_room`): every store has a person 1
    mark: str | None  # of the address they came from, or None where it is not known


class WrittenAnswers:
    """`client` is Sarvam's kit, `limits` a `server.limits.Limits`. Everything is used inside one running loop."""

    def __init__(self, *, db_path, night, client, purse, limits, clock):
        raise NotImplementedError

    def refuses(self, person, whose):
        """Whether a new question of theirs is taken now: None, or why not: "all" (no rupees are left for it), "busy" (one of theirs, or
        too many from their address, are under way, or too many stand in line)."""
        raise NotImplementedError

    def take(self, person, ask, text, whose, tell):
        """Take a question and return at once, when it stands in `questions`. `ask`: the number of its row in `asks`, which the server has
        written. `tell(message)` is called once, later, with the `written` of `MESSAGES.md` but for `q`, which the server adds from its own row,
        never before this has returned.
        The same `ask` again asks and pays for nothing new: its answer is told, or will be. Raises nothing for what goes wrong at Sarvam."""
        raise NotImplementedError

    def over(self, whose):
        """What is used up for them today: None, "talk" or "all". Cheap enough to be asked for each message to a page."""
        raise NotImplementedError

    async def sound(self, word):
        """The sound at `/said/<word>` as (content type, an async iterator of bytes that begins as soon as there is sound), or None for a word
        that stands under no answer. Raises `worker.voice.VoiceFailed`, or `worker.asking.OutOfMoney`."""
        raise NotImplementedError

    async def close(self):
        raise NotImplementedError


def written_answers(env, *, db_path, night, limit, limits, clock):
    """A `WrittenAnswers` for the server's program: Sarvam's kit with the key of `env`, and the one ledger with `limit` rupees over
    everything it holds. Raises `Plain`, one sentence, without a key or without a limit."""
    raise NotImplementedError
