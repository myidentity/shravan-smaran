"""One open connection, and whose it is."""

import asyncio
import json


CLUB, OWN, EVENING = "club", "own", "evening"  # the roads: `/c/<link>`, `/` and `/club`


class Page:
    """What waits to be sent to it stands in `out`; None there closes it. `address`: where it comes from, held in memory only."""

    def __init__(self, address=None):
        self.out = asyncio.Queue()
        self.address = address
        self.road = CLUB  # which address its hello came from
        self.at_the_shelf = None  # what it has under way there (server/shelf.py), whoever it is
        self.free()

    def free(self):
        """It is nobody's."""
        self.club = self.person = self.word = self.shows = None
        self.her = None  # on the road of the open evening: her own row, the one of `/`
        self.letters = None  # the night whose letters it shows
        self.letters_told = None  # what it was last told of them
        self.letters_since = None  # {night: the newest letter after it that she had seen when this page came, or last showed them}: what came later is new on it
        self.clubs_told = None  # the shelf of clubs as it was last told it (server/club_shelf.py)
        self.cards = None  # what it was last told of its cards; None: it has not asked for them

    def tell(self, t, **what):
        self.out.put_nowait(json.dumps({"t": t, **what}, ensure_ascii=False))


def make_theirs(page_of, page, person, word):
    """`page_of`: {person: their one page}. The older one is told, and is nobody's from now on."""
    older = page_of.get(person)
    if older is not None:
        if older.word == word:
            older.out.put_nowait(None)  # the same page, connected again before the old connection was seen to be dead
        else:
            older.tell("replaced")
        older.free()
    page.person, page.word = person, word
    page_of[person] = page
