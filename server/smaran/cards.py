"""The cards of one person: which there are, when each comes back, and what a press does to them."""

import secrets

from server.messages import BIGGEST_NUMBER
from server.moves import Refused
from server.smaran.days import FIRST, FORGOTTEN, morning_in, next_days
from server.smaran.sound import file_of

PLACES = ("door", "ended")  # where nobody is in a call
SIDES = ("question", "idea")

# A card in the reader's language. One that was made before they chose it is whole in English.
SHOWN = """
SELECT held_cards.number, held_cards.due_at, cards.id AS card, cards.line, card_sets.person AS night_of, card_texts.*
FROM held_cards
JOIN cards ON cards.id = held_cards.card
JOIN card_sets ON card_sets.id = cards.card_set
JOIN card_texts ON card_texts.card = cards.id AND card_texts.language = CASE
  WHEN EXISTS (SELECT 1 FROM card_texts AS own WHERE own.card = cards.id AND own.language = :language) THEN :language ELSE 'en' END
WHERE held_cards.person = :person
ORDER BY held_cards.id
"""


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
        now = self.clock()
        return [self._shown(row, now) for row in self._texts_of(person)]

    # The presses. Each looks at the card as it stands now, so one that is sent twice counts once.

    def cards(self, person):
        """The wish to see them, which changes nothing."""
        self._must_be_free(person)

    def got_it(self, person, card):
        with self.store.change():
            held = self._held(person, card)
            if held["due_at"] is not None:
                raise Refused("not a new card")
            self._send_away(held, FIRST)

    def remembered(self, person, card):
        with self.store.change():
            held = self._due(person, card)
            self._send_away(held, next_days(held["days"]))

    def forgot(self, person, card):
        with self.store.change():
            self._keep(self._due(person, card), 0, self.clock() + FORGOTTEN)

    def read_card(self, person, card, side):
        """The voice of this side is wanted, unless it is there already or on its way."""
        if side not in SIDES:
            raise Refused("a card has two sides")
        with self.store.change():
            held = self._held(person, card)
            language = next(row["language"] for row in self._texts_of(person) if row["number"] == held["number"])
            self.store.db.execute(
                "INSERT INTO card_sounds (card, side, language, word) VALUES (?, ?, ?, ?)"
                " ON CONFLICT (card, side, language) DO UPDATE SET state = 'wanted' WHERE state = 'failed'",
                (held["card"], side, language, secrets.token_urlsafe(32)),
            )

    def sound(self, word):
        """The file of a voice that is made, or None."""
        db = self.store.db
        made = db.execute("SELECT word FROM card_sounds WHERE word = ? AND state = 'made'", (word,)).fetchone()
        path = made and file_of(db, made["word"])
        return path if path and path.exists() else None

    # What they need

    def _texts_of(self, person):
        language = self.store.person(person).language
        return self.store.db.execute(SHOWN, {"person": person, "language": language}).fetchall()

    def _shown(self, row, now):
        state = "new" if row["due_at"] is None else "due" if row["due_at"] <= now else "waiting"
        return {
            "number": row["number"],
            "state": state,
            "in_ms": round((row["due_at"] - now) * 1000) if state == "waiting" else 0,
            "from": "discussion" if row["night_of"] is None else "night",
            "line": row["line"],
            "quote": self.night.up_to(row["line"], row["language"])[row["line"]],
            "question": row["question"],
            "title": row["title"],
            "points": row["points"].split("\n"),
            "sounds": self._sounds(row["card"], row["language"]),
        }

    def _sounds(self, card, language):
        sql = "SELECT side, word, state FROM card_sounds WHERE card = ? AND language = ?"
        there = {
            row["side"]: f"/card-sound/{row['word']}.m4a" if row["state"] == "made" else row["state"]
            for row in self.store.db.execute(sql, (card, language))
        }
        return {side: there.get(side) for side in SIDES}

    def _must_be_free(self, person):
        if self.store.person(person).place not in PLACES:
            raise Refused("not from here")

    def _held(self, person, number):
        """Their own copy of this number. The card of somebody else is as if it were not there."""
        if type(number) is not int or not 0 <= number < BIGGEST_NUMBER:
            raise Refused("no number of a card")
        self._must_be_free(person)
        held = self.store.db.execute("SELECT * FROM held_cards WHERE number = ? AND person = ?", (number, person)).fetchone()
        if held is None:
            raise Refused("no card of theirs")
        return held

    def _due(self, person, number):
        held = self._held(person, number)
        if held["due_at"] is None or held["due_at"] > self.clock():
            raise Refused("this card has not come back")
        return held

    def _send_away(self, held, days):
        self._keep(held, days, morning_in(days, self.clock()))

    def _keep(self, held, days, due_at):
        self.store.db.execute("UPDATE held_cards SET days = ?, due_at = ? WHERE id = ?", (days, due_at, held["id"]))


def without_time(cards):
    """The cards without what the clock alone changes, which a page counts for itself. Whoever has not pressed is told them anew
    only when this has changed: else a card that waits would be a sign of everything that the worker writes about others."""
    return [{name: what for name, what in card.items() if name not in ("state", "in_ms")} for card in cards]
