"""The names of the book that somebody has not met yet: those that stand only in a night after hers. They are given to no model that hears, writes or checks for
her, and an answer in which one of them stands all the same is not said to her: the models remember this book from elsewhere.
"""

from functools import lru_cache

from book.names import load_names, spelling_pattern
from book.night import NIGHTS


def not_met(night, line):
    """The names that no night has as far as the one in which this line stands. `night`: the book, as `book/reading.py` has it."""
    return _after(night, night.of(line).number)


@lru_cache(maxsize=16)
def _after(night, number):
    """Also of a night that is not here: its names stand in the names file from the day its text is made."""
    met = {name for one in range(1, number + 1) for name in _names_in(night, one)}
    later = {name for one in NIGHTS if one > number for name in _names_in(night, one)}
    return tuple(name for name in load_names() if name in later - met)


def _names_in(night, number):
    here = night.numbered(number)
    one = here or night.in_the_making(number)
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
    """Whether it names a person whom somebody at this line has not met, whoever brought the name."""
    return any(name.kind == "person" and spelling_pattern(name, language).search(text) for name in not_met(night, line))
