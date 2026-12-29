"""Somebody's place in each book: `MESSAGES.md`, "The books". Nothing else reads or writes the table `places` or the column `people.book`, but for `store.free_name`, which clears both.

`people` holds her place in the first book, also while another is open, and a club goes by it. Every other book has a row of its own in `places`. **A place is written by its line** (`write`): the line
says its book, so what is read in one can never be written over her place in another. What serves `/` takes her from `her`, everything of a club from `Store.person`.
"""

from server.nights import stage_of_the_book
from server.store import Row

FIRST = 1  # the number of the first book, whose places stand in `people`


def line_in(db, person, number):
    """Their line in the book of this number, or None where they have no place in it. For the worker, which has the store's file and no `Store`."""
    first, other = ("SELECT line FROM people WHERE id = ?", (person,)), ("SELECT line FROM places WHERE person = ? AND book = ?", (person, number))
    row = db.execute(*(first if number == FIRST else other)).fetchone()
    return row[0] if row else None


class Places:
    """`books`: the `book.reading.Night` that everybody holds, which knows of the others."""

    def __init__(self, store, books):
        self._store, self._books = store, books

    # Reading

    def books_of(self, row):
        """The books as she finds them in the language that she reads (`book.reading.Night.for_reader`)."""
        return self._books.for_reader(row.language)

    def her(self, person):
        """Her row, with `line`, `furthest` and `in_book` of the book that she has open at `/`. One that is not here any more, or not in her language, is not open: then it is the first."""
        row = self._store.person(person)
        books = self.books_of(row)
        there = books.book_numbered(row.book) or books
        return row if books is self._books and there is books and row.book == FIRST else self._in(row, there)

    def in_each(self, person):
        """[(book, her row with her place in it)] of every book that is here for her, whichever she has open."""
        row = self._store.person(person)
        return [(one, self._in(row, one)) for one in self.books_of(row).books]

    def _in(self, row, there):
        """Who has never begun a book stands at its first line, with nothing of it reached. Whoever has read on into a night that is not here in the language she has chosen since stands at the
        end of the last one that is; how far she has come stays as it is, and so does her line until she moves."""
        number, place = there.book.number, {}
        if number != FIRST:
            place = self._store.one("SELECT line, furthest, in_book FROM places WHERE person = ? AND book = ?", row.id, number)
            place = place or {"line": there.first, "furthest": there.first - 1, "in_book": 0}
        found = {**row, "book": number, **place}
        reads_all = self.books_of(row) is self._books
        return Row(found if reads_all else {**found, "line": min(found["line"], there.nights[-1].last)})

    def stages(self, person):
        """`reader.books`: how far she is in each, in one word."""
        return [{"id": one.book.key, "stage": stage_of_the_book(one, row.furthest)} for one, row in self.in_each(person)]

    # Writing, inside a change that somebody else has begun

    def write(self, person, line, furthest=None, in_book=None):
        """Her place, in the book of this line. `furthest`: how far she has come with it; that never goes back, whatever is given here. `in_book`: whether she is in the middle of that book. What is
        left out stays as it is."""
        there = self._books.book_at(line)
        if there.book.number == FIRST:
            sql = "UPDATE people SET line = ?, furthest = max(furthest, coalesce(?, furthest)), in_book = coalesce(?, in_book) WHERE id = ?"
            self._store.write(sql, line, furthest, in_book, person)
            return
        self._store.write(
            "INSERT INTO places (person, book, line, furthest, in_book) VALUES (?, ?, ?, ?, ?) ON CONFLICT (person, book) DO UPDATE SET"
            " line = excluded.line, furthest = max(furthest, excluded.furthest), in_book = coalesce(?, in_book)",
            person, there.book.number, line, there.first - 1 if furthest is None else furthest, bool(in_book), in_book,
        )  # fmt: skip

    def open(self, person, there):
        """This book is the one she has open from now on; nothing of it begins. What was asked until now was about another one, so its pause is over."""
        self._store.write("UPDATE people SET stop = stop + (book <> ?), book = ? WHERE id = ?", there.book.number, there.book.number, person)
