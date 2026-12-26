"""The book's own two nights, with empty files where the sound would lie: so Night Two is here also where nobody has made or fetched the sound, and nothing of it is copied."""

from book.cards import SIDES, sound_file
from book.cut import FOLDER
from book.reading import Night

HEARD_IN = ("en", "kn")
PARTS = {1: 2, 2: 1}  # the part of each night that is read
ONES_LAST, TWOS_FIRST, TWOS_LAST = 354, 355, 463
NEW_IN_TWO = ("Harnai", "Ratnagiri", "Suvarnadurg", "Chandrasen", "Namdev", "Dnyanoba", "Tukaram", "Varkari")  # names that no line of Night One has


def the_book_of(nights, folder):
    """The real texts, opened with both nights here, or with Night One alone."""
    sounds = folder / "sound" / "night-01"
    book = Night(folder=FOLDER, sounds=sounds, part=PARTS[1])
    for number in range(1, nights + 1):
        there = sounds.with_name(f"night-{number:02d}")
        cards = [card.number for card in Night().numbered(1).cards()] if number == 1 else [11, 17, 18]
        files = [there / code / f"part-{PARTS[number]}.m4a" for code in HEARD_IN]
        files += [sound_file(there, code, card, side) for code in HEARD_IN for card in cards for side in SIDES]
        for file in files:
            file.parent.mkdir(parents=True, exist_ok=True)
            file.touch()
    return book
