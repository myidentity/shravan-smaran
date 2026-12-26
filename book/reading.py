"""The book as the app reads it. Read by the server and the worker.

Everybody holds one `Night`: Night One, which is always here, and beside it whichever nights after it are here too. What is asked of it without a line is Night One's. The
lines have one row of numbers for the whole book (`book/cut.py`), so a line says by itself in which night it stands: `of(line)`.
"""

import re
from functools import cached_property
from pathlib import Path

from book.about import About
from book.cut import FOLDER, name_of
from book.languages import LANGUAGES
from book.ledger import DATA
from book.names import LETTERS, load_names, spelling_pattern
from book.night import NIGHT, NIGHTS
from book.one_night import OneNight

SOUNDS = DATA / "sound" / NIGHT
WORDS = Path(__file__).parent.parent / "page" / "words"  # the app's own words, one file a language
MOST_KEY_TERMS = 50


class Night(OneNight):
    def __init__(self, folder=FOLDER, sounds=SOUNDS, part=2, words=WORDS):
        super().__init__(1, folder, sounds, part, words)
        self._whole = {}

    # Its nights

    @cached_property
    def nights(self):
        """The nights that are here, the first one first. One that lacks anything in a language that can be chosen is not here, and then everything is as if nobody had
        heard of it; nor is any that would come after it."""
        there = [self.in_the_making(1)]
        for number in list(NIGHTS)[1:]:
            one = self.in_the_making(number)
            if one.missing(self.ready()):
                break
            there.append(one)
        return tuple(there)

    def in_the_making(self, number):
        """One of the book's nights, whether everything of it is here or not: whoever makes its cards needs it before it can be here."""
        if number == 1:
            return OneNight(1, self.folder, self.sounds, self.part, self.words)
        return OneNight(number, self.folder, self.sounds.with_name(name_of(number)), NIGHTS[number].read, self.words)

    def numbered(self, number):
        """The night of this number, or None where it is not here."""
        return next((night for night in self.nights if night.number == number and type(number) is int), None)

    def of(self, line):
        """The night in which a line stands. Whoever stands before Night One's first line has not begun it, and what is told before the part that is read belongs to it."""
        return next((night for night in reversed(self.nights) if line >= night.first), self.nights[0])

    def not_yet(self):
        return [code for code in LANGUAGES if code not in self.ready()]

    # Its lines

    def lines(self, language):
        """{number: line} of all nights that are here."""
        if language not in self._whole:
            self._whole[language] = {number: line for night in self.nights for number, line in night.lines(language).items()}
        return self._whole[language]

    def up_to(self, line, language):
        """{number: line} from the book's first line up to `line`, and none after it. A line that has no text in
        this language stands in English, and one that has none in English in Marathi."""
        by_choice = [self.lines(code) for code in (language, "en", "mr")]
        return {n: next(lines[n] for lines in by_choice if n in lines) for n in range(1, line + 1)}

    # Its cards and pictures, by numbers that are those of the whole book too

    def card(self, number):
        return next((card for night in self.nights if (card := night.card(number))), None)

    def card_sound(self, language, number, side):
        return next((path for night in self.nights if (path := night.card_sound(language, number, side))), None)

    # Who is who, and nobody whom she has not met

    def _begun(self, line):
        """The nights of which somebody at this line has heard at least one line."""
        return [night for night in self.nights if night.number == 1 or line >= night.first]

    def who_up_to(self, line):
        """Who is who in the lines up to this one, for the models."""
        return " ".join(night.who for night in self._begun(line))

    @cached_property
    def about(self):
        """What the models are given of the book as a book (`book/about.py`)."""
        return About(self.folder, self.words)

    def people_up_to(self, line):
        """Who lives in the story up to this line."""
        there = {name.spelled["en"] for night in self._begun(line) for name in night.people}
        return [name for name in load_names() if name.spelled["en"] in there]

    def names_somebody(self, text, language, line=None):
        """Whether a text in this language names somebody of the story as far as this line; without one, of Night One. A name inside another word is nobody: "Ram" stands in "ramp"."""
        people = self.people if line is None else self.people_up_to(line)
        ends = r"(?![a-z])" if language == "en" else ""  # elsewhere an ending goes on in the same word
        return any(re.search(rf"(?<![{LETTERS}])(?:{spelling_pattern(name, language).pattern}){ends}", text, re.IGNORECASE) for name in people)

    def key_terms(self, language, line=None):
        """The names that stand in the night of this line, spelled in this language: what the ear must listen for. Behind them the other people of the nights that somebody at
        this line has begun, never of a later one."""
        night = self.nights[0] if line is None else self.of(line)
        here, met = night.names(), [name for one in self._begun(night.first) for name in one.names(whole=True)]
        others = [name for name in load_names() if name not in here and name.kind == "person" and name in met]
        return [name.spelled[language] for name in [*here, *others]][:MOST_KEY_TERMS]
