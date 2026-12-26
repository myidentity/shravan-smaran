"""What is one book's own in what the models are told, and in what code looks for in their answers: who says "I" in its lines, how that one is to be called, and by which words an answer
shows that Svaram took the story for its own. The first book's words are the measured ones, and stay to the letter.
"""

import re
from dataclasses import dataclass

from book.books import FIRST
from worker.whose_mother import KANNADA, WORDS

# The first book: Shyam tells it, and says "my mother".

ONCE_MORE = (
    'You wrote "{said}". Nobody in the book is your own mother, nor the listener\'s: she is Shyam\'s mother. Write the same '
    "answer once more, in {language}, and call her Shyam's mother. Write only the answer."
)

# The second: two people say "I", one after the other, and the book gives neither a name. No model may give them one, nor take the side of one of them.

ONCE_MORE_OF_TWO = (
    'You wrote "{said}". Whoever says "I" in the book is neither you nor the listener. Write the same answer once more, in {language}, and say '
    '"the traveller" of the one, and "the stranger" of the other whom he meets in the train. Write only the answer.'
)
HAPPENED = "was|were|had|lived|stayed|slept|sat|heard|saw|turned|smiled|laughed|left|joined|entered|took|came|went|felt|said|told|met|worked|collected|began|got|stood"
THEIRS = {
    "en": "kins(?:man|men)|relatives?|cousins?|companions?|servants?|clerk|palace|house|residence|office|job|post|work|chair|horse|chest|room",
    "kn": "ಸಂಬಂಧಿ|ಬಂಧು|ಸೇವಕ|ಗುಮಾಸ್ತ|ಅರಮನೆ|ಮನೆ|ಕಚೇರಿ|ಕೆಲಸ|ಕುರ್ಚಿ|ಕುದುರೆ|ಎದೆ|ಕೋಣೆ",
}
# In Kannada what somebody did ends in ದೆ or ತೆ after "I". "It is", "it does", "with", "again" and "story" end so too.
DID = r"(?:(?<!ಇ)(?<!ತ್ತ)ದೆ|(?<!್)(?<!ಜೊ)(?<!ಕ)(?<!ವಿ)ತೆ)(?:ನು|ವು)?"
THEIR_WORDS = {
    "en": re.compile(rf"\b(?:my|your|our)\s+(?:\w+\s+)?(?:{THEIRS['en']})\b|\b(?:I|we)\s+(?:\w+ly\s+|never\s+)?(?:(?:did|could)(?:\s+not|n['’]t)\s+\w+|{HAPPENED})\b", re.IGNORECASE),
    "kn": re.compile(
        rf"(?<![{KANNADA}])(?:(?:ನನ್ನ|ನಮ್ಮ|ನಿಮ್ಮ|ನಿನ್ನ)\s+(?:[{KANNADA}]+\s+)?(?:{THEIRS['kn']})|ನಾ(?:ನು|ವು)\s[^.?!।]*?{DID}(?![{KANNADA}])|(?:ನನಗೆ|ನಮಗೆ)\s[^.?!।]*?(?:ಲಿಲ್ಲ|ಯಿತು|ತ್ತು)(?![{KANNADA}]))"
    ),
}
IN_QUOTES = re.compile(r"“[^”]*”|\"[^\"]*\"|‘[^’]*’(?!\w)")  # what somebody in the book says, in their own words


@dataclass(frozen=True)
class OfABook:
    people: str  # how a model that answers is to speak of them
    once_more: str  # what it is told when it took them for its own
    on_cards: str  # and how a card is to speak of them
    ours: dict  # {language: the words by which it does}
    says_quotes: bool = False  # whether the words between quotation marks may be theirs


OF = {
    "shyamchi_aai": OfABook(
        people="""\
The people of the story belong to the story: name them ("Shyam's mother"). Never say "your mother" or "my mother"
of somebody in the book.""",
        once_more=ONCE_MORE,
        on_cards="""\
"I" in the lines is Shyam: write "Shyam" and "Shyam's mother", never "I", "you", "my mother" or "your mother". No advice,
no praise, nothing about the reader.""",
        ours=WORDS,
    ),
    "hungry_stones": OfABook(
        people="""\
The people of the story belong to the story. Two of them say "I" in the lines, one after the other, and the book names neither:
say "the traveller" of the first, and "the stranger" of the second, whom he meets in the train. Never give either a name. Never say "I", "my", "you" or "your"
of somebody in the book. Never say whether what the stranger tells is true, nor which of them is right about it.""",
        once_more=ONCE_MORE_OF_TWO,
        on_cards="""\
Two people say "I" in the lines, one after the other, and the book names neither: write "the traveller" for the first and "the
stranger" for the second, whom he meets in the train, never "I" or "you", and never a name for either. The lines are only the beginning of a story: say
nothing of what may come of it, nor whether what the stranger tells is true. No advice, no praise, nothing about the reader.""",
        ours=THEIR_WORDS,
        says_quotes=True,
    ),
}


def of(book):
    """What is this book's own. `book`: a `book.books.Book`."""
    return OF[book.key]


def takes_for_ours(text, language, book=FIRST):
    """The words by which an answer makes somebody of this book Svaram itself, or the listener's own, or None."""
    own = of(book)
    found = own.ours[language].search(IN_QUOTES.sub(" ", text) if own.says_quotes else text)
    return found[0] if found else None


def from_english(words, book=FIRST):
    """Of the words file's `svaram` what whoever puts an answer about this book into the language is given: some of the book's words, and examples."""
    given = words["from_english"]
    return given if book.key == FIRST.key else given["of_other_books"][book.key]
