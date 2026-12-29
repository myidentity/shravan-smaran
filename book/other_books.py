"""What Svaram knows of the books on the shelf beside the one that is read: a paragraph of the sheet (`book/about.py`), made of the rows of `shelf.json`; the words by which a question or an
answer shows that it speaks of them; and how they are written in another language. `key` is everywhere that of the book which is read: of it the sheet itself tells, and nothing here takes
"Shyam's mother" for a book's name while Shyam's story is read.
"""

import re
from functools import lru_cache

from book.books import BOOKS, FIRST
from book.hindi import HINDI, alone, finds, freely
from book.languages import LANGUAGES
from book.names import JOINERS, load_names, names_file, stem
from book.shelf import load_shelf

ENGLISH, KANNADA = "en", "kn"
DEVANAGARI, KANNADA_LETTERS = LANGUAGES[HINDI].script, LANGUAGES[KANNADA].script
HAS = "This app has a shelf of {many} books. {readable} can be heard and read here. The others cannot be read here yet, and nobody can say when they can."
AND_OTHERS = ", of the other books on its shelf"
KNOWN = "Of the others it knows only what stands in these lines:"
A_ROW = "“{name}” by {writer}, written in {tongue}: {says}"
IS_READ_HERE = " This one is here: it can be heard and read."  # behind the row of such a one: with the first sentence alone a model said of one that it cannot be read here
SO_WRITTEN = "In {language} these are written so: {names}."
# Behind everything else that the model is given, for such a question alone: with 281 lines of the story between the sheet and the question it was taken for one about the story.
ASKED = """
What is asked now is about the books on the shelf of this app, and not about the story: the lines of the story have nothing to do with it. Answer it from what stands
above of this app and of these books. If it asks which books there are, name three of the others too. If it asks whether one can be read or heard here, or when it comes, say
whether it can be read here yet, and of one that cannot, that nobody can say when. If it asks what one is about, tell that in words of your own. If it asks how one ends, say that you do not
know. If it asks for a book that has no line above, say that it is not on the shelf. Never speak of lines, or of what stands above.
"""
ANSWER_IN = "Answer in {language}, also where it asks for a book in another language.\n"  # asked in Kannada for a book in Kannada, it answered in Kannada, twice of three times
# Words by which a question asks for books, whichever they are: it does not name one. "Which bad books do we read?" is a question about the story, and "Can I hear Night Two here?" one about this book.
NO_NIGHT = r"(?:(?!night|milestone|ರಾತ್ರಿ|ಮೈಲ)[^.?!])"
NO_NIGHT_IN_HINDI = f"(?:(?!{freely('पड़ाव')}|{alone('रात|रातें')})[^.?!।])"
READS_IN_HINDI = alone("(?:पढ़|सुन)(?:ी|ने|ना|कर)? ?(?:जा |को |के लिए )?(?:सक|सकता|सकती|सकते|सकूँगा|सकूँगी|सकें|सकेंगे|पाऊँगा|पाऊँगी|मिल|मिलेगी|मिलेगा|मिलती|मिलता)")
SOME_BOOKS = "(?:किताब|किताबें|किताबों|पुस्तक|पुस्तकें|पुस्तकों)"
IN_HINDI_FOR_BOOKS = (  # "माँ कौन सी किताब पढ़ती है?" is a question about the story: which books are asked for only where they are said to be here, or the one who answers to have them
    alone(f"(?:कौन[ -]?सी|कौन[ -]कौन[ -]सी|कितनी|क्या)(?: और| दूसरी)? {SOME_BOOKS} (?:यहाँ |इसमें |इस ऐप में |ऐप में |उपलब्ध |मौजूद |मैं |हम |आपके पास )*(?:हैं|है|मिलेंगी|मिलती|पढ़ सक(?:ता|ती|ते)|सुन सक(?:ता|ती|ते))")
    + "|" + alone(f"(?:दूसरी|अन्य|बाक़ी|और भी|कोई और|कोई दूसरी|एक और|अलग) {SOME_BOOKS}|और किताबें|शेल्फ़ (?:पर|में)|अलमारी (?:पर|में)|(?:आपके|तुम्हारे) पास")
    + f"|{alone('यहाँ')} {NO_NIGHT_IN_HINDI}{{0,60}}{READS_IN_HINDI}|{READS_IN_HINDI}[^.?!।]{{0,20}} {alone('यहाँ')}"
)
ASKS_FOR_BOOKS = re.compile(
    r"(?i:\b(?:which|what|how many) (?:other |more )?books (?:do you|does (?:it|this)|are|can|have you|will|is)\b|\b(?:other|more) books\b|\b(?:another|a different|any other) book\b"
    rf"|\bcan (?:i|we) (?:read|hear|listen to) {NO_NIGHT}{{1,80}}\bhere\b|\bon (?:the|your|this) shelf\b|\bdo you have\b|\bhave you got\b)"
    rf"|{IN_HINDI_FOR_BOOKS}"
    rf"|(?:ಯಾವ|ಎಷ್ಟು|ಬೇರೆ|ಇತರ|ಇನ್ನೊಂದು|ಮತ್ತೊಂದು|ಇನ್ನೂ) ಪುಸ್ತಕ|ಕಪಾಟಿನಲ್ಲಿ|ನಿಮ್ಮ (?:ಹತ್ತಿರ|ಬಳಿ)|ಇಲ್ಲಿ {NO_NIGHT}{{0,60}}(?:ಓದಬಹುದ|ಕೇಳಬಹುದ)|(?:ಓದಬಹುದ|ಕೇಳಬಹುದ)[^.?!]{{0,20}} ಇಲ್ಲಿ"
)
# Of an answer, sentence by sentence: that a book is here or comes, and that it does not. "Nobody can say when it will come" promises nothing.
IS_HERE = re.compile(
    r"\b(?:can|could|may)\b[^.]*\b(?:read|hear|heard|listen\w*|enjoy\w*)\b|\b(?:is|are) (?:here|available|ready)\b|\bsoon\b|\bwill (?:be|come|arrive)\b|\bcomes\b"
    rf"|{READS_IN_HINDI}|{alone('यहाँ (?:है|हैं|मौजूद|उपलब्ध)|उपलब्ध (?:है|हैं)|आएगी|आएगा|आयेगी|आयेगा|आने वाली|आने वाला|आ रही|आ रहा|जल्द|जल्दी|मिलेगी|मिलेगा')}"
    r"|(?:ಓದ|ಕೇಳ)(?:ಬಹುದ|ಲು ಸಾಧ್ಯ)|ಇಲ್ಲಿದೆ|ಬರುತ್ತದೆ|ಬರಲಿದೆ|ಬೇಗ", re.IGNORECASE)  # fmt: skip
IS_NOT = re.compile(alone("नहीं|न|मत|सिर्फ़|केवल|बस|कोई नहीं|किसी को|कभी नहीं") + r"|\b(?:not|cannot|nobody|only|no|never)\b|n't\b|ಇಲ್ಲ(?!ಿ)|ಮಾತ್ರ|ಲಾಗದ|ಲಾಗುವುದಿಲ್ಲ|ಯಾರ(?:ೂ|ಿಗೂ)", re.IGNORECASE)
# And that a book is not here, said of one that is. Of its later parts, and of the others, that is true.
NOT_HERE = re.compile(
    r"\b(?:cannot|can't|can not|could not)\b[^.]*\b(?:read|hear|heard|listen\w*)\b|\b(?:is|are)(?: not|n't)\b[^.]*\b(?:here|available|ready)\b|\bnobody (?:can say|knows) when\b"
    rf"|{alone('(?:पढ़|सुन)(?:ी|ने|ना)? ?(?:जा )?नहीं (?:जा )?(?:सक|सकता|सकती|सकते|मिल|मिलेगी|मिलेगा)')}|{alone('नहीं (?:पढ़|सुन)(?:ी|ने|ना)? ?(?:जा )?(?:सक|सकता|सकती|सकते)')}"
    rf"|{alone('यहाँ (?:अभी |अब तक |अभी तक )?नहीं|अभी (?:तक )?(?:यहाँ )?(?:नहीं|उपलब्ध नहीं)|उपलब्ध नहीं')}|{alone('कब')}[^.।]*{alone('कोई नहीं|किसी को')}"
    r"|(?:ಓದ|ಕೇಳ)ಲ(?:ಾಗುವುದಿಲ್ಲ|ಾಗದು|ು (?:ಸಾಧ್ಯವಿಲ್ಲ|ಆಗುವುದಿಲ್ಲ))|ಇಲ್ಲಿ (?:ಇನ್ನೂ )?ಇಲ್ಲ|ಇನ್ನೂ (?:ಬಂದಿಲ್ಲ|ಇಲ್ಲ)|ಯಾವಾಗ[^.]*ಯಾರ(?:ೂ|ಿಗೂ)", re.IGNORECASE)  # fmt: skip
OF_THE_REST = re.compile(alone("दूसरी|दूसरे|अन्य|बाक़ी|शेष|पड़ाव|रात|रातें|हिस्सा|हिस्से|भाग") + r"|\b(?:others?|rest|parts?|milestones?|nights?)\b|ಬೇರೆ|ಇತರ|ಉಳಿದ|ಮೈಲ|ರಾತ್ರಿ|ಭಾಗ", re.IGNORECASE)
YES = re.compile(rf"^\W*(?:yes\b|ಹೌದು|{alone('हाँ|जी हाँ|जी')})", re.IGNORECASE)
ASKS_IF_HERE = re.compile(r"\bhere\b|\bcan (?:i|we)\b|ಇಲ್ಲಿ|ಬಹುದ|" + alone("यहाँ|सकता|सकती|सकते|सकूँगा|सकूँगी"), re.IGNORECASE)
SENTENCE = re.compile(r"(?<=[.!?;।])\s+")


@lru_cache
def _others(key):
    return tuple(book for book in load_shelf().books if book.id != key)


def called(key, language):
    """The name and the writer of the book of this key, as the shelf has them."""
    row = next(book for book in load_shelf().books if book.id == key)
    return {"book": row.name[language], "writer": row.writer[language]}


def told(readable, key=FIRST.key):
    """The paragraph. `readable`: the ids of the books that can be read here."""
    named = [f"“{book.name[ENGLISH]}”" for book in load_shelf().books if book.id in readable]
    can = f"Only {named[0]}" if len(named) == 1 else f"{', '.join(named[:-1])} and {named[-1]}"
    rows = [A_ROW.format(name=book.name[ENGLISH], writer=book.writer[ENGLISH], tongue=book.tongue[ENGLISH], says=book.says[ENGLISH]) + (IS_READ_HERE if book.id in readable else "") for book in _others(key)]
    return "\n".join([HAS.format(many=len(rows) + 1, readable=can), KNOWN, *rows])


def written_in(language, key=FIRST.key):
    """How the others are called in this language, one after the other."""
    names = (f"“{book.name[ENGLISH]}” is “{book.name[language]}” by {book.writer[language]}" for book in _others(key))
    return SO_WRITTEN.format(language=LANGUAGES[language].name, names="; ".join(names))


def named_in(text, key=FIRST.key):
    """Those of them that stand in this text by their names, in whichever way these are written."""
    text = JOINERS.sub("", text).replace("’", "'")
    return [book for book, pattern in _names(key) if pattern.search(text)]


def names_one(text, key=FIRST.key):
    return bool(named_in(text, key))


def asks_for_books(question, key=FIRST.key):
    return ASKS_FOR_BOOKS.search(question) is not None or names_one(question, key)


@lru_cache
def _names(key):
    """[(a book, every name and other spelling of it)]. In Kannada an ending goes on in the same word; in English a name ends where a word does, and so in Devanagari: a book whose own name is Marathi or Hindi stands there as it is."""

    def pattern(name):
        if _is_in(DEVANAGARI, name):
            return alone(re.escape(name)) + (f"|{alone(re.escape(name[:-1]) + 'े')}" if name.endswith("ा") else "")  # "मेघदूत में", and "किनारे पर" of "किनारा"
        return re.escape(_kannada_stem(name)) if _is_in(KANNADA_LETTERS, name) else rf"\b{re.escape(name)}\b"

    return [(book, re.compile("|".join(pattern(one.replace("’", "'")) for one in (*book.name.values(), *book.also)), re.IGNORECASE)) for book in _others(key)]


def promises(question, text, readable, key=FIRST.key):
    """Whether an answer to a question about a book that is not here says that it can be read here, or that it comes. The model that checks let one by: the sheet does speak of a book that can.
    `readable`: how the books are called that are here."""
    about_another = [book for book in named_in(question, key) or named_in(text, key) if not set(book.name.values()) & set(readable)]
    if not about_another:
        return False
    if YES.search(text) and ASKS_IF_HERE.search(question):
        return True
    sentences = (one for one in SENTENCE.split(text.replace("’", "'")) if not any(name.replace("’", "'") in one for name in readable))
    return any(IS_HERE.search(one) and not IS_NOT.search(one) for one in sentences)


def denies(question, text, readable, key=FIRST.key):
    """The other way round: whether an answer says of a book that can be read here that it cannot, or that nobody knows when it comes. `readable`: the ids of those that are here."""
    asked_for = named_in(question, key)
    here = [book for book in asked_for or named_in(text, key) if book.id in readable]
    if not here:
        return False
    one_alone = len(here) == len(asked_for or here)  # else "it" may be the one that is not here

    def is_of_it(sentence):
        named = named_in(sentence, key)
        return all(book.id in readable for book in named) and bool(named or one_alone) and not OF_THE_REST.search(sentence)

    return any(NOT_HERE.search(one) and is_of_it(one) for one in SENTENCE.split(text.replace("’", "'")))


def _is_in(script, text):
    return any(ord(letter) in script for letter in text)


def _kannada_stem(text):
    *before, last = JOINERS.sub("", text).split(" ")
    return " ".join([*before, stem(last, KANNADA)])


def spelled(language, key=FIRST.key):
    """[(the name in English, the same in this language, how it is found there)] of each book and each writer: for whoever puts an answer into the language."""
    pairs = {(said[ENGLISH].split("’")[0], said[language]) for book in _others(key) for said in (book.name, book.writer)}
    return [[english, theirs, _found_by(theirs, language)] for english, theirs in sorted(pairs)]


def _found_by(theirs, language):
    """Its last word, with any ending, and with or without the joiner that a model may leave out."""
    if language == HINDI:
        return freely(theirs)  # the whole of it: its case word stands apart, and one writer of two names is not two
    return re.sub("[\u200b-\u200d]", "[\u200b-\u200d]?", stem(theirs.split()[-1], language))


def without_their_names(text, language, key=FIRST.key):
    """The text without those words of their names and writers in which a name of the story is found as well: Govardhanram, in Kannada, ends as Ram does, and Ramanbhai begins so."""
    return _alike(language, key).sub(" ", text)


@lru_cache
def _alike(language, key):
    names = load_names(names_file(BOOKS[key]))
    words = {word for book in _others(key) for said in (book.name[language], book.writer[language]) for word in said.split()}
    alike = [stem(word, language) for word in words if any(finds(name, language).search(word) and name.spelled[language] != word for name in names)]
    return re.compile("|".join(map(re.escape, alike)) or r"(?!)")
