"""The names of the book that somebody has not met yet: those that stand only in a night after hers. They are given to no model that hears, writes or checks for
her, and an answer in which one of them stands all the same is not said to her: the models remember this book from elsewhere. Whoever lives in another book is a stranger in hers too.
"""

from functools import lru_cache

from book.names import spelling_pattern


def not_met(night, line):
    """The names that no night of this line's book has as far as the one in which the line stands. `night`: the book, as `book/reading.py` has it."""
    return _after(night.book_at(line), night.of(line).number)


@lru_cache(maxsize=16)
def _after(book, number):
    """Also of a night that is not here: its names stand in the names file from the day its text is made."""
    met = {name for one in range(1, number + 1) for name in _names_in(book, one)}
    later = {name for one in book.book.nights if one > number for name in _names_in(book, one)}
    return tuple(name for name in book.all_names() if name in later - met)


def _names_in(book, number):
    here = book.numbered(number)
    one = here or book.in_the_making(number)
    return [*one.names(whole=True), *(here.people if here else ())]


def named_too_early(night, line, text, language, said=""):
    """A name in this text that somebody at this line has not met, as it stands there, or None. `said`: what they have said and were told already, in whichever
    language and letters: a name that they brought themselves tells them nothing new."""
    for name in not_met(night, line):
        found = spelling_pattern(name, language).search(text)
        if found and not any(spelling_pattern(name, code).search(said) for code in name.spelled):
            return found[0]
    return None


def names_a_stranger(night, line, text, language):
    """Whether it names a person whom somebody at this line has not met, whoever brought the name: of a later night, or of another book."""
    others = (book for book in night.books if book is not night.book_at(line))
    return any(name.kind == "person" and spelling_pattern(name, language).search(text) for name in not_met(night, line)) or any(
        book.names_somebody(text, language, book.nights[-1].last) for book in others
    )
