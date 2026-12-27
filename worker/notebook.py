"""One person's presses, questions and answers in the store. No other code reads or writes the table `questions`."""

import time
from dataclasses import dataclass

from book.books import A_BOOKS_LINES, number_at
from server.db import new_number
from server.places import line_in
from server.settings import club_room, own_room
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


@dataclass(frozen=True)
class ForACard:
    """A question that got an answer, and all that its card needs (`worker/smaran/own.py`)."""

    number: int
    question: str
    answer: str
    line: int | None  # of the book, under the answer
    language: str
    pressed_at: float
    aloud: bool  # it was answered aloud, so nothing has proved the answer
    again: str | None  # what came when it was asked once more, in writing
    again_text: str | None
    again_line: int | None
    card_word: str | None
    asked_at: int  # the furthest line of the asker then: it says of which book they asked


OF_THE_BOOK = f"asks.line / {A_BOOKS_LINES} + 1 = ?"  # the press was made in the book of this number: `book.books.number_at`
IN_WRITING = "(asks.way = 'eye' OR asks.typed IS NOT NULL)"  # as `Ask.in_writing`


def answer_at(db, word):
    """(whose it is, the answer, its language) of the answer whose sound has the address `/said/<word>`, or None."""
    sql = """SELECT questions.person, answer, language FROM questions JOIN asks ON asks.id = questions.ask WHERE sound = ?"""
    row = db.execute(sql, (word,)).fetchone()
    return tuple(row) if row else None


def card_at(db, word):
    """(whose it is, the number of its question) of the card that is read aloud at `/said/<word>/front` and `/back`, or None."""
    row = db.execute("SELECT person, number FROM questions WHERE card_word = ?", (word,)).fetchone()
    return tuple(row) if row else None


def forget_what_was_asked(db, person):
    """All that was asked under this name is deleted: somebody else may have it from now on. Called by the server's program, inside a change of its own, once
    the cards of it are gone; no word of it is read."""
    db.execute("DELETE FROM questions WHERE person = ?", (person,))


HEARD_EVERY = 3.0  # seconds: the moment at which words were heard is written no oftener


class Notebook:
    """What the store holds of ONE person. Whatever belongs to somebody else is as if it were not there."""

    def __init__(self, db, person):
        self._db, self._person = db, person
        self._heard_at = None

    def link(self):
        """The link after which their own room is named: of their club, or of the club of one that stands for their own book, where they have that open."""
        sql = "SELECT link FROM clubs JOIN people ON clubs.id = CASE WHEN own_road THEN home ELSE club END WHERE people.id = ?"
        row = self._db.execute(sql, (self._person,)).fetchone()
        return row["link"] if row else None

    def whose(self):
        """For whom their questions are paid, as it is at this moment: the address is the one their newest page came from."""
        row = self._db.execute("SELECT mark FROM seen WHERE person = ?", (self._person,)).fetchone()
        club = self._db.execute("SELECT link, alone FROM clubs JOIN people ON people.club = clubs.id WHERE people.id = ?", (self._person,)).fetchone()
        theirs = None if club["alone"] else club_room(club["link"])
        return Whose(own_room(self.link(), self._person), row["mark"] if row else None, theirs, own=self.reads_alone())

    def reads_alone(self):
        """Whether they have their own book open, at `/`: somebody who is in no club, or somebody of a club on that road."""
        sql = "SELECT alone OR own_road AS own FROM clubs JOIN people ON people.club = clubs.id WHERE people.id = ?"
        row = self._db.execute(sql, (self._person,)).fetchone()
        return bool(row and row["own"])

    def ask(self, number):
        sql = "SELECT number, person, stop, line, language, way, typed FROM asks WHERE number = ? AND person = ?"
        row = self._db.execute(sql, (number, self._person)).fetchone()
        return Ask(*row) if row else None

    def stands_at(self, ask):
        """Their line at this moment in the book of a press. It stands in an earlier night than the press's, which is their furthest, where they hear that one once more."""
        return line_in(self._db, self._person, number_at(ask.line)) or ask.line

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

    def exchanges(self, ask):
        """[(question, answer, the number of the book's line under it or None)] of the pause that this press belongs to, and of no
        other, nor of another book: whoever opens one ends the pause, and this looks once more. An empty answer means: the line was the whole of it."""
        sql = f"""SELECT heard, answer, rests_on FROM questions JOIN asks ON asks.id = questions.ask
                 WHERE questions.person = ? AND asks.person = ? AND asks.stop = ? AND {OF_THE_BOOK} AND kind IS NOT NULL
                 ORDER BY questions.id"""
        return [tuple(row) for row in self._db.execute(sql, (self._person, self._person, ask.stop, number_at(ask.line)))]

    # For the cards of what they asked

    def for_cards(self):
        """Every question of theirs that got an answer, or the book's line for one, in the order they were asked."""
        sql = f"""SELECT questions.number, heard, answer, rests_on, language, pressed_at, NOT {IN_WRITING}, again, again_text, again_line, card_word, asks.line
                  FROM questions JOIN asks ON asks.id = questions.ask
                  WHERE questions.person = ? AND kind IN ('answer', 'line') ORDER BY questions.id"""
        return [ForACard(*row) for row in self._db.execute(sql, (self._person,))]

    def name_card(self, question, word):
        """The word at which its card is read aloud. It keeps the first one."""
        sql = "UPDATE questions SET card_word = ? WHERE number = ? AND person = ? AND card_word IS NULL"
        self._db.execute(sql, (word, question, self._person))

    def asked_aloud(self, question):
        """(the Ask, the words) of a question that was answered aloud, or None."""
        sql = f"""SELECT asks.number, heard FROM questions JOIN asks ON asks.id = questions.ask
                  WHERE questions.number = ? AND questions.person = ? AND kind = 'answer' AND NOT {IN_WRITING}"""
        row = self._db.execute(sql, (question, self._person)).fetchone()
        return (self.ask(row["number"]), row["heard"]) if row else None

    def begin_again(self, question):
        """It is asked once more from now on. False if it was before: that happens once, whatever comes of it."""
        sql = "UPDATE questions SET again = 'begun' WHERE number = ? AND person = ? AND again IS NULL"
        return self._db.execute(sql, (question, self._person)).rowcount == 1

    def end_again(self, question, kind, text, line):
        """What came of it."""
        sql = """UPDATE questions SET again = ?, again_text = ?, again_line = ? WHERE number = ? AND person = ? AND again = 'begun'"""
        self._db.execute(sql, (kind, text, line, question, self._person))

    def proved_before(self, ask, question):
        """As `exchanges`, for a question that is asked once more: what stood before it in its pause, and of that only what was proved."""
        sql = f"""SELECT heard, CASE WHEN {IN_WRITING} THEN answer ELSE again_text END, CASE WHEN {IN_WRITING} THEN rests_on ELSE again_line END
                  FROM questions JOIN asks ON asks.id = questions.ask
                  WHERE questions.person = ? AND asks.stop = ? AND {OF_THE_BOOK} AND kind IN ('answer', 'line') AND ({IN_WRITING} OR again IN ('answer', 'line'))
                  AND questions.id < (SELECT id FROM questions WHERE number = ?) ORDER BY questions.id"""
        return [tuple(row) for row in self._db.execute(sql, (self._person, ask.stop, number_at(ask.line), question))]
