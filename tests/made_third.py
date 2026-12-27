"""The third book beside the made-up ones: its own texts, names, pictures and cards, copied, and a sound that is made up. It is the first book here in the language it was written in."""

import json
import shutil
from dataclasses import replace

from book.books import BOOKS
from book.cards import GIVEN, SIDES, load_cards, sound_file
from book.night import times_file, write_json
from book.reading import Night
from tests.made_night import _tone, night_in, starts_in
from tests.made_second import second_in

THIRD = BOOKS["koti_chennaya"]
KEY, NUMBER, THIRDS_FIRST, THIRDS_LAST = THIRD.key, 3, 20001, 20088
READ_IN = ("en", "kn")


def third_in(folder, seconds_a_line=None):
    """Its files, written into `folder`, and the book opened. `seconds_a_line`: how long each line takes in a sound that can be played; without it an empty word stands for every sound."""
    texts, sounds = folder / "third-texts", folder / "third-sounds"
    shutil.copytree(THIRD.folder, texts)
    given = [card for card in load_cards(texts / "night-01.part-1.cards.json") if not card.dropped]
    assert len(given) == GIVEN
    for place, language in enumerate(READ_IN):
        whole = sounds / language / "part-1.m4a"
        if seconds_a_line is None:
            whole.parent.mkdir(parents=True)
            whole.write_bytes(b"stands for a sound")
        else:
            *begins, seconds = starts_in(language, THIRDS_LAST - THIRDS_FIRST + 1, seconds_a_line, {})
            starts = {str(THIRDS_FIRST + k): second for k, second in enumerate(begins)}
            write_json(times_file(language, 1, texts), {"language": language, "part": 1, "seconds": seconds, "starts": starts})
            _tone(whole, seconds, 500 + 100 * place)
        for card in given:
            for side in SIDES:
                shutil.copy(whole, sound_file(sounds, language, card.number, side))
    return Night(folder=texts, sounds=sounds, part=1, book=replace(THIRD, folder=texts))


def three_books_in(folder, seconds_a_line=None):
    """The made-up nights, the made-up second book and this one: each opened alone."""
    return night_in(folder / "first"), second_in(folder / "beside"), third_in(folder, seconds_a_line)


def together(first, *beside):
    """Opened anew: a book keeps what it has once found of its files."""
    fresh = [Night(folder=one.folder, sounds=one.sounds, part=one.part, book=one.book) for one in beside]
    return Night(folder=first.folder, sounds=first.sounds, part=first.part, beside=fresh)


def called():
    return json.loads((THIRD.folder / "night-01.called.json").read_text(encoding="utf-8"))
