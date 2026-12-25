"""One night as the app reads it: its lines, where each starts in the sound, who is who. Read by the server and the worker."""

import json
from functools import cached_property
from pathlib import Path

from book.cut import FOLDER, read_rows
from book.languages import LANGUAGES
from book.ledger import DATA
from book.names import load_names, names_in, spelling_pattern
from book.night import NIGHT, times_file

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
