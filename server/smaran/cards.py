"""The cards of one person: which come today, and what a press does to them. `MESSAGES.md`, "The cards"."""

from server.messages import BIGGEST_NUMBER
from server.moves import Refused

PLACES = ("door", "ended", "text")  # where nobody is in a call and no book is being read aloud
NONE = {"has": False, "today": False}


class Cards:
    def __init__(self, store, night, clock):
        self.store, self.night, self.clock = store, night, clock

    def summary(self, person):
        """For `state` and `reader`: whether they have cards at all, and whether one of them comes today."""
        return NONE

    def shown(self, person):
        """What their page is told: see `MESSAGES.md`."""
        return {"finished": False, "next": None, "aloud": True, "cards": []}

    # The presses. Each looks at the card as it stands now, so one that is sent twice counts once.

    def cards(self, person):
        """The wish to see them, which changes nothing."""
        self._must_be_free(person)

    # What they need

    def _must_be_free(self, person):
        if self.store.person(person).place not in PLACES:
            raise Refused("not from here")

    def _held(self, person, number):
        """Their own card of this number. The card of somebody else is as if it were not there."""
        if type(number) is not int or not 0 <= number < BIGGEST_NUMBER:
            raise Refused("no number of a card")
        self._must_be_free(person)
        held = self.store.one("SELECT * FROM my_cards WHERE number = ? AND person = ?", number, person)
        if held is None:
            raise Refused("no card of theirs")
        return held
