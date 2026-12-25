"""The cards of a night's part: made once by `python -m worker.smaran.night`, read by a person, and kept beside the book's texts. Everybody who has
finished the part is given the same three, in their own language.

The file holds every card that stood in all languages, in the book's order. `dropped` is set by whoever reads them; no word is ever changed.
The author's own sentence on a card is not in it: it is the book's line with the card's number of a line, copied from the texts.
"""

import json
from dataclasses import asdict, dataclass
from pathlib import Path

from book.cut import FOLDER
from book.night import NIGHT, write_json

GIVEN = 3  # cards for whoever has finished the part
LONGEST = {"question": 64, "title": 32, "point": 60, "line": 90}  # letters: so much has room on the lowest phone, in every language
DRAWINGS = ("lamp", "hands", "home", "path", "bird", "rain", "book")  # page/js/cards/drawings.js draws them
SIDES = ("front", "back")


@dataclass(frozen=True)
class Card:
    """`question`, `title` and each of `points` is {language: text}. `line` is the book's line that stands under it."""

    number: int
    line: int
    question: dict
    title: dict
    points: list
    drawing: str = "book"
    dropped: bool = False

    def stands_in(self, language):
        return all(language in text for text in (self.question, self.title, *self.points))


def cards_file(part, folder=FOLDER):
    return Path(folder) / f"{NIGHT}.part-{part}.cards.json"


def load_cards(path):
    """Every card of the file, also the dropped ones; none where there is no file."""
    path = Path(path)
    return [Card(**card) for card in json.loads(path.read_text(encoding="utf-8"))["cards"]] if path.exists() else []


def write_cards(path, cards):
    write_json(path, {"cards": [asdict(card) for card in cards]})


def is_short(card, lines):
    """Whether all of it has room on the lowest phone. `lines`: {language: the book's line under the card}."""
    texts = [("question", card.question), ("title", card.title), *(("point", point) for point in card.points), ("line", lines)]
    return all(len(text) <= LONGEST[part] for part, by_language in texts for text in by_language.values())


def sound_file(sounds, language, number, side):
    """Where one side of a card, said aloud, lies beside the part's sound."""
    return Path(sounds) / language / f"card-{number}-{side}.m4a"
