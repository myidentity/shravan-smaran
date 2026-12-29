"""In which languages somebody may be where. Whoever reads alone may choose each that is offered and in which everything is here (`book.reading.Night.ready`). In a club, on the shelf of clubs and at the
open evening a language that is offered beside those of `EVERYWHERE` has to be let in by an option of its own (`server/limits.py`, `PLACES`): there people of several languages meet, and more has to be ready.
"""

from book.languages import EVERYWHERE
from server.limits import CLUBS, EVENINGS, PLACES, TALKS, Limits
from server.ways import EVENING, LETTERS, way_of


class Offered:
    def __init__(self, night, limits=Limits()):
        self.alone = night.ready()
        self._there = {place: [code for code in self.alone if code in limits.offered_in(place)] for place in PLACES}

    def in_(self, place):
        return self._there[place]

    def this_way(self, way):
        """In a club that reads this way (`server/ways.py`)."""
        return self._there[CLUBS if way == LETTERS else EVENINGS if way == EVENING else TALKS]

    def at(self, club):
        return self.this_way(way_of(club))

    def at_the_shelf_of_clubs(self):
        """On the page where a club is started or found, and from which an open evening begins."""
        return [code for code in self.alone if code in {*self._there[CLUBS], *self._there[EVENINGS]}]

    @staticmethod
    def spoken(language, there):
        """The language in which somebody is spoken to who reads this one: English where it is not offered in this place. None for who has none yet."""
        return language if language is None or language in there else EVERYWHERE[0]

    def told_to_a_page(self, there):
        """What stands in the page's first tag (`server/made.py`): the languages of this very page, and of the places to which a press may lead."""
        return {"languages": there, **self._there}
