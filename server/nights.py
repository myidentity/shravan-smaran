"""How far somebody is in each night of the book, by their furthest line alone: `MESSAGES.md`, "The nights"."""

NOT_BEGUN, INSIDE, FINISHED = "not_begun", "inside", "finished"


def stage(night, furthest):
    return FINISHED if furthest >= night.last else NOT_BEGUN if furthest < night.first else INSIDE


def may_open(book, furthest):
    """The nights that somebody who has come so far may open: each after the first when the one before it is finished."""
    nights = book.nights
    return [night for k, night in enumerate(nights) if k == 0 or stage(nights[k - 1], furthest) == FINISHED]


def place_in(book, night, her):
    """Where "And then?" goes on in a night: her place in the one she has open; in another one, inside it, her furthest line; else its first."""
    if book.of(her.line) is night:
        return her.line
    return her.furthest if stage(night, her.furthest) == INSIDE else night.first


def told(book, her):
    """`reader.nights`: a row for each night that she may open. Of any other one nothing is said, not even that it is here."""
    return [_row(night, stage(night, her.furthest), place_in(book, night, her), her.language) for night in may_open(book, her.furthest)]


def _row(night, now, line, language):
    return {
        "number": night.number,
        "stage": now,
        "first": night.first,
        "line": line,
        "minutes": night.minutes(language),
        "left": night.minutes(language, line) if now == INSIDE else None,
        "called": night.called.get(language),
    }
