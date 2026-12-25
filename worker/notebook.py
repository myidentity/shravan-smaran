"""One person's presses, questions and answers in the store. No other code reads or writes the table `questions`."""

import time
from dataclasses import dataclass

from server.db import new_number
from server.settings import own_room
from worker.spending import Whose


@dataclass(frozen=True)
class Ask:
    """One press on "Ask a question": who pressed, where in the book, in which pause."""

    number: int
    person: int
    stop: int
    line: int  # as it was at the press; everything about this question goes by it
    language: str
    way: str = "ear"
    typed: int | None = None  # the page's own number of a question in writing

    @property
    def in_writing(self):
        """Whether the answer is read, and said aloud on a press only."""
        return self.way == "eye" or self.typed is not None


@dataclass(frozen=True)
class Answered:
    """The answer to one question as it stands in the store. The last two only an answer in writing has."""

    kind: str
    text: str
    rests_on: int | None = None
    sound: str | None = None


def answer_at(db, word):
    """(whose it is, the answer, its language) of the answer whose sound has the address `/said/<word>`, or None."""
    sql = """SELECT questions.person, answer, language FROM questions JOIN asks ON asks.id = questions.ask WHERE sound = ?"""
    row = db.execute(sql, (word,)).fetchone()
    return tuple(row) if row else None


HEARD_EVERY = 3.0  # seconds: the moment at which words were heard is written no oftener


HEARD_EVERY = 3.0  # seconds: the moment at which words were heard is written no oftener


class Notebook:
    """What the store holds of ONE person. Whatever belongs to somebody else is as if it were not there."""

    def __init__(self, db, person):
        self._db, self._person = db, person
        self._heard_at = None

    def link(self):
        """The link of the person's club, after which their room is named."""
        sql = "SELECT link FROM clubs JOIN people ON people.club = clubs.id WHERE people.id = ?"
        row = self._db.execute(sql, (self._person,)).fetchone()
        return row["link"] if row else None

    def whose(self):
        """For whom their questions are paid, as it is at this moment: the address is the one their newest page came from."""
        row = self._db.execute("SELECT mark FROM seen WHERE person = ?", (self._person,)).fetchone()
        return Whose(own_room(self.link(), self._person), row["mark"] if row else None)

    def reads_alone(self):
        sql = "SELECT alone FROM clubs JOIN people ON people.club = clubs.id WHERE people.id = ?"
        row = self._db.execute(sql, (self._person,)).fetchone()
        return bool(row and row["alone"])

    def ask(self, number):
        sql = "SELECT number, person, stop, line, language, way, typed FROM asks WHERE number = ? AND person = ?"
        row = self._db.execute(sql, (number, self._person)).fetchone()
        return Ask(*row) if row else None

    def heard(self):
        """Words of theirs were heard: a sign of life for the server, which learns only the moment."""
        moment = time.time()
        if self._heard_at is None or moment - self._heard_at >= HEARD_EVERY:
            sql = """INSERT INTO seen (person, at, heard_at) VALUES (?, ?, ?)
                     ON CONFLICT (person) DO UPDATE SET heard_at = excluded.heard_at"""
            self._db.execute(sql, (self._person, moment, moment))
            self._heard_at = moment

    def write_question(self, ask, heard):
        """Write a question down as it was heard; gives back its number."""
        number = new_number()
        sql = "INSERT INTO questions (number, ask, person, heard, heard_at) SELECT ?, id, ?, ?, ? FROM asks WHERE number = ?"
        self._db.execute(sql, (number, self._person, heard, time.time(), ask.number))
        return number

    def question_of(self, ask):
        """(its number, its words) of the question that this press has brought, or None. For a press in writing, which brings one only."""
        sql = "SELECT questions.number, heard FROM questions JOIN asks ON asks.id = questions.ask WHERE asks.number = ? AND questions.person = ?"
        row = self._db.execute(sql, (ask.number, self._person)).fetchone()
        return tuple(row) if row else None

    def write_answer(self, question, kind, answer, rests_on=None, sound=None):
        """Write the answer down. A question has one answer: False if it has one already."""
        sql = """UPDATE questions SET kind = ?, answer = ?, answered_at = ?, rests_on = ?, sound = ?
                 WHERE number = ? AND person = ? AND kind IS NULL"""
        return self._db.execute(sql, (kind, answer, time.time(), rests_on, sound, question, self._person)).rowcount == 1

    def answered(self, question):
        """The Answered of a question, or None while it has no answer."""
        sql = "SELECT kind, answer, rests_on, sound FROM questions WHERE number = ? AND person = ? AND kind IS NOT NULL"
        row = self._db.execute(sql, (question, self._person)).fetchone()
        return Answered(*row) if row else None

    def answer(self, question):
        """(kind, answer) of an answered question, else None."""
        sql = "SELECT kind, answer FROM questions WHERE number = ? AND person = ? AND kind IS NOT NULL"
        row = self._db.execute(sql, (question, self._person)).fetchone()
        return tuple(row) if row else None

    def all_answered(self):
        """[(question, answer)] of all they asked that got an answer, in order, whatever the pause."""
        sql = "SELECT heard, answer FROM questions WHERE person = ? AND kind = 'answer' ORDER BY id"
        return [tuple(row) for row in self._db.execute(sql, (self._person,))]

    def exchanges(self, ask):
        """[(question, answer, the number of the book's line under it or None)] of the pause that this press belongs to, and of no
        other. An empty answer means: the line was the whole of it."""
        sql = """SELECT heard, answer, rests_on FROM questions JOIN asks ON asks.id = questions.ask
                 WHERE questions.person = ? AND asks.person = ? AND asks.stop = ? AND kind IS NOT NULL
                 ORDER BY questions.id"""
        return [tuple(row) for row in self._db.execute(sql, (self._person, self._person, ask.stop))]
