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
# The moves of a discussion, and what each carries.
DISCUSSION_MOVES = {
    "discuss": ("line",),
    "join": ("line",),
    "not_now": (),
    "call_svaram": (),
}
# The presses on a card (server/smaran/). `cards` asks for those of today.
CARD_MOVES = {
    "cards": (),
    "remembered": ("card",),
    "forgot": ("card",),
    "not_today": (),
}
# The moves of whoever reads alone.
MOVES_ALONE = {
    "language": ("code",),
    "open_book": ("book",),
    "go_on": ("way", "line", "night", "book"),
    "restart": ("way", "night", "book"),
    "at": ("line",),
    "view": ("first", "last"),
    "read_far": ("first", "last"),
    "pause": ("line",),
    "ended": (),
    "ask": ("line",),
    "leave": (),
}
# What she kept from the night (server/smaran/cards.py): it is answered, and changes nothing.
KEPT = "night_cards"
# At the club's door: who a browser is, and what only she who started the club can change.
DOOR_MOVES = {
    "be": ("code", "who", "name", "colour", "own"),
    "set_hour": ("days", "half_hour"),
    "let_in_again": ("person",),
    "set_door": ("door",),
    "take_out": ("person",),
}
# The letters of a club that writes (server/letters.py).
LETTER_MOVES = {
    "letters": ("night",),
    "letters_shut": (),
    "send_letter": ("night", "typed", "words"),
    "take_back": ("letter",),
}
# What only the page of `/club` sends: the open evening, the shelf of clubs, and starting a club.
EVENING_MOVES = {
    "join_now": ("code",),
    "enough": (),
    "start_club": ("code", "kind", "name", "her", "friends", "hour", "open", "about"),
    "come_along": ("club",),
    "ask_clubs": ("q", "code", "text"),
}
# Asking the shelf at `/`, by anybody (server/shelf.py). `hear_shelf` comes from `/club` too, for the shelf of clubs.
SHELF_MOVES = ("ask_shelf", "hear_shelf")
WITHOUT_ANSWER = ("at", "view", "stir", "letters_shut")
KNOWN = {"hello", "here", "pass", "stir", "begin", "typed", *MOVES, *DISCUSSION_MOVES, *CARD_MOVES, *MOVES_ALONE, *EVENING_MOVES, *DOOR_MOVES, *LETTER_MOVES, *SHELF_MOVES, "leave_club", KEPT}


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
