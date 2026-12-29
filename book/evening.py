"""What Leela, Arun and Dev say at the open evening, whom the app plays: a few turns in every language, made once and kept beside the book's texts.

Whoever plays them says none of this anew, and nothing here says of a turn whether the story has it so: only the book can show that.
"""

import json
from dataclasses import dataclass
from pathlib import Path

from book.cut import FOLDER
from book.night import NIGHT
from book.sarvam import Plain

PLAYED = ("Leela", "Arun", "Dev")  # who they are: 1, 2, 3
SECONDS_A_WORD = 0.45  # where nobody has made the sound: how long the words stand
AT_LEAST = 3.0


@dataclass(frozen=True)
class Turn:
    number: int  # from 1, in their order
    who: int  # 1, 2 or 3: PLAYED
    said: dict  # {language: the words}
    lasts: dict  # {language: the seconds of its sound}, of those that have one

    def seconds(self, language):
        return self.lasts.get(language) or max(AT_LEAST, SECONDS_A_WORD * len(self.said[language].split()))


@dataclass(frozen=True)
class Evening:
    first: int  # the line at which the book begins to read in an evening
    turns: tuple

    def turn(self, number):
        return next((turn for turn in self.turns if turn.number == number), None)

    def speaks(self, language):
        """Whether every turn has words in this language: a reader of one in which it has not finds no open evening, and it stays as it is for all others."""
        return all(turn.said.get(language, "").strip() for turn in self.turns)


def evening_file(part, folder=FOLDER):
    return Path(folder) / f"{NIGHT}.part-{part}.evening.json"


def turn_sound(sounds, language, number):
    """Where the sound of a turn lies: beside the part's."""
    return Path(sounds) / language / f"evening-{number}.m4a"


def load_evening(path, first, last, languages=()):
    """The file of a part that goes from line `first` to `last`, or None where there is none. A wrong one is refused, and one that has no words in one of `languages`:
    those that it must have. Of any other language ask `Evening.speaks`."""
    path = Path(path)
    if not path.exists():
        return None
    told = json.loads(path.read_text(encoding="utf-8"))
    turns = tuple(
        Turn(number, PLAYED.index(row["who"]) + 1, dict(row["said"]), dict(row.get("seconds") or {})) for number, row in enumerate(told["turns"], 1)
    )
    if not turns or not first <= told["from"] <= last:
        raise Plain(f"The file {path.name} cannot be used: it has no turn, or begins at no line of the part.")
    for turn in turns:
        for language in languages:
            if not turn.said.get(language, "").strip():
                raise Plain(f"The file {path.name} cannot be used: turn {turn.number} has no words in {language}.")
    return Evening(told["from"], turns)
