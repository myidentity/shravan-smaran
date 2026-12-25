"""How a club reads, in one word. The store keeps it in two columns (`clubs.kind` has a CHECK of three words, and SQLite changes none without a new table):
nobody else reads those two."""

TOGETHER, APART, LETTERS, EVENING = WAYS = ("together", "apart", "letters", "evening")
STARTED_ON_THE_PAGE = (TOGETHER, APART, LETTERS)  # what `start_club` may ask for


def way_of(club):
    """`together`: the book reads to all of them in one room. `apart`: each reads when it suits, and they meet to talk. `letters`: each reads when it
    suits, and they write to each other; no day, no hour, no room. `evening`: one visitor at the banyan tree with three whom the app plays."""
    if club.writes:
        if club.kind != APART:
            raise ValueError("only a club that reads apart writes")
        return LETTERS
    return club.kind


def in_the_store(way):
    """(`kind`, `writes`) for a club that is started this way."""
    return (APART, 1) if way == LETTERS else (way, 0)
