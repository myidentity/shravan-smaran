"""The made-up books with Hindi beside English and Kannada, whole: whatever Kannada has, Hindi has, in words that say only what they are. A test takes away what is to be missing. `opened(book)` is the
book as a program opens it that was started with `--languages en,kn,hi`; without `offered` it is the one of today, whatever files lie there."""

import json
import shutil
from itertools import product

from book.cards import SIDES, Card, cards_file, load_cards, sound_file, write_cards
from book.cut import name_of
from book.night import times_file, write_json
from book.one_night import called_file
from book.reading import WORDS, Night

OFFERED = ("en", "kn", "hi")
SAID = "पंक्ति"


def with_hindi(folder, book):
    """Writes the Hindi of every night of this made-up book and of those beside it, and the app's words, into the same folders. Gives the folder of the words."""
    for one in (book, *book.beside):
        for number in one.book.nights:
            night = one.in_the_making(number)
            if night.sound("kn"):
                _whole(night)
    words = folder / "words"
    words.mkdir()
    for code, like in (("en", "en"), ("kn", "kn"), ("hi", "kn")):
        shutil.copy(WORDS / f"{like}.json", words / f"{code}.json")
    return words


def _whole(night):
    name, folder = name_of(night.number), night.folder
    lines = [f"{number}\t{SAID} {number}।" for number in night.lines("kn")]
    (folder / f"{name}.hi.tsv").write_text("\n".join(lines) + "\n", encoding="utf-8")
    times = json.loads(times_file("kn", night.part, folder, night.number).read_text(encoding="utf-8"))
    write_json(times_file("hi", night.part, folder, night.number), times | {"language": "hi"})
    shutil.copytree(night.sounds / "kn", night.sounds / "hi", dirs_exist_ok=True)
    if (called := called_file(folder, night.number)).exists():
        there = json.loads(called.read_text(encoding="utf-8"))
        called.write_text(json.dumps(there | {"hi": "पहाड़ी का दीया"}, ensure_ascii=False), encoding="utf-8")
    file = cards_file(night.part, folder, night.number)
    write_cards(file, [_card(card) for card in load_cards(file)])
    for card, side in product(load_cards(file), SIDES):  # Night One of the made-up book has none in any language: nobody asks for them there but for Hindi
        if not (there := sound_file(night.sounds, "hi", card.number, side)).exists():
            shutil.copy(night.sound("kn"), there)


def _card(card):
    said = {"hi": f"{SAID} {card.line}"}
    points = [point | said for point in card.points]
    return Card(card.number, card.line, card.question | said, card.title | said, points, card.drawing, card.dropped)


def opened(book, words, offered=OFFERED):
    beside = [Night(folder=one.folder, sounds=one.sounds, part=one.part, words=words, book=one.book, offered=offered) for one in book.beside]
    return Night(folder=book.folder, sounds=book.sounds, part=book.part, words=words, beside=beside, offered=offered)
