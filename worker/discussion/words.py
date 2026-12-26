"""What Svaram says to everybody in a discussion, in the language of each."""

from dataclasses import dataclass, field

from worker.told import sentences

FACT, HELD = "fact", "held"
HELD_FOR_ONE = "not_that_far"  # "Not everybody here has come that far yet.", in page/words
FIXED_WORDS = (HELD, "not_told", "not_known", "private", "no_check")  # kinds in which nothing of the story is told
THIS_WAY = "this_way"  # the words before the book's own line, in page/words
QUOTATION = "“{}”"  # around that line where nothing else shows that the book speaks: "I" in it is Shyam, never Svaram


@dataclass(frozen=True)
class Words:
    kind: str
    said: dict  # {language: its sentences}
    line: int | None = None  # of a fact put right: the book's line that settles it
    quotes: dict = field(default_factory=dict)  # {language: that line, as the book has it there}

    @property
    def texts(self):
        """{language: what a page shows}. A page shows the quote by itself."""
        return {language: " ".join(said) for language, said in self.said.items()}

    def spoken(self, language):
        """With a fact the voice reads the book's line as well."""
        return " ".join((*self.said[language], QUOTATION.format(self.quotes[language]))) if self.quotes else self.texts[language]

    @property
    def english(self):
        """For the store."""
        return self.spoken("en")


def fixed(kind, night, languages):
    """One of the app's own sentences."""
    return Words(kind, {code: (sentences(night, code)[kind],) for code in languages})


def not_that_far(night, languages):
    """In the place of an answer that somebody here has not come to yet."""
    return Words(HELD, {code: (sentences(night, code)[HELD_FOR_ONE],) for code in languages})


def fact(night, line, languages):
    """What Svaram says when it puts somebody right: that the book has it this way, and the book's own line. No word of a model stands in it:
    beside the point it may be, never untrue."""
    before = {code: (sentences(night, code)[THIS_WAY],) for code in languages}
    return Words(FACT, before, line, {code: night.up_to(line, code)[line] for code in languages})
