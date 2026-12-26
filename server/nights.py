"""How far somebody is in each night of a book, by their furthest line in it alone: `MESSAGES.md`, "The nights". `book`: the one that `her.line` is of, a `book.reading.Night`."""

NOT_BEGUN, INSIDE, FINISHED = "not_begun", "inside", "finished"


def stage(night, furthest):
    return FINISHED if furthest >= night.last else NOT_BEGUN if furthest < night.first else INSIDE


def stage_of_the_book(book, furthest):
    """The same of a whole book, all of its nights that are here."""
    return FINISHED if furthest >= book.nights[-1].last else NOT_BEGUN if furthest < book.nights[0].first else INSIDE


def may_open(book, furthest):
    """The nights that somebody who has come so far may open: each after the first when the one before it is finished."""
    nights = book.nights
    return [night for k, night in enumerate(nights) if k == 0 or stage(nights[k - 1], furthest) == FINISHED]


def place_in(book, night, her):
    """Where "And then?" goes on in a night: her place in the one she has open; in another one, inside it, her furthest line; else its first."""
    if book.of(her.line) is night:
        return her.line
    return her.furthest if stage(night, her.furthest) == INSIDE else night.first


def in_the_middle(book, night, her):
    """Whether the book can go on for her in this night: she is inside it, or hears it once more and has not come to its end again."""
    return stage(night, her.furthest) == INSIDE or bool(her.in_book and book.of(her.line) is night)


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


# In a club, which has no night of its own: it goes by who is there


def night_of_the_room(book, people):
    """The night that a club reads next: the first that somebody in its room has not finished; the newest where all of them have finished all."""
    return next((night for night in book.nights if any(stage(night, one.furthest) != FINISHED for one in people)), book.nights[-1])


def night_for(book, her, people):
    """The night in which the club is for her (`state.night`): that of the room while she is in it and not in the middle of the book, else that of her line. None at the door."""
    if her.place == "door":
        return None
    if her.place == "room" and not her.in_book:
        return night_of_the_room(book, [one for one in people if one.place == "room"])
    return book.of(her.line)


def told_in_a_club(book, night, her):
    """`state.night`. `waits`: she has finished this night, and one after it is here; the room is in it for somebody else's sake."""
    has_more = stage(night, her.furthest) == FINISHED and night is not book.nights[-1]
    return {"number": night.number, "called": night.called.get(her.language), "waits": her.place == "room" and not her.in_book and has_more}


def told_no_further(book, her):
    """The last line of which anything may be told to her, also of others: that of the newest night that she may open."""
    return may_open(book, her.furthest)[-1].last
