"""One night as the app reads it: its lines, where each starts in the sound, who is who. Read by the server and the worker."""

import json
from functools import cached_property
from pathlib import Path

from book.about import About
from book.cards import GIVEN, SIDES, cards_file, load_cards, sound_file
from book.cut import FOLDER, read_rows
from book.evening import evening_file, load_evening, turn_sound
from book.languages import LANGUAGES
from book.ledger import DATA
from book.names import load_names, names_in, spelling_pattern
from book.night import NIGHT, times_file
from book.pictures import load_pictures, picture_file, pictures_file

SOUNDS = DATA / "sound" / NIGHT
WORDS = Path(__file__).parent.parent / "page" / "words"  # the app's own words, one file a language
MOST_KEY_TERMS = 50


class Night:
    def __init__(self, folder=FOLDER, sounds=SOUNDS, part=2, words=WORDS):
        self.folder, self.sounds, self.part, self.words = Path(folder), Path(sounds), part, Path(words)
        self._lines, self._times = {}, {}

    def lines(self, language):
        """{number: line} of everything that has text in this language."""
        if language not in self._lines:
            path = self.folder / f"{NIGHT}.{language}.tsv"
            self._lines[language] = read_rows(path.read_text(encoding="utf-8")) if path.exists() else {}
        return self._lines[language]

    def up_to(self, line, language):
        """{number: line} from the night's first line up to `line`, and none after it. A line that has no text in
        this language stands in English, and one that has none in English in Marathi."""
        by_choice = [self.lines(code) for code in (language, "en", "mr")]
        return {n: next(lines[n] for lines in by_choice if n in lines) for n in range(1, line + 1)}

    def _read_times(self, language):
        if language not in self._times:
            path = times_file(language, self.part, self.folder)
            self._times[language] = json.loads(path.read_text(encoding="utf-8"))
        return self._times[language]

    def starts(self, language):
        """{number: the second at which the line starts in the part's sound}."""
        return {int(number): second for number, second in self._read_times(language)["starts"].items()}

    def seconds(self, language):
        return self._read_times(language)["seconds"]

    def sound(self, language):
        """The part's sound file, or None where there is none (or nobody knows where its lines start)."""
        path = self.sounds / language / f"part-{self.part}.m4a"
        return path if path.exists() and times_file(language, self.part, self.folder).exists() else None

    def ready(self):
        """The languages a person can choose: the part's sound is there, and the app has words of its own."""
        return sorted(code for code in LANGUAGES if self.sound(code) and (self.words / f"{code}.json").exists())

    def not_yet(self):
        return [code for code in LANGUAGES if code not in self.ready()]

    @cached_property
    def _cards(self):
        there = [card for card in load_cards(cards_file(self.part, self.folder)) if not card.dropped]
        return [card for card in there if all(card.stands_in(code) for code in self.ready())][:GIVEN]

    def cards(self):
        """The cards that everybody is given who has finished the part, in the book's order (`book/cards.py`)."""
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

    @cached_property
    def _evening(self):
        return load_evening(evening_file(self.part, self.folder), self.first, self.last, self.ready())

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

    @cached_property
    def _pictures(self):
        return load_pictures(pictures_file(self.part, self.folder), self.first, self.last)

    def pictures(self):
        """At which line each picture comes, the same in every language (`book/pictures.py`). No model is told of them."""
        return self._pictures

    def picture(self, folder, name):
        """The file of one picture, or None where there is none."""
        path = picture_file(self.folder, folder, name)
        return path if path is not None and path.is_file() else None

    @cached_property
    def _numbers(self):
        for code in LANGUAGES:
            if times_file(code, self.part, self.folder).exists():
                return sorted(self.starts(code))
        raise LookupError(f"no language has the times of part {self.part}")

    @property
    def first(self):
        return self._numbers[0]

    @property
    def last(self):
        return self._numbers[-1]

    @cached_property
    def who(self):
        """Who is who in the lines, for the models."""
        return (self.folder / f"{NIGHT}.who.txt").read_text(encoding="utf-8").strip()

    @cached_property
    def about(self):
        """What the models are given of the book as a book (`book/about.py`)."""
        return About(self.folder, self.words)

    @cached_property
    def _people(self):
        """Who lives in the story, by their names in the names file; nobody of the old legends that are told in it."""
        there = (self.folder / f"{NIGHT}.people.txt").read_text(encoding="utf-8").split()
        return [name for name in load_names() if name.spelled["en"] in there]

    def names_somebody(self, text, language):
        """Whether a text in this language names somebody of the story."""
        return any(spelling_pattern(name, language).search(text) for name in self._people)

    def key_terms(self, language):
        """The names that stand in the part, spelled in this language: what the ear must listen for."""
        marathi = self.lines("mr")
        numbers = [n for n in range(self.first, self.last + 1) if n in marathi]
        in_part = names_in(numbers, marathi, load_names())
        others = [name for name in load_names() if name not in in_part and name.kind == "person"]
        return [name.spelled[language] for name in [*in_part, *others]][:MOST_KEY_TERMS]
