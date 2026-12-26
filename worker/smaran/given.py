"""What the models are given for the making of a night's cards: the part's lines, and who is who. No function here takes a person, what they asked, or
a store: the cards are the same for everybody.
"""

from dataclasses import dataclass

from book.books import FIRST
from book.languages import LANGUAGES
from worker.of_a_book import of
from worker.smaran.texts import CARDS, NIGHT
from worker.told import STATE

ENGLISH = "en"  # cards are written and checked in English; what is proved is put into the other languages afterwards


@dataclass(frozen=True)
class Given:
    """Everything the models are given for one set of cards."""

    to_write: list  # the messages for the model that writes the cards
    state: str  # for the model that checks: who is who, and the same lines in English
    count: int  # how many cards
    languages: tuple  # codes, English first
    author: dict  # {number: line} in the author's own language: the lines a quote may be from
    book: object = FIRST  # the one they are of (`book/books.py`)


def for_the_part(night, languages=(ENGLISH,)):
    """`night`: the one whose cards are made. Nothing of a night before it or after it is given."""
    numbers = range(night.first, night.last + 1)
    english, author = night.lines(ENGLISH), night.lines(night.book.original)
    text = CARDS.format(
        **NIGHT,
        who=night.who,
        people=of(night.book).on_cards,
        original=LANGUAGES[night.book.original].name,
        languages=", ".join(f"{code} ({LANGUAGES[code].name})" for code in languages),
        lines="\n".join(f"{n:03d}\t{english[n]}\t{author[n]}" for n in numbers),
    )
    state = STATE.format(who=night.who, lines="\n".join(english[n] for n in numbers))
    return Given([{"role": "user", "content": text.strip()}], state, NIGHT["count"], tuple(languages), {n: author[n] for n in numbers}, night.book)
