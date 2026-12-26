"""What the app calls a part of a book, to whoever reads or hears it: a milestone. In code, files, messages and addresses it is a night, as in the first book; on a screen and in Svaram's mouth it
never is, for not every book has nights."""

import re

NIGHT_BY_NUMBER = re.compile(r"\bNight (?:One|Two|Three|Four|\d+)\b|\b(?:first|second|third) night\b|ರಾತ್ರಿ [1-6](?!\d|:| ?ಗಂಟೆ)|(?:ಮೊದಲ|ಎರಡನ|ಮೂರನ)[^ ]* ರಾತ್ರಿ", re.IGNORECASE)


def says_no_night(pieces):
    """The same pieces, all of them looked at."""
    named = [one for one in pieces if NIGHT_BY_NUMBER.search(one)]
    assert not named, f"a part of a book is called a night: {named}"
    return pieces
