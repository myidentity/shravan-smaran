"""Cards of a record that fell by nothing but their title, from there on: a title is asked for anew, and each goes the whole road again, with every check. A title without a verb
("Empty stairs") does not come into another language: whether both say the same is asked of people who do something.
"""

import json
import re

from book.cards import LONGEST
from book.sarvam import Plain
from worker.smaran.given import ENGLISH, with_room
from worker.smaran.proved import SILENT
from worker.smaran.texts import TITLES_ANEW
from worker.smaran.written import Card, twice, unless_silent
from worker.writer import write

BY_ITS_TITLE = ("its title did not come right", "too long for its place: title")
BY_ITS_READER = "refused by who read it"  # a note that whoever reads the cards writes into the record: its words in another language say something else. It keeps its title
TITLES = 6  # are asked for at once: the first that holds is the card's
ROOM = 28  # letters that the model is told of, fewer than have room (`LONGEST`): the same is longer in Kannada

NUMBERED = re.compile(r"^\s*(?:\d+[.)]|[-*•])\s*")


def fallen_by_their_title(path, night):
    """Those of the file that a making left in `data/` (`Record.write`), the first on each line of the part that has room."""
    try:
        rows = json.loads(path.read_text(encoding="utf-8"))["cards"]
    except (OSError, ValueError, KeyError) as problem:
        raise Plain(f"{path} is no record of a making of cards ({type(problem).__name__}).") from None
    lines, fallen = with_room(night), {}
    for row in rows:
        if row["number"] is None and row["notes"] and row["notes"][-1].startswith((*BY_ITS_TITLE, BY_ITS_READER)) and row["line"] in lines:
            fallen.setdefault(row["line"], row)
    return list(fallen.values())


def titles_asked(question, points, before):
    text = TITLES_ANEW.format(count=TITLES, most=ROOM, question=question, points=" ".join(points), before=before)
    return [{"role": "user", "content": text}]


async def with_other_titles(row, client, purse):
    """The same card once with each title that the model gives in English and that has room, in its order; none where nothing came. Or as it was, where nothing was
    wrong with its title."""
    points = tuple({ENGLISH: point} for point in row["points"])
    if row["notes"][-1].startswith(BY_ITS_READER):
        return [Card({ENGLISH: row["question"]}, {ENGLISH: row["title"]}, points, row["line"], row["quote"])]
    asked = titles_asked(row["question"], row["points"], row["title"])
    text = await unless_silent(twice(lambda: write(client, purse, asked), SILENT)) or ""
    titles = dict.fromkeys(NUMBERED.sub("", " ".join(one.split())).strip("\"'“”‘’ ").rstrip(".") for one in text.splitlines())
    return [Card({ENGLISH: row["question"]}, {ENGLISH: title}, points, row["line"], row["quote"]) for title in titles if 0 < len(title) <= LONGEST["title"]]
