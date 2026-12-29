"""One night of a book as the app reads it, out of its files: its lines, where each starts in the sound, its cards, its pictures, what it is called."""

import json
from functools import cached_property
from itertools import product
from pathlib import Path

from book.about import SHEET
from book.books import FIRST
from book.cards import GIVEN, SIDES, cards_file, load_cards, sound_file
from book.cut import name_of, read_rows
from book.evening import evening_file, load_evening, turn_sound
from book.languages import EVERYWHERE, LANGUAGES
from book.names import load_names, names_file, names_in
from book.night import times_file
from book.pictures import load_pictures, picture_file, pictures_file


def called_file(folder, night):
    """What a night's part is called, in each language. Of the first book's Night One the page knows it itself."""
    return Path(folder) / f"{name_of(night)}.called.json"


class OneNight:
    """`sounds`: the folder of this night's sound. `part`: the part that is read. `book`: the one it is of (`book/books.py`). `offered`: the languages that may be chosen, whatever else has
    files here; with one of `BESIDE` alone it is the night as a reader of that language finds it (`Night.for_reader`)."""

    def __init__(self, number, folder, sounds, part, words, book=FIRST, offered=EVERYWHERE):
        self.book, self.offered = book, tuple(offered)
        self.number, self.folder, self.sounds, self.part, self.words = number, Path(folder), Path(sounds), part, Path(words)
        self._lines, self._times = {}, {}

    # Its lines and its sound

    def lines(self, language):
        """{number: line} of everything that has text in this language."""
        if language not in self._lines:
            path = self.folder / f"{name_of(self.number)}.{language}.tsv"
            self._lines[language] = read_rows(path.read_text(encoding="utf-8")) if path.exists() else {}
        return self._lines[language]

    def _times_of(self, language):
        return times_file(language, self.part, self.folder, self.number)

    def _read_times(self, language):
        if language not in self._times:
            self._times[language] = json.loads(self._times_of(language).read_text(encoding="utf-8"))
        return self._times[language]

    def starts(self, language):
        """{number: the second at which the line starts in the part's sound}."""
        return {int(number): second for number, second in self._read_times(language)["starts"].items()}

    def seconds(self, language):
        return self._read_times(language)["seconds"]

    def minutes(self, language, line=None):
        """Of the whole part, or what is left of it from the beginning of a line on; as the page rounds them."""
        gone = 0 if line is None else self.starts(language).get(line, 0)
        return max(1, int((self.seconds(language) - gone) / 60 + 0.5))

    def sound(self, language):
        """The part's sound file, or None where there is none (or nobody knows where its lines start)."""
        path = self.sounds / language / f"part-{self.part}.m4a"
        return path if path.exists() and self._times_of(language).exists() else None

    def ready(self):
        """The languages a person can choose: they are offered, the part's sound is there, and the app has words of its own."""
        return self._made_in(self.offered)

    def _made_in(self, codes):
        return sorted(code for code in LANGUAGES if code in codes and self.sound(code) and (self.words / f"{code}.json").exists())

    def whole_in(self):
        """The languages in which everything must be here, or it is as if it were not: those of `EVERYWHERE`, which all readers have together, and never one that is offered beside them. Only
        for whoever reads that one is it asked of that one."""
        return [code for code in self.ready() if code in EVERYWHERE] or self.ready()

    @cached_property
    def _numbers(self):
        for code in LANGUAGES:
            if self._times_of(code).exists():
                return sorted(self.starts(code))
        raise LookupError(f"no language has the times of part {self.part}")

    @property
    def first(self):
        return self._numbers[0]

    @property
    def last(self):
        return self._numbers[-1]

    def has(self, line):
        return self.first <= line <= self.last

    # Its cards

    @cached_property
    def _cards(self):
        there = [card for card in load_cards(cards_file(self.part, self.folder, self.number)) if not card.dropped]
        everywhere = self._made_in(EVERYWHERE)
        return [card for card in there if all(card.stands_in(code) for code in everywhere)][:GIVEN]

    def cards(self):
        """The cards that everybody is given who has finished the part, in the book's order (`book/cards.py`): the same ones in every language."""
        return self._cards

    def card(self, number):
        """One of these by its number, or None."""
        return next((card for card in self._cards if card.number == number), None)

    def card_sound(self, language, number, side):
        """The file in which one side of such a card is said, or None where there is none."""
        if language not in self.ready() or side not in SIDES or self.card(number) is None:
            return None
        path = sound_file(self.sounds, language, number, side)
        return path if path.exists() else None

    # The open evening, which reads the end of Night One

    @cached_property
    def _evening(self):
        there = load_evening(evening_file(self.part, self.folder), self.first, self.last, self._made_in(EVERYWHERE))
        return there if there and all(there.speaks(code) for code in self.whole_in()) else None

    def evening(self):
        """From where the open evening reads, and what the three say in it (`book/evening.py`); None where the part has none."""
        return self._evening

    def turn_sound(self, language, number):
        """The file in which a turn of theirs is said, or None where there is none."""
        evening = self.evening()
        if language not in self.ready() or evening is None or evening.turn(number) is None:
            return None
        path = turn_sound(self.sounds, language, number)
        return path if path.is_file() else None

    # Its pictures

    @cached_property
    def _pictures(self):
        return load_pictures(pictures_file(self.part, self.folder, self.number), self.first, self.last)

    def pictures(self):
        """At which line each picture comes, the same in every language (`book/pictures.py`). No model is told of them."""
        return self._pictures

    def picture(self, folder, name):
        """The file of one picture, or None where there is none."""
        path = picture_file(self.folder, folder, name)
        return path if path is not None and path.is_file() else None

    # Who is in it, and what it is called

    @cached_property
    def who(self):
        """Who is who in the lines, for the models."""
        return (self.folder / f"{name_of(self.number)}.who.txt").read_text(encoding="utf-8").strip()

    @cached_property
    def people(self):
        """Who lives in this night, by their names in the names file; nobody of the old legends that are told in it."""
        there = (self.folder / f"{name_of(self.number)}.people.txt").read_text(encoding="utf-8").splitlines()
        return [name for name in self.all_names() if name.spelled["en"] in there]

    def all_names(self):
        """Every name of the book, whichever night it stands in."""
        return load_names(names_file(self.book))

    def names(self, whole=False):
        """The names that stand in the part, or in all lines of the night, in the names file's order."""
        as_written = self.lines(self.book.original)
        return names_in([n for n in as_written if whole or self.has(n)], as_written, self.all_names())

    @cached_property
    def called(self):
        """{language: what the part is called}; nothing where nobody has written it down."""
        path = called_file(self.folder, self.number)
        return json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}

    def _is_called_by_its_folder(self):
        """What the part of the first book's Night One is called stands in the page's own words."""
        return self.number > 1 or self.book.key != FIRST.key

    # Whether it is here

    def missing(self, languages):
        """The files that somebody would miss who reads this night in these languages. None: it can be read, asked about and kept, from its first line to its last card."""
        texts = [self.folder / f"{name_of(self.number)}.{more}" for more in (f"{self.book.original}.tsv", "who.txt", "people.txt")]
        if self.number == 1:  # what is the whole book's
            texts += [self.folder / SHEET, names_file(self.book)]
        for code in languages:
            texts += [self.folder / f"{name_of(self.number)}.{code}.tsv", self._times_of(code), self.sounds / code / f"part-{self.part}.m4a"]
        texts += [pictures_file(self.part, self.folder, self.number), cards_file(self.part, self.folder, self.number)]
        if self._is_called_by_its_folder():
            texts.append(called_file(self.folder, self.number))
        gone = [path for path in texts if not path.is_file()]
        return gone or self._missing_beside(languages)

    def _missing_beside(self, languages):
        """What those files point at. The numbers of the lines are in them, so they must be there first."""
        lines = range(self.first, self.last + 1)
        whole = all(line in self.lines(code) and line in self.starts(code) for code, line in product(languages, lines))
        whole = whole and (not self._is_called_by_its_folder() or all(code in self.called for code in languages))
        whole = whole and all(card.stands_in(code) for code, card in product(languages, self.cards()))
        rows = {*self.pictures().by_ear.values(), *self.pictures().plates.values()}
        sides = [sound_file(self.sounds, code, card.number, side) for code, card, side in product(languages, self.cards(), SIDES)]
        beside = [*(picture_file(self.folder, self.pictures().folder, name) for name in sorted(rows)), *sides]
        few = [] if whole and rows and len(self.cards()) == GIVEN else [self.folder / f"{name_of(self.number)}.*"]
        return few + [path for path in beside if not path.is_file()]
