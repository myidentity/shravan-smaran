"""The books as the app reads them. Read by the server and the worker.

Everybody holds one `Night`: Night One of the first book, which is always here, and beside it whichever nights after it are here too, and whichever other books. What is asked of it
without a line is the first book's, and of that Night One's. The lines have one row of numbers for a whole book (`book/cut.py`), and each book begins at a number of its own
(`book/books.py`): **so a line says by itself in which book and in which night it stands, and whatever is asked with a line is answered by that book alone**, whoever asks. A card's number does the same.
"""

import re
from functools import cached_property
from pathlib import Path

from book.about import About
from book.books import BOOKS, FIRST, number_at
from book.cut import name_of
from book.hindi import finds
from book.languages import EVERYWHERE, LANGUAGES
from book.ledger import DATA
from book.names import LETTERS
from book.one_night import OneNight

SOUNDS = FIRST.kept_in(DATA, "sound", 1)
WORDS = Path(__file__).parent.parent / "page" / "words"  # the app's own words, one file a language
MOST_KEY_TERMS = 50


class Night(OneNight):
    """`folder`, `sounds`, `part`: where a book of the tests lies; left out, the real one's. `beside`: the other books that may be here, each a `Night` of its own; left out, the real
    ones beside the real first book, and none beside any other. `offered`: the languages that may be chosen; files of any other are not looked at."""

    def __init__(self, folder=None, sounds=None, part=None, words=WORDS, book=FIRST, beside=None, offered=EVERYWHERE):
        is_the_apps_own = folder is sounds is None and book is FIRST
        super().__init__(1, folder or book.folder, sounds or book.kept_in(DATA, "sound", 1), part or book.nights[1].read, words, book, offered)
        others = tuple(Night(book=one, offered=offered) for one in BOOKS.values() if one is not FIRST) if beside is None and is_the_apps_own else ()
        self.beside = others if beside is None else tuple(beside)
        self._whole, self._for = {}, {}

    # In which languages

    @cached_property
    def _ready(self):
        """One that is offered beside those of `EVERYWHERE` must have everything of Night One, or nobody can begin in it."""
        begins = self.in_the_making(1)
        return [code for code in super().ready() if code in EVERYWHERE or not begins.missing([code])]

    def ready(self):
        return self._ready

    def for_reader(self, language):
        """The books as whoever reads this language finds them. In the languages of `EVERYWHERE` that is all that is here, this very object. In one that is offered beside them it is what is
        whole in that one: a book or a night that lacks something in it is for this reader as if nobody had heard of it, and for all others as it was."""
        if language in EVERYWHERE or language not in self.ready():
            return self
        if language not in self._for:
            others = [one._in_this_alone(language, ()) for one in self.books[1:]]
            self._for[language] = self._in_this_alone(language, others)
        return self._for[language]

    def _in_this_alone(self, language, beside):
        return Night(self.folder, self.sounds, self.part, self.words, self.book, beside, (language,))

    # The other books

    @cached_property
    def books(self):
        """This one, and of the others those that can be read: everything of their first night is here, in each language of `whole_in`. One that lacks anything is not here, and then
        everything is as if nobody had heard of it."""
        return self, *(one for one in self.beside if not one.nights[0].missing(self.whole_in()))

    def book_at(self, line):
        """The book in which a line stands. The number before a book's first line is where somebody stands who has not begun it. A line of a book that is not here is no other's: it is
        answered as if nobody had heard of it, and never by the book that comes before it."""
        return self.book_numbered(number_at(line)) or self

    def book_numbered(self, number):
        """The book that the store and the messages call so, or None where it is not here."""
        return next((one for one in self.books if one.book.number == number and type(number) is int), None)

    # Its nights

    @cached_property
    def nights(self):
        """The nights that are here, the first one first. One that lacks anything in a language of `whole_in` is not here, and then everything is as if nobody had
        heard of it; nor is any that would come after it."""
        there = [self.in_the_making(1)]
        for number in list(self.book.nights)[1:]:
            one = self.in_the_making(number)
            if one.missing(self.whole_in()):
                break
            there.append(one)
        return tuple(there)

    def in_the_making(self, number):
        """One of the book's nights, whether everything of it is here or not: whoever makes its cards needs it before it can be here."""
        if number == 1:
            return OneNight(1, self.folder, self.sounds, self.part, self.words, self.book, self.offered)
        return OneNight(number, self.folder, self.sounds.with_name(name_of(number)), self.book.nights[number].read, self.words, self.book, self.offered)

    def numbered(self, number):
        """The night of this number, or None where it is not here."""
        return next((night for night in self.nights if night.number == number and type(number) is int), None)

    def of(self, line):
        """The night in which a line stands. Whoever stands before Night One's first line has not begun it, and what is told before the part that is read belongs to it."""
        nights = self.book_at(line).nights
        return next((night for night in reversed(nights) if line >= night.first), nights[0])

    def not_yet(self):
        return [code for code in LANGUAGES if code not in self.ready()]

    # Its lines

    def lines(self, language):
        """{number: line} of all nights of this book that are here."""
        if language not in self._whole:
            self._whole[language] = {number: line for night in self.nights for number, line in night.lines(language).items()}
        return self._whole[language]

    def up_to(self, line, language):
        """{number: line} from the first line of its book up to `line`, and none after it. A line that has no text in
        this language stands in English, and one that has none in English as it was written."""
        there = self.book_at(line)
        by_choice = [there.lines(code) for code in (language, "en", there.book.original)]
        return {n: next(lines[n] for lines in by_choice if n in lines) for n in range(there.book.line, line + 1)}

    def heard_up_to(self, line, language):
        """The same without what comes before the first line that the app reads: that stands in the book, and nobody has heard it here."""
        begins = self.book_at(line).first
        return {n: words for n, words in self.up_to(line, language).items() if n >= begins}

    def line(self, language, number):
        """The words of one line in this language, whichever book it is of; None where it has none there, or `number` is None."""
        return None if number is None else self.book_at(number).lines(language).get(number)

    # Its cards, by numbers that are those of the whole book too, and say the book as a line does

    def card(self, number):
        return next((card for night in self._with_card(number) if (card := night.card(number))), None)

    def card_sound(self, language, number, side):
        return next((path for night in self._with_card(number) if (path := night.card_sound(language, number, side))), None)

    def _with_card(self, number):
        there = self.book_numbered(number_at(number))
        return there.nights if there else ()

    # Who is who, and nobody whom she has not met

    def _begun(self, line):
        """The nights of which somebody at this line has heard at least one line."""
        return [night for night in self.book_at(line).nights if night.number == 1 or line >= night.first]

    def who_up_to(self, line):
        """Who is who in the lines up to this one, for the models."""
        return " ".join(night.who for night in self._begun(line))

    @cached_property
    def about(self):
        """What the models are given of the book as a book (`book/about.py`)."""
        return About(self.folder, self.words)

    def people_up_to(self, line):
        """Who lives in the story of this line, up to it."""
        there = {name.spelled["en"] for night in self._begun(line) for name in night.people}
        return [name for name in self.book_at(line).all_names() if name.spelled["en"] in there]

    def names_somebody(self, text, language, line=None):
        """Whether a text in this language names somebody of the story as far as this line; without one, of Night One. A name inside another word is nobody: "Ram" stands in "ramp"."""
        people = self.people if line is None else self.people_up_to(line)
        ends = r"(?![a-z])" if language == "en" else ""  # elsewhere an ending goes on in the same word
        return any(re.search(rf"(?<![{LETTERS}])(?:{finds(name, language).pattern}){ends}", text, re.IGNORECASE) for name in people)

    def key_terms(self, language, line=None):
        """The names that stand in the night of this line, spelled in this language: what the ear must listen for. Behind them the other people of the nights that somebody at
        this line has begun, never of a later one."""
        night = self.nights[0] if line is None else self.of(line)
        here, met = night.names(), [name for one in self._begun(night.first) for name in one.names(whole=True)]
        others = [name for name in night.all_names() if name not in here and name.kind == "person" and name in met]
        return [name.spelled[language] for name in [*here, *others]][:MOST_KEY_TERMS]
