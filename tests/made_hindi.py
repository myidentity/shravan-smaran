"""The made-up books with Hindi beside English and Kannada, whole: whatever Kannada has, Hindi has. What a book has in Hindi itself (`made_night.py`, `made_second.py`) stays as it is; what it lacks stands there as its Kannada
in Devanagari letters, sound for sound, which no reader would call Hindi but which has the script, the length and the places of one. A test takes away what is to be missing. `opened(book)` is the
book as a program opens it that was started with `--languages en,kn,hi`; without `offered` it is the one of today, whatever files lie there."""

import json
import shutil
from itertools import product

from book.cards import SIDES, Card, cards_file, load_cards, sound_file, write_cards
from book.cut import name_of
from book.languages import DEVANAGARI, KANNADA
from book.night import times_file, write_json, write_lines
from book.one_night import called_file
from book.reading import WORDS, Night

OFFERED = ("en", "kn", "hi")
APART = KANNADA.start - DEVANAGARI.start  # the two blocks have the same letter at the same place


def with_hindi(folder, book):
    """Writes what is lacking in Hindi of every night of this made-up book and of those beside it into their folders, and the app's words into `folder`. Gives the folder of the words."""
    for one in (book, *book.beside):
        for number in one.book.nights:
            night = one.in_the_making(number)
            if night.sound("kn"):
                _whole(night)
    words = folder / "words"
    words.mkdir()
    for code in OFFERED:
        shutil.copy(WORDS / f"{code}.json", words / f"{code}.json")
    return words


def in_devanagari(text):
    return "".join(chr(ord(letter) - APART) if ord(letter) in KANNADA else letter for letter in text)


def _whole(night):
    folder, number = night.folder, night.number
    if not (lines := folder / f"{name_of(number)}.hi.tsv").exists():
        write_lines(lines, {at: in_devanagari(line) for at, line in night.lines("kn").items()})
    if not (times := times_file("hi", night.part, folder, number)).exists():
        write_json(times, json.loads(times_file("kn", night.part, folder, number).read_text(encoding="utf-8")) | {"language": "hi"})
        (night.sounds / "hi").mkdir(exist_ok=True)
        shutil.copy(night.sound("kn"), night.sounds / "hi")
    if (called := called_file(folder, number)).exists():
        write_json(called, _too(json.loads(called.read_text(encoding="utf-8"))))
    file = cards_file(night.part, folder, number)
    write_cards(file, [_card(card) for card in load_cards(file)])
    for card, side in product(load_cards(file), SIDES):  # Night One of the made-up book has none in any language: nobody asks for them there but for Hindi
        if not (there := sound_file(night.sounds, "hi", card.number, side)).exists():
            shutil.copy(night.sound("kn"), there)


def _too(said):
    return {"hi": in_devanagari(said["kn"])} | said


def _card(card):
    return Card(card.number, card.line, _too(card.question), _too(card.title), [_too(point) for point in card.points], card.drawing, card.dropped)


def opened(book, words, offered=OFFERED):
    beside = [Night(folder=one.folder, sounds=one.sounds, part=one.part, words=words, book=one.book, offered=offered) for one in book.beside]
    return Night(folder=book.folder, sounds=book.sounds, part=book.part, words=words, beside=beside, offered=offered)
