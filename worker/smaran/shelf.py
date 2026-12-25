"""The cards in the store, as the worker's program reads and writes them. When a card comes back is the server's alone."""

from contextlib import contextmanager
from dataclasses import dataclass

from server.db import new_number

MOST_TRIES = 3  # of one set


@dataclass(frozen=True)
class Wanted:
    """A set of cards that is being made: from the night of `person`, or from `discussion`; the other is None."""

    number: int
    person: int | None
    discussion: int | None
    line: int  # no card uses a line after this one
    tries: int  # this one counted


class Shelf:
    def __init__(self, db):
        self._db = db

    def begin(self):
        """The worker has started: what did not work is wanted again, and so is what was being made when the last one ended."""
        self._db.execute(
            "UPDATE card_sets SET state = CASE WHEN tries < ? THEN 'wanted' ELSE 'failed' END WHERE state IN ('wanted', 'late')",
            (MOST_TRIES,),
        )

    def next_set(self):
        """The set that has been wanted for longest, or None. Its try is counted before anything is asked for it."""
        with self._change():
            row = self._db.execute(
                "SELECT id, person, discussion, line, tries + 1 FROM card_sets WHERE state = 'wanted' AND tries < ?"
                " ORDER BY wanted_at, id LIMIT 1",
                (MOST_TRIES,),
            ).fetchone()
            if row is None:
                return None
            wanted = Wanted(*row)
            self._db.execute("UPDATE card_sets SET tries = ? WHERE id = ?", (wanted.tries, wanted.number))
        return wanted

    def languages(self, people):
        """{person: the language they read in}."""
        sql = "SELECT language FROM people WHERE id = ?"
        return {person: self._db.execute(sql, (person,)).fetchone()["language"] for person in people}

    def put(self, wanted, cards, holders):
        """The cards, a copy for each holder, and what became of the set: all in one change. False, and nothing is written, if
        another program has taken the set in the meantime."""
        with self._change():
            if not self._ended(wanted, "made" if cards else "none"):
                return False
            for card in cards:
                self._put_card(wanted.number, card, holders)
        return True

    def not_made(self, wanted):
        self._ended(wanted, "late" if wanted.tries < MOST_TRIES else "failed")

    def _ended(self, wanted, state):
        sql = "UPDATE card_sets SET state = ? WHERE id = ? AND state = 'wanted' AND tries = ?"
        return self._db.execute(sql, (state, wanted.number, wanted.tries)).rowcount == 1

    def _put_card(self, card_set, card, holders):
        number = self._db.execute("INSERT INTO cards (card_set, line) VALUES (?, ?)", (card_set, card.line)).lastrowid
        for code in card.title:
            question, title, *points = card.texts(code)
            self._db.execute(
                "INSERT INTO card_texts (card, language, question, title, points) VALUES (?, ?, ?, ?, ?)",
                (number, code, question, title, "\n".join(points)),
            )
        for person in holders:
            self._db.execute("INSERT INTO held_cards (number, person, card) VALUES (?, ?, ?)", (new_number(), person, number))

    @contextmanager
    def _change(self):
        """Everything written inside is written together, or nothing of it."""
        self._db.execute("BEGIN IMMEDIATE")
        try:
            yield
            self._db.execute("COMMIT")
        except BaseException:
            if self._db.in_transaction:
                self._db.execute("ROLLBACK")
            raise
