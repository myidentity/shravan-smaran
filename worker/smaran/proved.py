"""The check of a card: what code can see for itself first, then the model that checks: one request a card, and a second where
only some of its points are left."""

import re
from dataclasses import replace

from book.names import LETTERS
from worker.checks import check, yes_or_no
from worker.smaran.texts import ADDS, ANSWERS, TELLS
from worker.smaran.written import FEWEST_POINTS, MOST_POINTS, twice

TOLD = 0.5  # from here on the lines tell a point, and the points answer the question
ADDED = 0.5  # from here on a point adds something that no line tells
SILENT = 20.0  # seconds after which a check counts as broken off
MARKS = " '\"‘’“”"  # quotation marks may be missing or added at the ends of a quote

# At the beginning of a sentence, after a quotation mark too. The card is read alone: nobody could know what "It" is.
NAMES_NOBODY = re.compile(r"(?:^|[.!?]['\"’”]*\s+)['\"‘“]*(?:it|this|that)\b", re.IGNORECASE)

LEANS = re.compile(r"^['\"‘“]*(?:she|he|they)\b", re.IGNORECASE)


async def proved(card, given, client, purse):
    """The card with the points that may stay, three at most, or None if it may not."""
    if not _stands(card.words, given.author.get(card.line, "")):
        return None
    asked = [n for n, point in enumerate(card.points) if not NAMES_NOBODY.search(point["en"])]
    if len(asked) < FEWEST_POINTS:
        return None
    looks = await _look(given, client, purse, _of_points(card, asked) | _of_card(card, asked))
    stay = _staying(card, asked, looks)[:MOST_POINTS]
    if len(stay) < FEWEST_POINTS:
        return None
    if stay != asked:  # what is left must answer the question by itself
        looks = await _look(given, client, purse, _of_card(card, stay))
    return replace(card, points=tuple(card.points[n] for n in stay)) if looks["answers"].noul >= TOLD else None


async def _look(given, client, purse, questions):
    return await twice(lambda: check(client, purse, given.state, questions), SILENT)


def _stands(quote, line):
    """Whether these words stand in the line letter for letter, each word whole."""
    words = quote.strip(MARKS)
    return bool(words) and re.search(rf"(?<![{LETTERS}]){re.escape(words)}(?![{LETTERS}])", line) is not None


def _of_points(card, places):
    return {
        f"{name}_{n}": yes_or_no(text.format(point=card.points[n]["en"]))
        for n in places
        for name, text in (("tells", TELLS), ("adds", ADDS))
    }


def _of_card(card, places):
    points = " ".join(card.points[n]["en"] for n in places)
    return {"answers": yes_or_no(ANSWERS.format(question=card.question["en"], points=points))}


def _staying(card, asked, looks):
    """The places of the points that may stay. One that begins with "She" says something only right after the one before it."""
    stay = []
    for n in asked:
        is_so = looks[f"tells_{n}"].noul >= TOLD and looks[f"adds_{n}"].noul < ADDED
        if is_so and (n - 1 in stay or not LEANS.search(card.points[n]["en"])):
            stay.append(n)
    return stay
