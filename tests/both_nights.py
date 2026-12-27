"""The book's own two nights, with empty files where the sound would lie: so Night Two is here also where nobody has made or fetched the sound, and nothing of it is copied. And the same with
the real second book beside it."""

from book.books import BOOKS
from book.cards import SIDES, sound_file
from book.cut import FOLDER
from book.reading import Night

HEARD_IN = ("en", "kn")
PARTS = {1: 2, 2: 1}  # the part of each night that is read
ONES_LAST, TWOS_FIRST, TWOS_LAST = 354, 355, 463
NEW_IN_TWO = ("Harnai", "Ratnagiri", "Suvarnadurg", "Chandrasen", "Namdev", "Dnyanoba", "Tukaram", "Varkari")  # names that no line of Night One has


def the_book_of(nights, folder, texts=FOLDER):
    """The real texts, opened with both nights here, or with Night One alone. `texts`: another folder of the same files."""
    sounds = folder / "sound" / "night-01"
    book = Night(folder=texts, sounds=sounds, part=PARTS[1])
    for number in range(1, nights + 1):
        there = sounds.with_name(f"night-{number:02d}")
        cards = [card.number for card in Night().numbered(1).cards()] if number == 1 else [11, 17, 18]
        files = [there / code / f"part-{PARTS[number]}.m4a" for code in HEARD_IN]
        files += [sound_file(there, code, card, side) for code in HEARD_IN for card in cards for side in SIDES]
        for file in files:
            file.parent.mkdir(parents=True, exist_ok=True)
            file.touch()
    return book


def with_the_second(folder, nights=2):
    """The real first book, with so many nights, and the real second one beside it."""
    first, real, sounds = the_book_of(nights, folder), BOOKS["hungry_stones"], folder / "sound" / "hungry_stones" / "night-01"
    files = [sounds / code / "part-1.m4a" for code in HEARD_IN]
    files += [sound_file(sounds, code, card, side) for code in HEARD_IN for card in (10001, 10002, 10003) for side in SIDES]
    for file in files:
        file.parent.mkdir(parents=True, exist_ok=True)
        file.touch()
    second = Night(folder=real.folder, sounds=sounds, part=1, book=real)
    both = Night(folder=first.folder, sounds=first.sounds, part=PARTS[1], beside=(second,))
    assert both.books == (both, second), "a file of the second book is missing"
    return both
