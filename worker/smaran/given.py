"""What the models are given for the making of a night's cards: the part's lines, and who is who. No function here takes a person, what they asked, or
a store: the cards are the same for everybody.
"""

from dataclasses import dataclass

from book.books import FIRST
from book.cards import LONGEST
from book.languages import LANGUAGES
from worker.of_a_book import as_told, of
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


def with_room(night):
    """{number: line in English} of the part's lines that have room on a card in every language that can be chosen."""
    ready = [night.lines(language) for language in night.ready()]
    english = night.lines(ENGLISH)
    return {
        number: english[number]
        for number in range(night.first, night.last + 1)
        if all(number in lines and len(lines[number]) <= LONGEST["line"] for lines in ready)
    }


def for_the_part(night, languages=(ENGLISH,)):
    """`night`: the one whose cards are made. Nothing of a night before it or after it is given."""
    lines, author = ({n: night.lines(code)[n] for n in range(night.first, night.last + 1)} for code in (ENGLISH, night.book.original))
    text = CARDS.format(
        **NIGHT | {"end": of(night.book).rests_on.format(lines="\n".join(f"{n}\t{words}" for n, words in with_room(night).items()))},
        who=night.who,
        people=of(night.book).on_cards,
        original=LANGUAGES[night.book.original].name,
        languages=", ".join(f"{code} ({LANGUAGES[code].name})" for code in languages),
        lines=as_told(night.book, lines, lambda n, english: f"{n:03d}\t{english}\t{author[n]}"),
    )
    state = STATE.format(who=night.who, lines=as_told(night.book, lines))
    return Given([{"role": "user", "content": text.strip()}], state, NIGHT["count"], tuple(languages), author, night.book)
