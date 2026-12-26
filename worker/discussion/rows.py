"""The rows that the models write in a discussion: the same thing in several languages, each row with its language's code.

The model keeps to that form only now and then: a code is missing, two languages stand in one row, or the answer stands
there once more before the rows. So a piece is taken by its code where it has one, else by the script it is written in.
A row in the wrong script is as good as none.
"""

import re

from book.languages import LANGUAGES, has_own_letter
from worker.writer import can_be_spoken

NOT_TOLD, NOT_KNOWN, PRIVATE = "NOT_TOLD", "NOT_KNOWN", "PRIVATE"  # what the model writes in place of an answer
FIXED = re.compile(rf"\b({NOT_TOLD}|{NOT_KNOWN}|{PRIVATE})\b[.।]?")


def answer_in(written, languages):
    """{code: the answer}. A row that only says NOT_TOLD or NOT_KNOWN, or says PRIVATE anywhere, makes all of it just that word."""
    fixed = _fixed_word(written)
    return {code: fixed for code in languages} if fixed else _by_language(written, languages)


def _fixed_word(written):
    if re.search(rf"\b{PRIVATE}\b", written):
        return PRIVATE
    alone = re.compile(rf"\s*(?:\w\w\s*[\t:]\s*)*({NOT_TOLD}|{NOT_KNOWN})[.।]?\s*")
    return next((found[1] for found in map(alone.fullmatch, written.splitlines()) if found), None)


def _by_language(written, languages):
    """The first piece of each language: one with its code, else one that has none but is in its script."""
    named, nameless = _pieces(FIXED.sub("", written), languages)
    found = {}
    for code in languages:
        for piece in [*(text for name, text in named if name == code), *nameless]:
            if _is_in(piece, code, languages):
                found[code] = piece
                break
    return found


def _pieces(written, languages):
    """[(code, text)] of the pieces that have a code, and [text] of those that have none."""
    code = re.compile(rf"(?:^|(?<=\s))({'|'.join(languages)})\s*[\t:]\s*", re.IGNORECASE)
    named, nameless = [], []
    for line in written.splitlines():
        before, *rest = code.split(line)
        nameless += [piece.strip() for piece in before.split("\t")]
        for name, text in zip(rest[::2], rest[1::2]):
            first, *more = text.split("\t")
            named.append((name.lower(), first.strip()))
            nameless += [piece.strip() for piece in more]
    return named, [piece for piece in nameless if piece]


def _is_in(piece, code, languages):
    """Whether a piece can be a row of this language. An English one holds no word of another script."""
    others = [LANGUAGES[other] for other in languages if other != code and LANGUAGES[other].script != LANGUAGES[code].script]
    if code == "en" and any(other.script and has_own_letter(piece, other) for other in others):
        return False
    return can_be_spoken(piece, code)
