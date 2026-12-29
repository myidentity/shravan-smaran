"""The echo guard where people listen in different languages: Svaram speaks one, and an ear of another writes the same sounds in
its own letters. So where the letters differ the sounds are compared: only the consonants, and those that ears mix up as one.
"""

import re
import unicodedata
from difflib import SequenceMatcher

from book.languages import DANDAS, INDIAN_SCRIPTS
from worker.echo_guard import what_is_hers

SOUNDS_ALIKE = 0.9  # looked at with typed lines only: echoes were above it, and of the book's own lines next to none
ENOUGH = 6  # sounds; a shorter line can be like anything

# In every Indian script a letter has the same place.
OF_PLACE = {place: sound for places, sound in (
    (range(0x15, 0x19), "k"), (range(0x1A, 0x1E), "s"), (range(0x1F, 0x23), "t"), (range(0x24, 0x28), "t"),
    (range(0x2A, 0x2E), "p"), (range(0x30, 0x35), "l"), (range(0x35, 0x36), "v"), (range(0x36, 0x39), "s"),
    ((0x02, 0x19, 0x1E, 0x23, 0x28, 0x2E), "n"),
) for place in places}  # fmt: skip
A_SCRIPT = 0x80  # letters
OF_LETTER = {letter: sound for letters, sound in (
    ("pbf", "p"), ("ckgq", "k"), ("td", "t"), ("szj", "s"), ("lr", "l"), ("mn", "n"), ("vw", "v"),
) for letter in letters}  # fmt: skip
WRITTEN_TOGETHER = (("tion", "sn"), ("ch", "s"), ("sh", "s"), ("ph", "p"), ("gh", ""), ("qu", "kv"), ("x", "ks"))
SOFT_C = re.compile("c(?=[eiy])")


def what_is_theirs(heard, said):
    """`heard` without the words that Svaram was saying; an empty text means: it was only an echo."""
    if said and is_in_other_letters(heard, said):
        return ""
    return what_is_hers(heard, said)


def is_in_other_letters(text, other, alike=lambda sounds: SOUNDS_ALIKE):
    """Whether `other` holds the very words of `text`, written in the letters of another language. `alike(sounds)`: how much alike so many sounds have to be."""
    return _scripts(text) != _scripts(other) and _sounds_alike(_sounds(text), _sounds(other), alike)


def _scripts(text):
    """Which of the Indian scripts stand in it: none, where all of it is in Latin letters. Hindi and Kannada are as strange to each other as either is to English."""
    return {ord(letter) // A_SCRIPT for letter in text if ord(letter) in INDIAN_SCRIPTS and letter not in DANDAS}


def _sounds_alike(heard, said, alike):
    """Whether what was heard is like some stretch of what was said, in which one sound may have been lost."""
    length = len(heard)
    if length < ENOUGH:
        return False
    stretches = (said[start : start + long] for long in (length, length + 1) for start in range(max(1, len(said) - long + 1)))
    return any(SequenceMatcher(None, heard, stretch, autojunk=False).ratio() >= alike(length) for stretch in stretches)


def _sounds(text):
    text = SOFT_C.sub("s", unicodedata.normalize("NFC", text).lower())  # NFC parts a letter of Hindi from the dot under it, so that each stands in the table
    for together, sound in WRITTEN_TOGETHER:
        text = text.replace(together, sound)
    sounds = ""
    for letter in text:
        place = ord(letter)
        sound = OF_PLACE.get(place % A_SCRIPT) if place in INDIAN_SCRIPTS else OF_LETTER.get(letter)
        if sound and not sounds.endswith(sound):
            sounds += sound
    return sounds
