"""Reading what a page sends: `MESSAGES.md`, from the page to the server. Nothing in it is believed."""

import json

LONGEST = 4096  # bytes of one message
LONGEST_WORD = 200
BIGGEST_NUMBER = 2**53  # beyond it a browser cannot count by one

# Each press, and what it carries besides `n`.
MOVES = {
    "language": ("code",),
    "come_in": ("name",),
    "start": (),
    "wait": (),
    "at": ("line",),
    "pause": ("line",),
    "go_on": (),
    "ask": ("line",),
    "ended": (),
    "leave": (),
}
# The same for whoever reads alone.
MOVES_ALONE = {
    "language": ("code",),
    "go_on": ("way", "line"),
    "restart": ("way",),
    "at": ("line",),
    "view": ("first", "last"),
    "read_far": ("first", "last"),
    "pause": ("line",),
    "ended": (),
    "ask": ("line",),
    "leave": (),
}
WITHOUT_ANSWER = ("at", "view", "stir")
KNOWN = {"hello", "here", "pass", "stir", "begin", "typed", *MOVES, *MOVES_ALONE}


def understood(text):
    """The message as a dict, or None for one that is not to be answered."""
    try:
        message = json.loads(text)
    except (ValueError, RecursionError):  # the second: Python 3.11, at a thousand brackets one inside the other
        return None
    if not isinstance(message, dict) or not isinstance(message.get("t"), str) or message["t"] not in KNOWN:
        return None
    if message["t"] not in WITHOUT_ANSWER and not is_count(message.get("n")):
        return None
    return message


def is_word(value):
    """Whether this can be a link, a secret or a page's own word: plain letters and signs, and not many."""
    return isinstance(value, str) and value.isascii() and 0 < len(value) <= LONGEST_WORD


def is_count(value):
    """Whether a page can have counted or thrown this number."""
    return type(value) is int and 0 <= value < BIGGEST_NUMBER
