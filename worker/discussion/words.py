"""What Svaram says to everybody in a discussion, in the language of each."""

from dataclasses import dataclass, field

from worker.told import sentences

FACT = "fact"
THIS_WAY = "this_way"  # the words before the book's own line, in page/words


@dataclass(frozen=True)
class Words:
    kind: str
    said: dict  # {language: its sentences}
    line: int | None = None  # of a fact put right: the book's line that settles it
    quotes: dict = field(default_factory=dict)  # {language: that line, as the book has it there}
    reads_the_line: bool = False  # the voice says the book's line as well

    @property
    def texts(self):
        """{language: what a page shows}. A page shows the quote by itself."""
        return {language: " ".join(said) for language, said in self.said.items()}

    def spoken(self, language):
        return " ".join((*self.said[language], self.quotes[language])) if self.reads_the_line else self.texts[language]

    @property
    def english(self):
        """For the store: each sentence on a line of its own."""
        return self.spoken("en") if self.reads_the_line else "\n".join(self.said["en"])


def fixed(kind, night, languages):
    """One of the app's own sentences."""
    return Words(kind, {code: (sentences(night, code)[kind],) for code in languages})


def fact(night, line, said):
    return Words(FACT, said, line, _quotes(night, line, said))


def the_line_alone(night, line, languages):
    """The book's own line and no more than that: what is left when a fact could not be told surely in other words."""
    before = {code: (sentences(night, code)[THIS_WAY],) for code in languages}
    return Words(FACT, before, line, _quotes(night, line, languages), reads_the_line=True)


def _quotes(night, line, languages):
    return {code: night.up_to(line, code)[line] for code in languages}
