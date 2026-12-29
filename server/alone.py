"""What somebody who reads alone can do: `MESSAGES.md`, "Somebody who reads alone". No web here, as in `moves.py`: each move is one
change of the store, made whole or not at all, and one that is not allowed from the place where she is raises `Refused`.

Two numbers go with her. `line` is her place, where the book goes on. `furthest` never goes back, and it alone decides what a
question may be told. The night she has open is the one in which `line` stands, and only `go_on` and `restart` lead into another (`nights.py`).
Each book has both numbers for itself (`places.py`): whatever is moved here is moved in the book of its line.
"""

from server.messages import is_count
from server.moves import Refused
from server.nights import FINISHED, may_open, place_in, stage
from server.places import FIRST, Places

GOES_ON = {"ear": "reading", "eye": "text"}  # where the book is hers, by the way she reads
BACK = {"ear": "paused", "eye": "text"}  # where she is when she asks aloud no more
WITH_THE_BOOK = ("reading", "paused", "text", "asking", "ended")  # anywhere but at the door
MOST_IN_VIEW = 60  # lines; no screen holds more


class NotNow(Refused):
    """Something is used up. `why`: which of the words of `MESSAGES.md` the page is told; `which`: of what it is said, where it may be of more than one thing."""

    def __init__(self, why, which=None):
        super().__init__(why)
        self.why, self.which = why, which


class AloneMoves:
    def __init__(self, store, night, clock):
        self.store, self.night, self.clock, self.places = store, night, clock, Places(store, night)
        self.ready = night.ready()

    # Who she is

    def her(self, person):
        """Her row, with her place in the book that she has open."""
        return self.places.her(person)

    def begin(self, code, way, page, day, mark, book=None):
        """Her first press on a way in makes her a person, with a book of her own. Gives her number, and the secret her browser keeps. `book`: the one that she begins with; the first where none is named."""
        self._must_be_ready(code)
        _must_be_a_way(way)
        books = self.night.for_reader(code)
        there = books if book is None else _that_is_here(books, book)
        with self.store.change():
            person = self.store.add_reader(code, way, GOES_ON[way], self.night.first, page, self.clock())
            if there is not books:  # then she has not begun the first
                self.store.set_in_book(person, False)
                self.places.open(person, there)
                self.places.write(person, there.first, in_book=True)
            self.store.set_seen(person, self.clock())
            self.store.set_mark(person, mark)
            self.store.add_new_person(day, mark)
            return person, self.store.add_browser(person)

    def arrive(self, person, page, fresh, mark, from_club=False):
        """A page of hers has connected. Every new one begins at the first screen, and so does whoever comes from her club. `from_club`: a press there has led here, and a club's book is the first."""
        with self.store.change():
            if from_club:
                self.places.open(person, self.night)
            if self.store.home_of(person) is None:
                self.store.make_home(person, self.clock())
            if not self.store.club(self.store.person(person).club).alone:
                self.store.set_own_road(person, True)
            self.store.set_seen(person, self.clock())
            self.store.set_mark(person, mark)
            self.store.set_page(person, page)
            if fresh:
                self.store.set_place(person, "door")

    def language(self, person, code):
        self._must_be_ready(code)
        with self.store.change():
            self._from(person, "door")
            self.store.set_language(person, code)

    # With the book

    def open_book(self, person, book):
        """Which one she has open. It begins nothing, and moves no line."""
        with self.store.change():
            self.places.open(person, _that_is_here(self.places.books_of(self._from(person, "door")), book))

    def go_on(self, person, way, line=None, night=None, book=None):
        """`night`: the number of another night than the one she has open. One that she has not begun begins with this press ("Begin"). `book`: another book than she has open, which is opened first."""
        _must_be_a_way(way)
        with self.store.change():
            found = self._from(person, "door", *WITH_THE_BOOK)
            self._keep_marked(found, line)
            self._open_another(person, book)
            if night is not None:
                self._open(self.her(person), self._that_she_may_open(self.her(person), night))
            self._begin_it(self.her(person))
            self._to_the_book(found, way)

    def _open_another(self, person, book):
        if book is not None:
            self.places.open(person, _that_is_here(self.places.books_of(self.store.person(person)), book))

    def _open(self, her, night):
        books = self.places.books_of(her)
        if night is not books.of(her.line):
            self.places.write(her.id, place_in(books, night, her), in_book=True)

    def _begin_it(self, her):
        """Her first press into a book that is not the first makes her row in it."""
        if her.book != FIRST and her.furthest < her.line and not her.in_book:
            self.places.write(her.id, her.line, in_book=True)

    def restart(self, person, way, night=None, book=None):
        """From the beginning, of the night she has open or of another: her place, and not what she has reached."""
        _must_be_a_way(way)
        with self.store.change():
            found = self._from(person, "door", *WITH_THE_BOOK)
            self._open_another(person, book)
            her = self.her(person)
            wanted = self.night.of(her.line) if night is None else self._that_she_may_open(her, night)
            self.places.write(person, wanted.first, in_book=True)
            self._to_the_book(found, way)

    def _that_she_may_open(self, her, number):
        """No press leads into a night of her book while the one before it is not finished, whoever sends it."""
        book = self.places.books_of(her).book_at(her.line)
        wanted = next((night for night in may_open(book, her.furthest) if night is book.numbered(number)), None)
        if wanted is None:
            raise Refused("no night that is open for her")
        return wanted

    def at(self, person, line):
        with self.store.change():
            if not self._keep_marked(self._from(person, "reading"), line):
                raise Refused("not a line she can be at")

    def view(self, person, first, last):
        """What is before her eyes, standing still or going by slowly, counts as read, unless more lines than her screen holds were left out
        before it: then she is looking ahead, and nothing moves."""
        with self.store.change():
            her = self._from(person, "text")
            self._must_be_a_view(her, first, last)
            if first - her.furthest - 1 <= last - first + 1:
                self._has_read(person, first, last)

    def read_far(self, person, first, last):
        with self.store.change():
            self._must_be_a_view(self._from(person, "text"), first, last)
            self._has_read(person, first, last)

    def pause(self, person, line=None):
        with self.store.change():
            found = self._from(person, "reading", "asking")
            self._keep_marked(found, line)
            self.store.set_place(person, BACK[found.way])

    def ended(self, person):
        with self.store.change():
            found = self._from(person, "reading")
            if found.line != self.night.of(found.line).last:
                raise Refused("the book is not at its last line")
            self.store.set_place(person, "ended")
            self.places.write(person, found.line, in_book=False)

    def has_finished(self, her):
        """She has come to the last line of the night she has open, and has not begun it anew since."""
        return stage(self.night.of(her.line), her.furthest) == FINISHED and not her.in_book

    def leave(self, person):
        with self.store.change():
            self._from(person, *WITH_THE_BOOK)
            self.store.set_place(person, "door")

    # Asking

    def ask(self, person, line=None):
        """Aloud."""
        with self.store.change():
            self._keep_marked(self._from(person, *WITH_THE_BOOK), line)
            self.store.set_place(person, "asking")
            self.store.add_ask(person, self.clock(), line=self.her(person).furthest)

    def typed_before(self, person, number):
        """The press that the page knows by this number of its own, or None if it is a new one."""
        self._from(person, "paused", "text", "ended", "asking")
        if not is_count(number):
            raise Refused("not a number of a page's")
        return self.store.typed_ask(person, number)

    def typed(self, person, number):
        """In writing. The same number again is the same press. Gives what the press is called outside of the store."""
        with self.store.change():
            known = self.typed_before(person, number)
            self._no_more_aloud(person)
            if known is None:
                self.store.add_ask(person, self.clock(), number, line=self.her(person).furthest)
            return self.store.typed_ask(person, number).number

    # What several moves need

    def _has_read(self, person, first, last):
        """By eye the end is no place of its own: whoever has the last line before her has finished."""
        self.places.write(person, first, last, in_book=False if last == self.night.of(last).last else None)

    def _from(self, person, *places):
        found = self.her(person)
        if found.place not in places:
            raise Refused("not from here")
        return found

    def _no_more_aloud(self, person):
        her = self.store.person(person)
        if her.place == "asking":
            self.store.set_place(person, BACK[her.way])

    def _to_the_book(self, before, way):
        """What was asked until now is another pause's: by ear that ends where the book stops, by eye it ends here."""
        if way == "eye" and before.place != "reading":
            self.store.end_pause(before.id)
        self.store.set_way(before.id, way)
        self.store.set_place(before.id, GOES_ON[way])

    def _keep_marked(self, her, line):
        """The line marked on her screen while the book is read to her: both numbers go along. Says whether it can be one: of the night she has open."""
        if her.place != "reading" or type(line) is not int or line < her.line or line not in self.night.of(her.line).starts(her.language):
            return False
        self.places.write(her.id, line, line)
        return True

    def _must_be_a_view(self, her, first, last):
        lines = self.night.of(her.line).starts(her.language)
        if not (type(first) is type(last) is int and first in lines and last in lines and 0 <= last - first < MOST_IN_VIEW):
            raise Refused("no screen shows this")

    def _must_be_ready(self, code):
        if code not in self.ready:
            raise Refused("not one of the languages")


def _that_is_here(books, book):
    """The book that a page calls so, of those that are here for her."""
    there = next((one for one in books.books if one.book.key == book), None)
    if there is None:
        raise Refused("no book that is here")
    return there


def _must_be_a_way(way):
    if not isinstance(way, str) or way not in GOES_ON:
        raise Refused("neither by ear nor by eye")
