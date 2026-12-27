"""The third book beside the made-up ones: its own texts, names, pictures and cards, copied, and a sound that is made up. It is the first book here in the language it was written in."""

import json
import shutil
from dataclasses import replace

from book.books import BOOKS
from book.cards import GIVEN, SIDES, load_cards, sound_file
from book.night import name_of, times_file, write_json
from book.reading import Night
from tests.made_night import _tone, night_in, starts_in
from tests.made_second import second_in

THIRD = BOOKS["koti_chennaya"]
KEY, NUMBER, THIRDS_FIRST, THIRDS_LAST = THIRD.key, 3, 20001, 20088
TWOS_FIRST, TWOS_LAST = 20089, 20152  # of its second milestone
READ_IN = ("en", "kn")


def third_in(folder, seconds_a_line=None, nights=1):
    """Its files, written into `folder`, and the book opened. `seconds_a_line`: how long each line takes in a sound that can be played; without it an empty word stands for every sound. `nights`: so
    many have a sound: its texts are all there, and a milestone without a sound is not here."""
    texts = folder / "third-texts"
    shutil.copytree(THIRD.folder, texts)
    for night in range(1, nights + 1):
        _sounds_of(night, texts, folder / "third-sounds" / name_of(night), seconds_a_line)
    return Night(folder=texts, sounds=folder / "third-sounds" / name_of(1), part=1, book=replace(THIRD, folder=texts))


def _sounds_of(night, texts, sounds, seconds_a_line):
    given = [card for card in load_cards(texts / f"{name_of(night)}.part-1.cards.json") if not card.dropped]
    assert len(given) == GIVEN
    lines = THIRD.nights[night].lines
    for place, language in enumerate(READ_IN):
        whole = sounds / language / "part-1.m4a"
        if seconds_a_line is None:
            whole.parent.mkdir(parents=True)
            whole.write_bytes(b"stands for a sound")
        else:
            *begins, seconds = starts_in(language, len(lines), seconds_a_line, {})
            starts = {str(lines[k]): second for k, second in enumerate(begins)}
            write_json(times_file(language, 1, texts, night), {"language": language, "part": 1, "seconds": seconds, "starts": starts})
            _tone(whole, seconds, 500 + 100 * place)
        for card in given:
            for side in SIDES:
                shutil.copy(whole, sound_file(sounds, language, card.number, side))


def three_books_in(folder, seconds_a_line=None, nights=1):
    """The made-up nights, the made-up second book and this one, with so many of its milestones: each opened alone."""
    return night_in(folder / "first"), second_in(folder / "beside"), third_in(folder, seconds_a_line, nights)


def together(first, *beside):
    """Opened anew: a book keeps what it has once found of its files."""
    fresh = [Night(folder=one.folder, sounds=one.sounds, part=one.part, book=one.book) for one in beside]
    return Night(folder=first.folder, sounds=first.sounds, part=first.part, beside=fresh)


def called(night=1):
    return json.loads((THIRD.folder / f"{name_of(night)}.called.json").read_text(encoding="utf-8"))
