"""The check of a card: what code can see for itself first, then the model that checks: one request a card, and a second where
only some of its points are left."""

import re
from dataclasses import replace

from book.names import LETTERS
from worker.checks import check, yes_or_no
from worker.smaran.texts import ADDS, ANSWERS, TELLS
from worker.smaran.written import MOST_POINTS, twice

ENOUGH = 1  # points that stand. The model is asked for `written.FEWEST_POINTS` at least, which is another number
TOLD = 0.5  # from here on the lines tell a point, and the points answer the question
ADDED = 0.5  # from here on a point adds something that no line tells
SILENT = 20.0  # seconds after which a check counts as broken off
MARKS = " '\"‘’“”"  # quotation marks may be missing or added at the ends of a quote

# At the beginning of a sentence, after a quotation mark too. The card is read alone: nobody could know what "It" is.
NAMES_NOBODY = re.compile(r"(?:^|[.!?]['\"’”]*\s+)['\"‘“]*(?:it|this|that)\b", re.IGNORECASE)

LEANS = re.compile(r"^['\"‘“]*(?:she|he|they)\b", re.IGNORECASE)


async def proved(card, given, client, purse, note=lambda why: None):
    """The card with the points that may stay, three at most, or None if it may not. `note(why)` is told what went, and why."""
    if not _stands(card.words, given.author.get(card.line, "")):
        note(f"its quote does not stand in line {card.line}")
        return None
    asked = [n for n, point in enumerate(card.points) if not NAMES_NOBODY.search(point["en"])]
    if len(asked) < ENOUGH:
        note("no point is left")
        return None
    looks = await _look(given, client, purse, _of_title(card) | _of_points(card, asked) | _of_card(card, asked))
    if (sure := looks["tells_title"].noul) < TOLD:
        note(f"the lines do not tell its title ({sure:.2f})")
        return None
    stay = _staying(card, asked, looks, note)[:MOST_POINTS]
    if len(stay) < ENOUGH:
        note("no point is left")
        return None
    kept = replace(card, points=tuple(card.points[n] for n in stay))
    if stay != asked:  # what is left must answer the question by itself
        return kept if await still_answers(kept, given, client, purse, note) else None
    return kept if _answers(looks, note) else None


async def still_answers(card, given, client, purse, note):
    """Whether the points of a card that has lost some answer its question by themselves."""
    return _answers(await _look(given, client, purse, _of_card(card, range(len(card.points)))), note)


def that_can_be_read(card, places, note):
    """Of these places of its points those that may stay beside each other: one that begins with "She" says something only right after the
    one before it."""
    stay = []
    for n in places:
        said = card.points[n]["en"]
        if n - 1 in stay or not LEANS.search(said):
            stay.append(n)
        else:
            note(f"left out, without the one before it nobody knows who it is about: {said}")
    return stay


async def _look(given, client, purse, questions):
    return await twice(lambda: check(client, purse, given.state, questions), SILENT)


def _stands(quote, line):
    """Whether these words stand in the line letter for letter, each word whole."""
    words = quote.strip(MARKS)
    return bool(words) and re.search(rf"(?<![{LETTERS}]){re.escape(words)}(?![{LETTERS}])", line) is not None


def _of_title(card):
    """By the first question alone. Measured on six titles: it gave 0.84, 0.89 and 0.88 to true ones, 0.04, 0.12 and 0.05 to untrue ones; whether
    something is added got 0.41, 0.68 and 0.72 for the true, 0.68, 0.65 and 0.25 for the untrue. That question cannot judge a phrase."""
    return {"tells_title": yes_or_no(TELLS.format(point=card.title["en"]))}


def _of_points(card, places):
    return {
        f"{name}_{n}": yes_or_no(text.format(point=card.points[n]["en"]))
        for n in places
        for name, text in (("tells", TELLS), ("adds", ADDS))
    }


def _of_card(card, places):
    points = " ".join(card.points[n]["en"] for n in places)
    return {"answers": yes_or_no(ANSWERS.format(question=card.question["en"], points=points))}


def _answers(looks, note):
    sure = looks["answers"].noul
    if sure < TOLD:
        note(f"its points do not answer its question ({sure:.2f})")
    return sure >= TOLD


def _staying(card, asked, looks, note):
    """The places of the points that may stay."""
    stand = []
    for n in asked:
        tells, adds, said = looks[f"tells_{n}"].noul, looks[f"adds_{n}"].noul, card.points[n]["en"]
        if tells < TOLD:
            note(f"left out, the lines do not tell it ({tells:.2f}): {said}")
        elif adds >= ADDED:
            note(f"left out, it adds something ({adds:.2f}): {said}")
        else:
            stand.append(n)
    return that_can_be_read(card, stand, note)
