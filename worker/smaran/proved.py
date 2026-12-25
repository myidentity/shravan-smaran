"""The check of a card: what code can see for itself first, then the model that checks, one request a card."""

import re
from dataclasses import replace

from book.names import LETTERS
from worker.checks import check, yes_or_no
from worker.smaran.texts import ADDS, ANSWERS, TELLS
from worker.smaran.written import FEWEST_POINTS, twice

TOLD = 0.5  # from here on the lines tell a point, and the points answer the question
ADDED = 0.5  # from here on a point adds something that no line tells
SILENT = 20.0  # seconds after which a check counts as broken off
MARKS = " '\"‘’“”"  # quotation marks may be missing or added at the ends of a quote

# At the beginning of a sentence, after a quotation mark too. The card is read alone: nobody could know what "It" is.
NAMES_NOBODY = re.compile(r"(?:^|[.!?]['\"’”]*\s+)['\"‘“]*(?:it|this|that)\b", re.IGNORECASE)


async def proved(card, given, client, purse):
    """The card with the points that may stay, or None if it may not."""
    if not _stands(card.words, given.author.get(card.line, "")):
        return None
    card = _with(card, [point for point in card.points if not NAMES_NOBODY.search(point["en"])])
    if card is None:
        return None
    looks = await twice(lambda: check(client, purse, given.state, _questions(card)), SILENT)
    if looks["answers"].noul < TOLD:
        return None
    return _with(card, [point for n, point in enumerate(card.points) if _may_stay(looks, n)])


def _stands(quote, line):
    """Whether these words stand in the line letter for letter, each word whole."""
    words = quote.strip(MARKS)
    return bool(words) and re.search(rf"(?<![{LETTERS}]){re.escape(words)}(?![{LETTERS}])", line) is not None


def _with(card, points):
    return replace(card, points=tuple(points)) if len(points) >= FEWEST_POINTS else None


def _questions(card):
    points = [point["en"] for point in card.points]
    of_points = {
        f"{name}_{n}": yes_or_no(text.format(point=point))
        for n, point in enumerate(points)
        for name, text in (("tells", TELLS), ("adds", ADDS))
    }
    answers = ANSWERS.format(question=card.question["en"], points=" ".join(points))
    return of_points | {"answers": yes_or_no(answers)}


def _may_stay(looks, n):
    return looks[f"tells_{n}"].noul >= TOLD and looks[f"adds_{n}"].noul < ADDED
