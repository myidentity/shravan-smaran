"""What Svaram knows of the book as a book: who wrote it and when, in which language, what this app has of it, and who Svaram is.

It is one short sheet beside the book's text (`shyamchi_aai/about.txt`), and nothing of it comes from what a model remembers. Nothing stands in it of what
happens in the story after Night One, also where Night Two is here: it is the same sheet for everybody, however far they have come. What the book, its writer
and Svaram are called comes from the page's own words, so that the page and Svaram cannot say two different names. What it says of the other books comes from
the shelf (`book/other_books.py`).
"""

import copy
import json
import re
from functools import lru_cache

from book import other_books
from book.books import book_of
from book.languages import LANGUAGES
from book.names import stem
from book.shelf import can_be_read, load_shelf

SHEET = "about.txt"
IN_THE_LANGUAGE = "In {language} the book is called “{book}”, its writer “{writer}”, and Svaram “{svaram}”."
HAS = {  # by how many nights are here. To whoever reads, a part of a book is a milestone: not every book has nights
    1: "This app has Milestone One of the book; Milestone Two is not here yet.",
    2: "This app has Milestone One and Milestone Two of the book; Milestone Three is not here yet.",
}
# Words by which a text shows that it speaks of this very book as a book, or of its writer. None of them stands in the lines of the book.
OF_THIS_BOOK = r"(?i:\b(?:this|the) book\b[^.]*\b(?:wrote|written|published|translated|film)\b|\b(?:the|its|this book[’']s) (?:author|writer)\b)"
SPEAKS_OF_IT = {
    "en": re.compile(rf"\b(?:Shyamchi|Sane|Guruji|Gokhale|Atre)\b|{OF_THIS_BOOK}"),
    "kn": re.compile("ಶ್ಯಾಮ್?\u200c?ಚಿ|ಸಾನೆ|ಗೋಖಲೆ|ಅತ್ರೆ|ಈ ಪುಸ್ತಕ[^.]*(?:ಲೇಖಕ|ಬರೆದ|ಪ್ರಕಟ|ಅನುವಾದ|ಚಲನಚಿತ್ರ)"),
}
# And words by which a question asks for it, or for Svaram and this app. Nothing is told for such a question but what stands on the sheet, so one that
# is taken for such by mistake tells nothing too early.
ASKS_OF_IT = {
    "en": re.compile(
        r"(?i:\bwho (?:are|r) you\b|\byour name\b|\babout yourself\b|\bwhat can (?:i|we|you) do (?:here|in this|with this)\b|\bthis app\b"
        r"|\b(?:name|title) of (?:the|this) book\b|\bbook[’']s (?:name|title)\b|\bwho wrote (?:the|this) book\b|\bhow many (?:nights|milestones)\b|\b(?:other (?:nights|milestones)|rest of the book)\b|\bauthor\b|\b(?:been|it) translated\b)"
    ),
    "kn": re.compile("(?:ನೀವು|ನೀನು|ನೀವ್) ಯಾರು|ನಿಮ್ಮ ಹೆಸರ|ನಿಮ್ಮ ಬಗ್ಗೆ|ಇಲ್ಲಿ (?:ನಾನು )?ಏನು ಮಾಡಬಹುದು|ಈ (?:ಆ್ಯಪ್|ಆಪ್)|ಪುಸ್ತಕದ ಹೆಸರ|ಎಷ್ಟು (?:ರಾತ್ರಿ|ಮೈಲ[ಿು]ಗಲ್ಲ)|ಲೇಖಕ"),
}
# How a night is called by its number: "Milestone Two", as the app says; and "Night Two", "night 2", "the second night", "2nd night", as whoever knows the book may. Of a night that somebody has not begun nothing but the sheet may
# speak, so what names one goes there; whoever has begun it is told of it from the lines.
NUMBERS = {2: ("two|second", "ಎರಡನ"), 3: ("three|third", "ಮೂರನ"), 4: ("four|fourth", "ನಾಲ್ಕನ"), 5: ("five|fifth", "ಐದನ"), 6: ("six|sixth", "ಆರನ")}
NIGHTS_OF_THE_BOOK = 42
STONE = "ಮೈಲ[ಿು]ಗಲ್ಲು?"  # "milestone" in Kannada, in either spelling and with whatever is hung onto it


@lru_cache
def _of_a_night_after(number):
    """(how an answer names one, how a question does, how either does in Kannada). "At night two men came" names none, nor does "ರಾತ್ರಿ 2 ಗಂಟೆ", two o'clock at night."""
    later = range(number + 1, NIGHTS_OF_THE_BOOK + 1)
    figures = "|".join(map(str, later))
    english, kannada = ("|".join(NUMBERS[one][k] for one in later if one in NUMBERS) for k in (0, 1))
    either = rf"\bmilestone (?:{english}|{figures})\b|\b(?:{english}|(?:{figures})(?:st|nd|rd|th)) (?:night|milestone)\b"
    return (
        re.compile(rf"\bNight (?i:{english}|{figures})\b|(?i:{either})"),
        re.compile(rf"(?<!\bat )\bnight (?:{english}|{figures})\b|{either}", re.IGNORECASE),
        re.compile(rf"ರಾತ್ರಿ (?:{figures})(?!\d| ?ಗಂಟೆ)|{STONE} (?:{figures})(?!\d)|(?:(?:{kannada})(?:ೇ|ೆಯ?)|(?:{figures})ನೇ) (?:ರಾತ್ರಿ|{STONE})"),
    )


class About:
    """`folder`: where the sheet stands; `words`: the page's words, one file a language. As it is made it is that of a book of one night: see `about_at`."""

    def __init__(self, folder, words):
        self._sheet = (folder / SHEET).read_text(encoding="utf-8").strip()
        self._words = words
        self._here = self._begun = 1
        self._readable = ()

    def with_nights(self, here, begun, readable=()):
        """The same where so many nights are here, for somebody who has begun so many of them. `readable`: the ids of the books of the shelf that can be read here; without
        any the sheet says nothing of the shelf."""
        other = copy.copy(self)
        other._here, other._begun, other._readable = here, begun, readable
        return other

    def for_questions(self, *questions):
        """The same for these questions of one pause: where none of them asks for the shelf, nothing of it is told. With nineteen other books before the lines of the story, a question about the
        story was answered from a line that tells something else."""
        return self if any(self.is_of_the_shelf(question) for question in questions) else self.with_nights(self._here, self._begun)

    @property
    def others(self):
        """What stands of the other books in the sentence that says of what the sheet tells."""
        return other_books.AND_OTHERS if self._readable else ""

    def names(self, language):
        """What the page calls the book, its writer and Svaram in this language."""
        words = self._said(language)
        return {"book": words["alone"]["book"], "writer": words["alone"]["writer"], "svaram": words["together"]["svaram"]}

    def _said(self, language):
        return json.loads((self._words / f"{language}.json").read_text(encoding="utf-8"))

    def text(self, languages=()):
        """The sheet, with the names as they are written in each of these languages."""
        others = [code for code in languages if code != "en"]
        names = [IN_THE_LANGUAGE.format(language=LANGUAGES[code].name, **self.names(code)) for code in others]
        shelf = [other_books.told(self._readable), *(other_books.written_in(code) for code in others)] if self._readable else []
        return "\n".join([self._sheet.format(**self.names("en"), has=HAS[self._here]), *names, *shelf])

    def is_spoken_of(self, text, language):
        """Whether a text says something of the book as a book, of its writer, of a book of the shelf, or of a night that has not been begun. Then it has to stand on the sheet."""
        in_english, _, in_kannada = _of_a_night_after(self._begun)
        ways = {"en": (SPEAKS_OF_IT["en"], in_english), "kn": (SPEAKS_OF_IT["kn"], in_kannada)}
        return any(words.search(text) for words in ways.get(language, ())) or other_books.names_one(text)

    def is_asked_of(self, question):
        """The same of a question, in whichever language and letters it was asked."""
        return any(words.search(question) for words in (*SPEAKS_OF_IT.values(), *ASKS_OF_IT.values(), *_of_a_night_after(self._begun))) or self.is_of_the_shelf(question)

    @staticmethod
    def is_of_the_shelf(question):
        """Whether it asks for other books, or names one of them."""
        return other_books.asks_for_books(question)

    def promises(self, question, text):
        """Whether this answer says of a book that is not here that it can be read here, or that it comes."""
        named = [name for book in load_shelf().books if book.id in self._readable for name in book.name.values()]
        return other_books.promises(question, text, named)

    def instead(self, question, language):
        """What is true of the one book that is not here which this question names, in the app's own words, for where no answer of a model holds. None where it names none, or several."""
        named = [book for book in other_books.named_in(question) if book.id not in self._readable]
        return self._said(language)["svaram"]["on_the_shelf"].format(book=named[0].name[language]) if len(named) == 1 else None

    def beside(self, question, language=None):
        """What stands behind the whole instruction for this question, or nothing. `language`: the one to answer in, by its name; where it is one alone."""
        if not self.is_of_the_shelf(question):
            return ""
        return other_books.ASKED + (other_books.ANSWER_IN.format(language=language) if language else "")

    def spelled(self, language):
        """[(a word in English, the same in this language, how it is found there)]: for whoever puts such an answer into the language. "Milestone Three" stands there as a whole: by the word
        alone a model took it for a name, and wrote the English in other letters four times of six. And the book is said to be one, or "read Shyam’s Mother" becomes "read what she said"."""
        english, theirs, said, in_english = self.names("en"), self.names(language), self._said(language), self._said("en")
        named = [[english[one], theirs[one], theirs[one].split()[-1]] for one in ("writer", "svaram")]
        book = [english["book"], f"“{theirs['book']}” {said['cards']['tab_book']}", theirs["book"].split()[-1]]
        milestones = [[one, its, stem(its.split()[0], language)] for one, its in zip(in_english["alone"]["nights"], said["alone"]["nights"])]
        return [*named, book, *milestones, *other_books.spelled(language)]


def about_at(night, line):
    """What is known of the book as a book where somebody stands at this line. The sheet goes by the nights that are here, and is the same for everybody; what a question
    or an answer may say of a night beside it goes by the line. The book that somebody has open can be read, whatever else is here. `night`: the book, as `book/reading.py` has it."""
    return night.about.with_nights(len(night.nights), night.of(line).number, {book_of(line).key, *can_be_read(night)})
