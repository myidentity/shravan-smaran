"""A page and its cards, the same for whoever reads alone and in a club."""

from server.messages import CARD_MOVES
from server.moves import Refused
from server.smaran.days import today


def press(cards, page, t, message):
    """A press on one of her cards, or the wish to see them. Whose cards they are is known from the connection, whatever else the message says."""
    if page.person is None:
        raise Refused("nobody yet")
    if t != "cards" and message.get("day") != today(cards.clock()):
        raise Refused("shown on another day")  # midnight has passed on a page that had no line, or the press was long on its way
    getattr(cards, t)(page.person, *(message.get(name) for name in CARD_MOVES[t]))
    page.cards = {}  # which no answer is: it is told them now, and from now on after every change
    tell(cards, page)


def tell(cards, page):
    """A page that has asked for them, if they are others now than it was told last."""
    if page.cards is None:
        return
    now = cards.shown(page.person)
    if now != page.cards:
        page.cards = now
        page.tell("cards", **now)


def forget(page):
    """It has left: from now on it is told of its cards when it asks again."""
    page.cards = None
