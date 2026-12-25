"""The cards of one person: which there are, when each comes back, and what a press does to them."""

from server.moves import Refused


class Cards:
    def __init__(self, store, night, clock):
        self.store, self.night, self.clock = store, night, clock

    def summary(self, person):
        """For the state: whether they hold a card, and how it stands with those of their night (`MESSAGES.md`)."""
        held = self.store.db.execute("SELECT 1 FROM held_cards WHERE person = ? LIMIT 1", (person,)).fetchone()
        night = self.store.db.execute("SELECT state FROM card_sets WHERE person = ?", (person,)).fetchone()
        return {"has": held is not None, "night": night and night["state"]}

    def shown(self, person):
        """All their cards, as `MESSAGES.md` says."""
        return []

    def got_it(self, person, card):
        raise Refused("no cards yet")

    def remembered(self, person, card):
        raise Refused("no cards yet")

    def forgot(self, person, card):
        raise Refused("no cards yet")

    def read_card(self, person, card, side):
        raise Refused("no cards yet")
