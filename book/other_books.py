"""What Svaram knows of the books on the shelf beside the one that is read: a paragraph of the sheet (`book/about.py`), made of the rows of `shelf.json`; the words by which a question or an
answer shows that it speaks of them; and how they are written in another language. Of the first book the sheet itself tells, and nothing here takes "Shyam's mother" for its name.
"""

import re
from functools import lru_cache

from book.languages import LANGUAGES
from book.names import JOINERS, load_names, spelling_pattern, stem
from book.shelf import load_shelf

ENGLISH, KANNADA = "en", "kn"
HAS = "This app has a shelf of {many} books. {readable} can be heard and read here. The others cannot be read here yet, and nobody can say when they can."
KNOWN = "Of the others it knows only what stands in these lines:"
A_ROW = "“{name}” by {writer}, in {tongue}: {says}"
SO_WRITTEN = "In {language} these are written so: {names}."
# Words by which a question asks for books, whichever they are: it does not name one. "Which bad books do we read?" is a question about the story, and "Can I hear Night Two here?" one about this book.
NO_NIGHT = r"(?:(?!night|milestone|ರಾತ್ರಿ|ಮೈಲ)[^.?!])"
ASKS_FOR_BOOKS = re.compile(
    r"(?i:\b(?:which|what|how many) (?:other |more )?books (?:do you|does (?:it|this)|are|can|have you|will|is)\b|\b(?:other|more) books\b|\b(?:another|a different|any other) book\b"
    rf"|\bcan (?:i|we) (?:read|hear|listen to) {NO_NIGHT}{{1,80}}\bhere\b|\bon (?:the|your|this) shelf\b|\bdo you have\b|\bhave you got\b)"
    rf"|(?:ಯಾವ|ಎಷ್ಟು|ಬೇರೆ|ಇತರ|ಇನ್ನೊಂದು|ಮತ್ತೊಂದು|ಇನ್ನೂ) ಪುಸ್ತಕ|ಕಪಾಟಿನಲ್ಲಿ|ನಿಮ್ಮ (?:ಹತ್ತಿರ|ಬಳಿ)|ಇಲ್ಲಿ {NO_NIGHT}{{0,60}}(?:ಓದಬಹುದ|ಕೇಳಬಹುದ)|(?:ಓದಬಹುದ|ಕೇಳಬಹುದ)[^.?!]{{0,20}} ಇಲ್ಲಿ"
)


@lru_cache
def _others():
    return load_shelf().books[1:]


def told(readable):
    """The paragraph. `readable`: the ids of the books that can be read here."""
    named = [f"“{book.name[ENGLISH]}”" for book in load_shelf().books if book.id in readable]
    can = f"Only {named[0]}" if len(named) == 1 else f"{', '.join(named[:-1])} and {named[-1]}"
    rows = [A_ROW.format(name=book.name[ENGLISH], writer=book.writer[ENGLISH], tongue=book.tongue[ENGLISH], says=book.says[ENGLISH]) for book in _others()]
    return "\n".join([HAS.format(many=len(rows) + 1, readable=can), KNOWN, *rows])


def written_in(language):
    """How the others are called in this language, one after the other."""
    names = (f"“{book.name[ENGLISH]}” is “{book.name[language]}” by {book.writer[language]}" for book in _others())
    return SO_WRITTEN.format(language=LANGUAGES[language].name, names="; ".join(names))


def names_one(text):
    """Whether one of them stands in this text by its name, in whichever way it is written."""
    return _names().search(JOINERS.sub("", text).replace("’", "'")) is not None


def asks_for_books(question):
    return ASKS_FOR_BOOKS.search(question) is not None or names_one(question)


@lru_cache
def _names():
    """Every name and other spelling of them. In Kannada an ending goes on in the same word; in English a name ends where a word does."""
    all_of_them = {one.replace("’", "'") for book in _others() for one in (*book.name.values(), *book.also)}
    english = "|".join(rf"\b{re.escape(one)}\b" for one in all_of_them if not _is_kannada(one))
    kannada = "|".join(re.escape(_kannada_stem(one)) for one in all_of_them if _is_kannada(one))
    return re.compile(f"(?i:{english})|{kannada}")


def _is_kannada(text):
    return any("\u0c80" <= letter <= "\u0cff" for letter in text)


def _kannada_stem(text):
    *before, last = JOINERS.sub("", text).split(" ")
    return " ".join([*before, stem(last, KANNADA)])


def spelled(language):
    """[(the name in English, the same in this language, how it is found there)] of each book and each writer: for whoever puts an answer into the language."""
    pairs = {(said[ENGLISH].split("’")[0], said[language]) for book in _others() for said in (book.name, book.writer)}
    return [[english, theirs, _found_by(theirs, language)] for english, theirs in sorted(pairs)]


def _found_by(theirs, language):
    """Its last word, with any ending, and with or without the joiner that a model may leave out."""
    return re.sub("[\u200b-\u200d]", "[\u200b-\u200d]?", stem(theirs.split()[-1], language))


def without_their_names(text, language):
    """The text without those words of their names and writers in which a name of the story is found as well: Govardhanram, in Kannada, ends as Ram does, and Ramanbhai begins so."""
    return _alike(language).sub(" ", text)


@lru_cache
def _alike(language):
    words = {word for book in _others() for said in (book.name[language], book.writer[language]) for word in said.split()}
    alike = [stem(word, language) for word in words if any(spelling_pattern(name, language).search(word) and name.spelled[language] != word for name in load_names())]
    return re.compile("|".join(map(re.escape, alike)) or r"(?!)")
