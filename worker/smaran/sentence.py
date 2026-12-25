"""Which sentence of the book stands under a card. The check that chooses the line under an answer in writing (`worker/rests.py`) chooses it here too, among the
part's lines and for the points that were proved. Where it finds none, the line stays on which the card says that it rests, if its quote stands there.
Only the number is chosen: the words are the book's own, copied by code.
"""

import re

from book.cards import LONGEST
from book.languages import LANGUAGES
from book.names import LETTERS
from worker.checks import check
from worker.rests import SHOWN_FROM, likeliest
from worker.smaran.given import ENGLISH
from worker.smaran.proved import SILENT
from worker.smaran.written import twice
from worker.told import Told

MARKS = " '\"‘’“”"  # quotation marks may be missing or added at the ends of a quote


async def its_sentence(card, given, night, client, purse, note):
    """The number of its line, or None. No line is offered that is too long in some language, and none from outside the part."""
    lines = _with_room(night)
    looks = await twice(lambda: check(client, purse, *_asked(card, given, night, lines)), SILENT)
    found = likeliest(looks["line"].probabilities)
    if found and found.line in lines and found.likelihood >= SHOWN_FROM[ENGLISH]:
        return found.line
    if not _stands(card.words, given.author.get(card.line, "")):
        note(f"no line is found under it, and its quote does not stand in line {card.line}")
        return None
    if card.line not in lines:
        note(f"no line is found under it, and line {card.line} is too long for its place")
        return None
    return card.line


def _with_room(night):
    """{number: line in English} of the part's lines that have room on a card in every language that can be chosen."""
    ready = [night.lines(language) for language in night.ready()]
    english = night.lines(ENGLISH)
    return {
        number: english[number]
        for number in range(night.first, night.last + 1)
        if all(number in lines and len(lines[number]) <= LONGEST["line"] for lines in ready)
    }


def _asked(card, given, night, lines):
    """(what the checking model is given, what it is asked): the same as for an answer, but that nobody has asked. A part has fewer lines than one
    request can hold."""
    question, points = card.question[ENGLISH], " ".join(point[ENGLISH] for point in card.points)
    told = Told(question, [], given.state, {}, LANGUAGES[ENGLISH].name, ENGLISH, night.who, lines)
    [asked] = told.rests_on(points)
    return asked


def _stands(quote, line):
    """Whether these words stand in the line letter for letter, each word whole."""
    words = quote.strip(MARKS)
    return bool(words) and re.search(rf"(?<![{LETTERS}]){re.escape(words)}(?![{LETTERS}])", line) is not None
