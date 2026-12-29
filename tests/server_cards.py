"""Somebody who has cards, for the tests: a store, a clock that is turned by whole days, and what the worker leaves of their questions."""

from datetime import datetime
from types import SimpleNamespace

from book.day import INDIA
from server.db import new_number
from server.smaran.cards import Cards
from server.smaran.days import in_days, today
from server.store import Store
from tests.made_night import FIRST, LAST, TWO_LAST
from tests.made_written import MadeWritten
from tests.server_club import Clock
from worker.smaran.own import Own

NIGHT = [1, 3, 4]  # the numbers of Night One's cards that are given (`made_cards.py`)
OF_TWO = [11, 12, 13]  # and of Night Two's


def moment(text):
    """A moment in India, like "2027-01-15T23:59"."""
    return datetime.fromisoformat(text).replace(tzinfo=INDIA).timestamp()


FRIDAY = moment("2027-01-15T20:30")
A_DAY_LONG = 24 * 60 * 60.0


class AskedAgain(MadeWritten):
    """Writes down which questions it is to ask again, and asks none."""

    def __init__(self):
        super().__init__()
        self.again = []  # (person, the numbers of the questions)

    def ask_again(self, person, questions, told):
        self.again.append((person, questions))
        self.told = told


class MadeCards:
    """People of one store with `Cards`. Somebody reads alone, or is in a club that they have to themselves; `alone` says which. `only_the_book`: as `Limits.only_the_book` gives it."""

    def __init__(self, folder, night, alone=True, only_the_book=()):
        self.only_the_book = only_the_book
        self.path, self.night, self.alone, self.clock, self.written = folder / "club.db", night, alone, Clock(FRIDAY), AskedAgain()
        self._open()
        self.her = self.somebody()

    def _open(self):
        self.store = Store(self.path)
        self.cards = Cards(self.store, self.night, self.clock, Own(self.store.db, self.night, self.only_the_book), self.written)

    def again(self):
        """The same file, opened by a server that has just been started."""
        self.store.close()
        self._open()

    def somebody(self, language="en"):
        """One more person, who has read nothing yet."""
        if self.alone:
            person = self.store.add_reader(language, "eye", "text", FIRST, "a-page", self.clock())
        else:
            if not self.store.clubs():
                self.store.make_club("Sunanda", "The well readers", None, FIRST, self.clock())
            person = self.store.add_person(self.store.clubs()[0].id, language, FIRST, "a-page", 1)
        self.store.set_seen(person, self.clock())
        return person

    def comes_to(self, line, person=None):
        """They come to a line, and the server looks as it does after every move."""
        person = person or self.her
        before = self.store.person(person)
        self.store.set_numbers(person, line, line)
        self.cards.reached(before, person)
        return person

    def finish(self, person=None):
        """They come to Night One's last line, and the server looks."""
        person = person or self.her
        self.store.set_numbers(person, LAST, LAST)
        self.cards.look(person)
        return person

    def finish_two(self, person=None):
        return self.comes_to(TWO_LAST, person)

    def days_pass(self, days):
        self.clock.now += days * A_DAY_LONG

    @property
    def today(self):
        return today(self.clock())

    def day(self, days):
        """The date so many days from today."""
        return in_days(self.today, days)

    def shown(self, person=None):
        return self.cards.shown(person or self.her)

    def numbers(self, person=None):
        """What the page is told of today's cards: their random numbers."""
        return [card["number"] for card in self.shown(person)["cards"]]

    def questions(self, person=None):
        return [card["question"] for card in self.shown(person)["cards"]]

    def row(self, number):
        return self.store.one("SELECT * FROM my_cards WHERE number = ?", number)

    def rows(self, person=None):
        return self.store.all("SELECT * FROM my_cards WHERE person = ? ORDER BY id", person or self.her)

    def ask(self, question, person=None, **about):
        """Something they have asked now, and were told."""
        return asked(self.store.db, person or self.her, question, self.clock(), **about)


def asked(db, person, question, now, *, answer="Under the mat.", kind="answer", line=5, way="eye", typed=None, language=None, stop=1, at=LAST):
    """One question in the store as the worker leaves it. `way` "ear": it was answered aloud, so nothing proved it. Gives its number."""
    ask, number = new_number(), new_number()
    language = language or db.execute("SELECT language FROM people WHERE id = ?", (person,)).fetchone()[0]
    db.execute(
        "INSERT INTO asks (number, person, stop, line, language, pressed_at, way, typed) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
        (ask, person, stop, at, language, now, way, typed),
    )
    db.execute(
        "INSERT INTO questions (number, ask, person, heard, heard_at, kind, answer, answered_at, rests_on)"
        " SELECT ?, id, person, ?, ?, ?, ?, ?, ? FROM asks WHERE number = ?",
        (number, question, now, kind, answer, now, line if way == "eye" or typed else None, ask),
    )
    return number


def again(db, question, **what):
    """What `worker/smaran/own.py` has written of this question."""
    for column, value in what.items():
        db.execute(f"UPDATE questions SET {column} = ? WHERE number = ?", (value, question))


def stored_question(db, number):
    return SimpleNamespace(**dict(db.execute("SELECT * FROM questions WHERE number = ?", (number,)).fetchone()))
