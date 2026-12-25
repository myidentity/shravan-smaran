"""What the models are given for the making of cards. Two functions build it: one takes a person's night, one a discussion.
None takes both, and what they share takes neither: only lines of the book, and rows that are to stand at the end.
"""

from dataclasses import dataclass

from book.languages import LANGUAGES
from worker.smaran.texts import CARDS, NIGHT, TALK
from worker.told import STATE

ENGLISH = "en"  # every card is made in English too: the check and the store use it


@dataclass(frozen=True)
class Given:
    """Everything the models are given for one set of cards."""

    to_write: list  # the messages for the model that writes the cards
    state: str  # for the model that checks: who is who, and the same lines in English
    count: int  # how many cards
    languages: tuple  # codes, English first
    author: dict  # {number: line} in the author's Marathi: the lines a quote may be from


def for_a_night(notebook, languages, line, night):
    """One person's night: `notebook` holds what is theirs and nothing else, `line` is the furthest that was read to them,
    `languages` the codes of those it is written in."""
    said = [_one_line(text) for exchange in notebook.all_answered() for text in exchange]
    return _given(NIGHT, said, languages, line, night)


def for_a_discussion(talk, languages, night):
    """One discussion: `talk` is what `worker/handover.py` reads, `languages` the codes of those it is written in."""
    said = [f"{'Svaram' if one.person is None else 'A friend'}: {_one_line(one.english)}" for one in talk.said]
    return _given(TALK, said, languages, talk.line, night)


def _given(kind, said, languages, line, night):
    languages = (ENGLISH, *(code for code in LANGUAGES if code in languages and code != ENGLISH))
    numbers = range(night.first, line + 1)
    english, author = night.up_to(line, ENGLISH), night.lines("mr")
    text = CARDS.format(
        opening=kind["opening"],
        count=kind["count"],
        who=night.who,
        choose=kind["choose"],
        languages=", ".join(f"{code} ({LANGUAGES[code].name})" for code in languages),
        lines="\n".join(f"{n:03d}\t{english[n]}\t{author[n]}" for n in numbers),
        end="\n".join([kind["end"], *said]),
    )
    state = STATE.format(who=night.who, lines="\n".join(english[n] for n in numbers))
    return Given([{"role": "user", "content": text}], state, kind["count"], languages, {n: author[n] for n in numbers})


def _one_line(text):
    return " ".join(text.split())
