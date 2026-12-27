"""The second book with both of its real parts, beside the made-up nights of the first: its own texts, names, pictures and cards, copied, and a sound that is made up."""

import json
import shutil
from dataclasses import replace

from book.books import BOOKS
from book.cards import GIVEN, SIDES, cards_file, load_cards, sound_file
from book.night import name_of, times_file, write_json
from book.reading import Night
from tests.made_night import _tone, night_in, starts_in

STONES = BOOKS["hungry_stones"]
KEY, NUMBER, ONES_FIRST, ONES_LAST, TWOS_FIRST, TWOS_LAST = STONES.key, 2, 10001, 10052, 10053, 10100
READ_IN = ("en", "kn")


def stones_in(folder, seconds_a_line=None):
    """Its files, written into `folder`, and the book opened. `seconds_a_line`: how long each line takes in a sound that can be played; without it an empty word stands for every sound."""
    texts, sounds = folder / "stones-texts", folder / "stones-sounds"
    shutil.copytree(STONES.folder, texts)
    for number, night in STONES.nights.items():
        given = [card for card in load_cards(cards_file(1, texts, number)) if not card.dropped][:GIVEN]
        for place, language in enumerate(READ_IN):
            whole = sounds / name_of(number) / language / "part-1.m4a"
            _sound_of(whole, texts, number, night.lines, language, seconds_a_line, 500 + 100 * place)
            for card in given:
                for side in SIDES:
                    shutil.copy(whole, sound_file(whole.parent.parent, language, card.number, side))
    return Night(folder=texts, sounds=sounds / name_of(1), part=1, book=replace(STONES, folder=texts))


def _sound_of(whole, texts, number, lines, language, seconds_a_line, tone):
    if seconds_a_line is None:
        whole.parent.mkdir(parents=True)
        whole.write_bytes(b"stands for a sound")
        return
    *begins, seconds = starts_in(language, len(lines), seconds_a_line, {})
    write_json(times_file(language, 1, texts, number), {"language": language, "part": 1, "seconds": seconds, "starts": {str(lines[k]): second for k, second in enumerate(begins)}})
    _tone(whole, seconds, tone)


def beside_the_first(first, stones):
    """Opened anew: a book keeps what it has once found of its files."""
    fresh = Night(folder=stones.folder, sounds=stones.sounds, part=stones.part, book=stones.book)
    return Night(folder=first.folder, sounds=first.sounds, part=first.part, beside=[fresh])


def two_books_with_both_parts(folder, seconds_a_line=None):
    first = night_in(folder / "first")
    for file in first.nights[0].missing(first.ready()):  # the voices that its cards lack: without them the shelf has one book alone that can be read
        file.touch()
    return beside_the_first(first, stones_in(folder, seconds_a_line))


def called():
    return json.loads((STONES.folder / "night-02.called.json").read_text(encoding="utf-8"))
