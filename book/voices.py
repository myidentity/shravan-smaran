"""The voices of a book: one for each who speaks in it, in every part and in every language.

`voices.json` in the book's folder: {who: {"voice": its name at Sarvam, "why": one sentence}}. The storyteller has Svaram's voice, and nobody has another's.
A book without the file is read by the storyteller alone.
"""

import json

from book.sarvam import Plain
from book.say import VOICE

TELLER = "teller"


def voices_file(book):
    return book.folder / "voices.json"


def load_voices(book):
    """{who: the name of the voice}, or a plain refusal."""
    path = voices_file(book)
    if not path.exists():
        return {TELLER: VOICE}
    said = json.loads(path.read_text(encoding="utf-8"))
    if silent := [who for who, one in said.items() if not one.get("why")]:
        raise Plain(f"{path.name} does not say why {silent[0]} has this voice.")
    voices = {who: one["voice"] for who, one in said.items()}
    if voices.get(TELLER) != VOICE:
        raise Plain(f"{path.name} must give the storyteller ({TELLER}) the voice {VOICE}: it is the one the readers know.")
    whose = {}
    for who, voice in voices.items():
        if voice in whose:
            raise Plain(f"{path.name} gives one voice to two: {' and '.join(sorted((who, whose[voice])))}.")
        whose[voice] = who
    return voices
